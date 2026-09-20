"""
06_encoder.py - Encoder Block 和完整 Encoder

Encoder 结构（每个 Block）：
    输入
     ↓
    Multi-Head Self-Attention（双向，无 Mask）
     ↓
    Add & Norm
     ↓
    Feed-Forward Network
     ↓
    Add & Norm
     ↓
    输出

Encoder 特点：
    1. 双向 Attention：每个位置可以看到所有位置
    2. 无 Causal Mask：没有"未来"的限制
    3. 用于理解任务：分类、NER、问答等

作者：LLM 学习之旅
日期：2025-12-23
"""

import torch
import torch.nn as nn
from typing import Optional

# 注意：实际使用时需要正确导入
# from .03_multi_head import MultiHeadAttention
# from .04_feed_forward import FeedForward
# from .05_layer_norm import LayerNorm

# 为了演示，这里重新定义简化版本
import torch.nn.functional as F
import math


class LayerNorm(nn.Module):
    def __init__(self, d_model: int, eps: float = 1e-6):
        super().__init__()
        self.gamma = nn.Parameter(torch.ones(d_model))
        self.beta = nn.Parameter(torch.zeros(d_model))
        self.eps = eps

    def forward(self, x):
        mean = x.mean(dim=-1, keepdim=True)
        var = x.var(dim=-1, keepdim=True, unbiased=False)
        return self.gamma * (x - mean) / torch.sqrt(var + self.eps) + self.beta


class MultiHeadAttention(nn.Module):
    def __init__(self, d_model: int, n_heads: int, dropout: float = 0.1):
        super().__init__()
        self.d_model = d_model
        self.n_heads = n_heads
        self.d_k = d_model // n_heads

        self.W_Q = nn.Linear(d_model, d_model, bias=False)
        self.W_K = nn.Linear(d_model, d_model, bias=False)
        self.W_V = nn.Linear(d_model, d_model, bias=False)
        self.W_O = nn.Linear(d_model, d_model, bias=False)
        self.dropout = nn.Dropout(p=dropout)
        self.attention_weights = None

    def forward(self, query, key, value, mask=None):
        batch_size = query.size(0)

        Q = self.W_Q(query).view(batch_size, -1, self.n_heads, self.d_k).transpose(1, 2)
        K = self.W_K(key).view(batch_size, -1, self.n_heads, self.d_k).transpose(1, 2)
        V = self.W_V(value).view(batch_size, -1, self.n_heads, self.d_k).transpose(1, 2)

        scores = torch.matmul(Q, K.transpose(-2, -1)) / math.sqrt(self.d_k)

        if mask is not None:
            if mask.dim() == 3:
                mask = mask.unsqueeze(1)
            scores = scores.masked_fill(mask, float('-inf'))

        attn_weights = F.softmax(scores, dim=-1)
        attn_weights = self.dropout(attn_weights)
        self.attention_weights = attn_weights.detach()

        context = torch.matmul(attn_weights, V)
        context = context.transpose(1, 2).contiguous().view(batch_size, -1, self.d_model)

        return self.W_O(context)


class FeedForward(nn.Module):
    def __init__(self, d_model: int, d_ff: int, dropout: float = 0.1):
        super().__init__()
        self.linear1 = nn.Linear(d_model, d_ff)
        self.linear2 = nn.Linear(d_ff, d_model)
        self.dropout = nn.Dropout(p=dropout)

    def forward(self, x):
        return self.linear2(self.dropout(F.relu(self.linear1(x))))


class EncoderBlock(nn.Module):
    """
    Encoder Block（编码器块）
    
    结构：
        x → Self-Attention → Add & Norm → FFN → Add & Norm → output
    """
    
    def __init__(
        self,
        d_model: int,
        n_heads: int,
        d_ff: int,
        dropout: float = 0.1,
        pre_norm: bool = False
    ):
        super().__init__()
        
        self.pre_norm = pre_norm
        
        # 子层
        self.self_attention = MultiHeadAttention(d_model, n_heads, dropout)
        self.feed_forward = FeedForward(d_model, d_ff, dropout)
        
        # Layer Normalization
        self.norm1 = LayerNorm(d_model)
        self.norm2 = LayerNorm(d_model)
        
        # Dropout
        self.dropout = nn.Dropout(p=dropout)
    
    def forward(
        self,
        x: torch.Tensor,
        mask: Optional[torch.Tensor] = None
    ) -> torch.Tensor:
        """
        Args:
            x: (batch_size, seq_len, d_model)
            mask: (batch_size, seq_len, seq_len)，可选的 padding mask
        
        Returns:
            (batch_size, seq_len, d_model)
        """
        if self.pre_norm:
            # Pre-Norm: x + Sublayer(Norm(x))
            # Self-Attention
            attn_output = self.self_attention(
                self.norm1(x), self.norm1(x), self.norm1(x), mask
            )
            x = x + self.dropout(attn_output)
            
            # Feed-Forward
            ff_output = self.feed_forward(self.norm2(x))
            x = x + self.dropout(ff_output)
        else:
            # Post-Norm: Norm(x + Sublayer(x))
            # Self-Attention
            attn_output = self.self_attention(x, x, x, mask)
            x = self.norm1(x + self.dropout(attn_output))
            
            # Feed-Forward
            ff_output = self.feed_forward(x)
            x = self.norm2(x + self.dropout(ff_output))
        
        return x


class Encoder(nn.Module):
    """
    完整的 Encoder（堆叠多个 Encoder Block）
    
    结构：
        输入 → Embedding → Encoder Block × N → 输出
    """
    
    def __init__(
        self,
        vocab_size: int,
        d_model: int,
        n_heads: int,
        d_ff: int,
        n_layers: int,
        max_seq_len: int = 512,
        dropout: float = 0.1,
        pre_norm: bool = False
    ):
        super().__init__()
        
        # Embedding
        self.token_embedding = nn.Embedding(vocab_size, d_model)
        self.position_embedding = nn.Embedding(max_seq_len, d_model)
        
        # Encoder Blocks
        self.layers = nn.ModuleList([
            EncoderBlock(d_model, n_heads, d_ff, dropout, pre_norm)
            for _ in range(n_layers)
        ])
        
        # 最终的 Layer Norm（Pre-Norm 时需要）
        self.norm = LayerNorm(d_model) if pre_norm else None
        
        self.dropout = nn.Dropout(p=dropout)
        self.d_model = d_model
    
    def forward(
        self,
        x: torch.Tensor,
        mask: Optional[torch.Tensor] = None
    ) -> torch.Tensor:
        """
        Args:
            x: (batch_size, seq_len)，token IDs
            mask: (batch_size, seq_len, seq_len)，可选
        
        Returns:
            (batch_size, seq_len, d_model)
        """
        batch_size, seq_len = x.shape
        
        # 位置索引
        positions = torch.arange(seq_len, device=x.device).unsqueeze(0).expand(batch_size, -1)
        
        # Embedding + Positional Encoding
        x = self.token_embedding(x) * (self.d_model ** 0.5)  # 缩放
        x = x + self.position_embedding(positions)
        x = self.dropout(x)
        
        # 通过所有 Encoder Block
        for layer in self.layers:
            x = layer(x, mask)
        
        # 最终的 Norm（Pre-Norm 时）
        if self.norm is not None:
            x = self.norm(x)

        return x


# =============================================================================
# 测试和演示
# =============================================================================

if __name__ == "__main__":
    print("=" * 60)
    print("Encoder 演示")
    print("=" * 60)

    # 配置
    vocab_size = 100
    d_model = 32
    n_heads = 4
    d_ff = 128
    n_layers = 2
    max_seq_len = 16
    batch_size = 2
    seq_len = 8

    print(f"\n配置：")
    print(f"  vocab_size = {vocab_size}")
    print(f"  d_model = {d_model}")
    print(f"  n_heads = {n_heads}")
    print(f"  d_ff = {d_ff}")
    print(f"  n_layers = {n_layers}")
    print(f"  max_seq_len = {max_seq_len}")

    # 创建模型
    encoder = Encoder(
        vocab_size=vocab_size,
        d_model=d_model,
        n_heads=n_heads,
        d_ff=d_ff,
        n_layers=n_layers,
        max_seq_len=max_seq_len,
        dropout=0.1,
        pre_norm=False
    )

    # 统计参数量
    total_params = sum(p.numel() for p in encoder.parameters())
    print(f"\n模型参数量: {total_params:,}")

    # 创建输入
    x = torch.randint(0, vocab_size, (batch_size, seq_len))
    print(f"\n输入形状: {x.shape}")
    print(f"输入样例: {x[0].tolist()}")

    # 前向传播
    encoder.eval()
    with torch.no_grad():
        output = encoder(x)

    print(f"\n输出形状: {output.shape}")
    print(f"输出[0, 0] 前 5 个值: {output[0, 0, :5].tolist()}")

    # ========== 解释 Encoder 的结构 ==========
    print("\n" + "-" * 40)
    print("Encoder 结构解析")
    print("-" * 40)

    print("""
Encoder 的数据流：

输入: token IDs (batch_size, seq_len)
  ↓
Token Embedding + Position Embedding
  ↓ (batch_size, seq_len, d_model)
Encoder Block 1:
  ├─ Self-Attention（双向，无 Mask）
  ├─ Add & Norm
  ├─ Feed-Forward
  └─ Add & Norm
  ↓
Encoder Block 2:
  ├─ Self-Attention
  ├─ Add & Norm
  ├─ Feed-Forward
  └─ Add & Norm
  ↓
...
  ↓
输出: (batch_size, seq_len, d_model)

关键特点：
1. 双向 Attention：每个位置可以看到所有位置
2. 无 Causal Mask：没有未来的限制
3. 输出维度不变：输入和输出的 seq_len 相同
4. 理解任务：输出可以用于分类、NER 等

对比 Decoder：
- Encoder：双向，理解
- Decoder：单向，生成
    """)

    # ========== 可视化 Attention ==========
    print("\n" + "-" * 40)
    print("Encoder Attention 特点")
    print("-" * 40)

    print("""
Encoder 的 Attention 矩阵（无 Mask）：

假设输入："我 爱 吃 苹果"

        我    爱    吃    苹果
我    [0.25, 0.25, 0.25, 0.25]  ← 可以看到所有位置
爱    [0.30, 0.40, 0.15, 0.15]
吃    [0.20, 0.30, 0.25, 0.25]
苹果  [0.15, 0.15, 0.35, 0.35]  ← 可以看到所有位置

特点：
- 完整的方阵（没有被遮挡的部分）
- 每行和为 1
- 双向理解上下文

这就是 BERT 等 Encoder-Only 模型的 Attention！
    """)

    print("=" * 60)
    print("✅ Encoder 演示完成！")
    print("=" * 60)

