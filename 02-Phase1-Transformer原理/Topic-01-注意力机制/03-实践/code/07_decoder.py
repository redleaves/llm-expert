"""
07_decoder.py - Decoder Block 和完整 Decoder

这是当前主流 LLM（GPT / Claude / LLaMA）的核心架构。

Decoder Block 结构（3 个子层）：
    输入 x
     ↓
    [1] Masked Multi-Head Self-Attention  ← Causal Mask，只能看到当前位置及之前
     ↓
    Add & Norm
     ↓
    [2] Cross-Attention  ← Q 来自 Decoder，K/V 来自 Encoder 输出
     ↓
    Add & Norm
     ↓
    [3] Feed-Forward Network
     ↓
    Add & Norm
     ↓
    输出

对比 Encoder Block（2 个子层）：
    Encoder: Self-Attn → Add&Norm → FFN → Add&Norm
    Decoder: Masked Self-Attn → Add&Norm → Cross-Attn → Add&Norm → FFN → Add&Norm

关键区别：
    1. 多了 Causal Mask（单向 Attention，防止看到未来 token）
    2. 多了 Cross-Attention（桥接 Encoder 和 Decoder）
    3. Decoder-Only 模型（如 GPT）只有 [1] 和 [3]，没有 [2]

作者：LLM 学习之旅
日期：2025-12-23
"""

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
import math
from typing import Optional, Tuple


# =============================================================================
# Part 1: NumPy 实现（理解原理）
# =============================================================================

def softmax_numpy(x: np.ndarray, axis: int = -1) -> np.ndarray:
    """Softmax（数值稳定版）"""
    x_max = np.max(x, axis=axis, keepdims=True)
    exp_x = np.exp(x - x_max)
    return exp_x / np.sum(exp_x, axis=axis, keepdims=True)


def create_causal_mask(seq_len: int) -> np.ndarray:
    """
    创建 Causal Mask（因果掩码）—— Decoder 的灵魂

    矩阵：上三角为 True（遮挡），下三角 + 对角线为 False（可见）

    例如 seq_len=4:
        [[F, T, T, T],
         [F, F, T, T],
         [F, F, F, T],
         [F, F, F, F]]

    位置 (i, j) 为 True → 位置 i 不能看到位置 j（即 j > i 的未来位置）
    """
    return np.triu(np.ones((seq_len, seq_len)), k=1).astype(bool)


def multi_head_attention_numpy(
    Q: np.ndarray,
    K: np.ndarray,
    V: np.ndarray,
    W_O: np.ndarray,
    n_heads: int,
    mask: Optional[np.ndarray] = None
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Multi-Head Attention — NumPy 实现

    这是 Cross-Attention 和 Self-Attention 的通用实现：
    - Self-Attention:  Q=K=V=自己的输入
    - Cross-Attention: Q=Decoder 输入, K=V=Encoder 输出

    步骤：
        1. 线性变换 → Q, K, V
        2. 拆分成多头：(batch, seq, d_model) → (batch, n_heads, seq, d_k)
        3. Scaled Dot-Product Attention（每个头独立）
        4. 拼接多头：(batch, n_heads, seq, d_k) → (batch, seq, d_model)
        5. 输出投影 W_O
    """
    batch_size, seq_len_q, d_model = Q.shape
    seq_len_k = K.shape[1]
    d_k = d_model // n_heads

    # Step 1: 线性变换（这里 W_Q/W_K/W_V 已经被外部乘过了，直接传进来）
    # Q, K, V 已经过线性变换，形状均为 (batch, seq, d_model)

    # Step 2: 拆分成多头
    # (batch, seq, d_model) → (batch, seq, n_heads, d_k) → (batch, n_heads, seq, d_k)
    Q = Q.reshape(batch_size, seq_len_q, n_heads, d_k).transpose(0, 2, 1, 3)
    K = K.reshape(batch_size, seq_len_k, n_heads, d_k).transpose(0, 2, 1, 3)
    V = V.reshape(batch_size, seq_len_k, n_heads, d_k).transpose(0, 2, 1, 3)

    # Step 3: Scaled Dot-Product Attention
    # (batch, n_heads, seq_q, d_k) @ (batch, n_heads, d_k, seq_k) → (batch, n_heads, seq_q, seq_k)
    scores = np.matmul(Q, K.transpose(0, 1, 3, 2)) / np.sqrt(d_k)

    # 应用 Mask
    if mask is not None:
        if mask.ndim == 3:
            mask = mask[:, np.newaxis, :, :]  # (batch, 1, seq_q, seq_k)
        scores = np.where(mask, -1e9, scores)

    # Softmax + Dropout（此处省略 dropout）
    attn_weights = softmax_numpy(scores, axis=-1)

    # 加权求和：(batch, n_heads, seq_q, seq_k) @ (batch, n_heads, seq_k, d_k)
    context = np.matmul(attn_weights, V)

    # Step 4: 拼接多头
    # (batch, n_heads, seq_q, d_k) → (batch, seq_q, n_heads, d_k) → (batch, seq_q, d_model)
    context = context.transpose(0, 2, 1, 3).reshape(batch_size, seq_len_q, d_model)

    # Step 5: 输出投影
    output = np.matmul(context, W_O)

    return output, attn_weights


def layer_norm_numpy(X: np.ndarray, gamma: np.ndarray, beta: np.ndarray, eps: float = 1e-6) -> np.ndarray:
    """Layer Normalization：y = gamma * (x - mean) / std + beta"""
    mean = np.mean(X, axis=-1, keepdims=True)
    var = np.var(X, axis=-1, keepdims=True)
    return gamma * (X - mean) / np.sqrt(var + eps) + beta


def feed_forward_numpy(X: np.ndarray, W1: np.ndarray, W2: np.ndarray) -> np.ndarray:
    """FFN: max(0, X @ W1) @ W2"""
    return np.maximum(0, X @ W1) @ W2


# =============================================================================
# Part 2: PyTorch 实现
# =============================================================================

class MultiHeadAttention(nn.Module):
    """
    通用的 Multi-Head Attention

    同时支持：
    - Self-Attention:  query = key = value = x
    - Cross-Attention: query = decoder_hidden, key = value = encoder_output
    """

    def __init__(self, d_model: int, n_heads: int, dropout: float = 0.1):
        super().__init__()
        assert d_model % n_heads == 0, f"d_model ({d_model}) 必须能被 n_heads ({n_heads}) 整除"

        self.d_model = d_model
        self.n_heads = n_heads
        self.d_k = d_model // n_heads

        # Q, K, V 的线性变换
        self.W_Q = nn.Linear(d_model, d_model, bias=False)
        self.W_K = nn.Linear(d_model, d_model, bias=False)
        self.W_V = nn.Linear(d_model, d_model, bias=False)

        # 输出投影
        self.W_O = nn.Linear(d_model, d_model, bias=False)

        self.dropout = nn.Dropout(p=dropout)
        self.attention_weights = None  # 保存用于可视化

    def forward(
        self,
        query: torch.Tensor,
        key: torch.Tensor,
        value: torch.Tensor,
        mask: Optional[torch.Tensor] = None
    ) -> torch.Tensor:
        """
        Args:
            query:  (batch, seq_q, d_model)
            key:    (batch, seq_k, d_model)
            value:  (batch, seq_v, d_model)
            mask:   (batch, seq_q, seq_k)  或 (1, seq_q, seq_k)
                    值为 True 的位置被遮挡

        Returns:
            output: (batch, seq_q, d_model)
        """
        batch_size = query.size(0)

        # 1. 线性变换 + 拆分成多头
        # (batch, seq, d_model) → (batch, n_heads, seq, d_k)
        Q = self.W_Q(query).view(batch_size, -1, self.n_heads, self.d_k).transpose(1, 2)
        K = self.W_K(key).view(batch_size, -1, self.n_heads, self.d_k).transpose(1, 2)
        V = self.W_V(value).view(batch_size, -1, self.n_heads, self.d_k).transpose(1, 2)

        # 2. Scaled Dot-Product Attention
        # Q @ K^T / √d_k
        scores = torch.matmul(Q, K.transpose(-2, -1)) / math.sqrt(self.d_k)

        # 应用 Mask（Causal Mask 或 Padding Mask）
        if mask is not None:
            if mask.dim() == 3:
                mask = mask.unsqueeze(1)  # (batch, 1, seq_q, seq_k)
            scores = scores.masked_fill(mask, float('-inf'))

        # 3. Softmax + Dropout
        attn_weights = F.softmax(scores, dim=-1)
        attn_weights = self.dropout(attn_weights)
        self.attention_weights = attn_weights.detach()

        # 4. 加权求和
        context = torch.matmul(attn_weights, V)

        # 5. 拼接多头 + 输出投影
        context = context.transpose(1, 2).contiguous().view(batch_size, -1, self.d_model)
        output = self.W_O(context)

        return output


class FeedForward(nn.Module):
    """Position-wise Feed-Forward Network"""

    def __init__(self, d_model: int, d_ff: int, dropout: float = 0.1):
        super().__init__()
        self.linear1 = nn.Linear(d_model, d_ff)
        self.linear2 = nn.Linear(d_ff, d_model)
        self.dropout = nn.Dropout(p=dropout)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.linear2(self.dropout(F.relu(self.linear1(x))))


class LayerNorm(nn.Module):
    """Layer Normalization"""

    def __init__(self, d_model: int, eps: float = 1e-6):
        super().__init__()
        self.gamma = nn.Parameter(torch.ones(d_model))
        self.beta = nn.Parameter(torch.zeros(d_model))
        self.eps = eps

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        mean = x.mean(dim=-1, keepdim=True)
        var = x.var(dim=-1, keepdim=True, unbiased=False)
        return self.gamma * (x - mean) / torch.sqrt(var + self.eps) + self.beta


class DecoderBlock(nn.Module):
    """
    Decoder Block — Transformer Decoder 的基本单元

    结构（3 个子层）：
        ┌─────────────────────────────────┐
        │ 输入 x                           │
        │   ↓                              │
        │ [1] Masked Self-Attention        │ ← Causal Mask，只能看到"过去"
        │   ↓                              │
        │ Add & Norm                       │
        │   ↓                              │
        │ [2] Cross-Attention              │ ← Q=Decoder, K/V=Encoder
        │   ↓                              │
        │ Add & Norm                       │
        │   ↓                              │
        │ [3] Feed-Forward Network         │
        │   ↓                              │
        │ Add & Norm                       │
        │   ↓                              │
        │ 输出                             │
        └─────────────────────────────────┘

    三个子层的分工：
    - Masked Self-Attn: 理解已生成的内容（"我 爱" → 知道接下来该说什么）
    - Cross-Attn:      参考源语言信息（"I love eating" → 对应中文 "我 爱 吃"）
    - FFN:             非线性变换，增强表达能力
    """

    def __init__(
        self,
        d_model: int,
        n_heads: int,
        d_ff: int,
        dropout: float = 0.1,
        pre_norm: bool = False  # False = Post-Norm（原始论文）, True = Pre-Norm（GPT-2/LLaMA）
    ):
        super().__init__()

        self.pre_norm = pre_norm

        # 三个子层
        self.self_attention = MultiHeadAttention(d_model, n_heads, dropout)   # [1] Masked Self-Attn
        self.cross_attention = MultiHeadAttention(d_model, n_heads, dropout)  # [2] Cross-Attn
        self.feed_forward = FeedForward(d_model, d_ff, dropout)               # [3] FFN

        # 三个 Layer Norm（每个子层一个）
        self.norm1 = LayerNorm(d_model)
        self.norm2 = LayerNorm(d_model)
        self.norm3 = LayerNorm(d_model)

        self.dropout = nn.Dropout(p=dropout)

    def forward(
        self,
        x: torch.Tensor,
        encoder_output: torch.Tensor,
        self_attn_mask: Optional[torch.Tensor] = None,
        cross_attn_mask: Optional[torch.Tensor] = None
    ) -> torch.Tensor:
        """
        Args:
            x:               Decoder 输入 (batch, tgt_seq_len, d_model)
            encoder_output:  Encoder 输出 (batch, src_seq_len, d_model)
            self_attn_mask:  Causal Mask (batch, tgt_seq_len, tgt_seq_len)
            cross_attn_mask: Padding Mask for Encoder (batch, tgt_seq_len, src_seq_len)

        Returns:
            (batch, tgt_seq_len, d_model)

        注意：
        - self_attn_mask 通常是 Causal Mask，防止看到未来的 token
        - cross_attn_mask 通常是 Padding Mask，忽略 Encoder 中的 <pad> 位置
        """
        # ── [1] Masked Self-Attention ──
        if self.pre_norm:
            # Pre-Norm: x + Sublayer(Norm(x))
            normed = self.norm1(x)
            attn_out = self.self_attention(normed, normed, normed, mask=self_attn_mask)
            x = x + self.dropout(attn_out)
        else:
            # Post-Norm: Norm(x + Sublayer(x))
            attn_out = self.self_attention(x, x, x, mask=self_attn_mask)
            x = self.norm1(x + self.dropout(attn_out))

        # ── [2] Cross-Attention ──
        # Q 来自 Decoder 的当前状态，K 和 V 来自 Encoder 输出
        if self.pre_norm:
            normed = self.norm2(x)
            cross_out = self.cross_attention(normed, encoder_output, encoder_output, mask=cross_attn_mask)
            x = x + self.dropout(cross_out)
        else:
            cross_out = self.cross_attention(x, encoder_output, encoder_output, mask=cross_attn_mask)
            x = self.norm2(x + self.dropout(cross_out))

        # ── [3] Feed-Forward ──
        if self.pre_norm:
            normed = self.norm3(x)
            ff_out = self.feed_forward(normed)
            x = x + self.dropout(ff_out)
        else:
            ff_out = self.feed_forward(x)
            x = self.norm3(x + self.dropout(ff_out))

        return x


class Decoder(nn.Module):
    """
    完整的 Decoder — 堆叠 N 个 DecoderBlock

    结构：
        输入 token IDs
         ↓
        Token Embedding + Position Embedding
         ↓
        Decoder Block × N（每个 Block 包含 3 个子层）
         ↓
        Layer Norm（仅 Pre-Norm 时需要）
         ↓
        输出: (batch, seq_len, d_model)

    注意：
        这不是 "Decoder-Only" 模型（如 GPT）。
        这是标准 Transformer 的 Decoder 部分，需要 Encoder 的输出作为输入。

        如果要实现 Decoder-Only 模型（GPT 风格），只需：
        - 去掉 Cross-Attention
        - 去掉 encoder_output 参数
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

        # Embedding 层
        self.token_embedding = nn.Embedding(vocab_size, d_model)
        self.position_embedding = nn.Embedding(max_seq_len, d_model)

        # 堆叠 Decoder Block
        self.layers = nn.ModuleList([
            DecoderBlock(d_model, n_heads, d_ff, dropout, pre_norm)
            for _ in range(n_layers)
        ])

        # Pre-Norm 时最后的 Norm
        self.norm = LayerNorm(d_model) if pre_norm else None

        self.dropout = nn.Dropout(p=dropout)
        self.d_model = d_model

    def forward(
        self,
        x: torch.Tensor,
        encoder_output: torch.Tensor,
        self_attn_mask: Optional[torch.Tensor] = None,
        cross_attn_mask: Optional[torch.Tensor] = None
    ) -> torch.Tensor:
        """
        Args:
            x:               Decoder 输入 token IDs (batch, tgt_seq_len)
            encoder_output:  Encoder 输出 (batch, src_seq_len, d_model)
            self_attn_mask:  Causal Mask (batch, tgt_seq_len, tgt_seq_len)
            cross_attn_mask: Encoder Padding Mask (batch, tgt_seq_len, src_seq_len)

        Returns:
            (batch, tgt_seq_len, d_model)
        """
        batch_size, seq_len = x.shape

        # Position indices
        positions = torch.arange(seq_len, device=x.device).unsqueeze(0).expand(batch_size, -1)

        # Embedding + Positional Encoding
        # 注意：token embedding 乘以 √d_model，防止嵌入值过小被位置编码淹没
        x = self.token_embedding(x) * (self.d_model ** 0.5)
        x = x + self.position_embedding(positions)
        x = self.dropout(x)

        # 通过所有 Decoder Block
        for layer in self.layers:
            x = layer(x, encoder_output, self_attn_mask, cross_attn_mask)

        # Pre-Norm 的最后一次 Norm
        if self.norm is not None:
            x = self.norm(x)

        return x


# =============================================================================
# Part 3: 测试和演示
# =============================================================================

if __name__ == "__main__":
    print("=" * 65)
    print("Decoder 演示")
    print("=" * 65)

    # ── 配置 ──
    vocab_size = 100
    d_model = 32
    n_heads = 4
    d_ff = 128
    n_layers = 2
    max_seq_len = 16
    batch_size = 1
    src_seq_len = 5   # Encoder 输入序列长度（源语言）
    tgt_seq_len = 3   # Decoder 输入序列长度（目标语言，已生成部分）

    print(f"\n配置：")
    print(f"  vocab_size = {vocab_size}")
    print(f"  d_model = {d_model}")
    print(f"  n_heads = {n_heads}")
    print(f"  d_ff = {d_ff}")
    print(f"  n_layers = {n_layers}")
    print(f"  max_seq_len = {max_seq_len}")
    print(f"  src_seq_len = {src_seq_len}  (Encoder 输出长度)")
    print(f"  tgt_seq_len = {tgt_seq_len}  (Decoder 输入长度，已生成部分)")

    # ── 创建模型 ──
    decoder = Decoder(
        vocab_size=vocab_size,
        d_model=d_model,
        n_heads=n_heads,
        d_ff=d_ff,
        n_layers=n_layers,
        max_seq_len=max_seq_len,
        dropout=0.1,
        pre_norm=False
    )

    total_params = sum(p.numel() for p in decoder.parameters())
    print(f"\n模型参数量: {total_params:,}")

    # ── 构造输入 ──
    torch.manual_seed(42)

    # Decoder 输入：已生成的目标语言 token（如翻译任务中 "爱 吃"）
    decoder_input = torch.randint(0, vocab_size, (batch_size, tgt_seq_len))
    print(f"\nDecoder 输入 token IDs: {decoder_input[0].tolist()}")

    # Encoder 输出：模拟 Encoder 处理完源语言后的输出
    encoder_output = torch.randn(batch_size, src_seq_len, d_model)
    print(f"Encoder 输出形状: {encoder_output.shape}")

    # ── 创建 Causal Mask ──
    causal_mask = torch.triu(torch.ones(tgt_seq_len, tgt_seq_len), diagonal=1).bool()
    causal_mask = causal_mask.unsqueeze(0)  # (1, tgt_seq_len, tgt_seq_len)
    print(f"\nCausal Mask (seq_len={tgt_seq_len}):")
    print(f"  True = 被遮挡, False = 可见")
    for i, row in enumerate(causal_mask[0].int().tolist()):
        print(f"  位置 {i}: {row}")

    # ── 前向传播 ──
    decoder.eval()
    with torch.no_grad():
        output = decoder(decoder_input, encoder_output, self_attn_mask=causal_mask)

    print(f"\n输出形状: {output.shape}")
    print(f"输出[0, 0] 前 5 维: {output[0, 0, :5].tolist()}")
    print(f"输出[0, -1] 前 5 维: {output[0, -1, :5].tolist()}")

    # ── 维度检查 ──
    expected_shape = (batch_size, tgt_seq_len, d_model)
    assert output.shape == expected_shape, f"形状错误！期望 {expected_shape}，得到 {output.shape}"
    print(f"\n✅ 维度检查通过：输出形状 = {expected_shape}")

    # =====================================================================
    # 详细解析
    # =====================================================================

    print("\n" + "=" * 65)
    print("Decoder 结构详解")
    print("=" * 65)

    print("""
    ┌─────────────────────────────────────────────────────────┐
    │                  Decoder 数据流                          │
    ├─────────────────────────────────────────────────────────┤
    │                                                         │
    │  输入 token IDs: "爱 吃" (已生成的目标语言部分)           │
    │      ↓                                                  │
    │  Token Embedding + Position Embedding                   │
    │      ↓ (batch, tgt_seq_len=3, d_model=32)               │
    │                                                         │
    │  ╔═══════════════════════════════════════════════╗      │
    │  ║ Decoder Block 1                              ║      │
    │  ║                                              ║      │
    │  ║  [1] Masked Self-Attention                  ║      │
    │  ║      Q=K=V=自己                              ║      │
    │  ║      Causal Mask → 只能看"过去"              ║      │
    │  ║      位置0只能看0，位置1能看0和1，位置2能看0,1,2║     │
    │  ║         ↓                                     ║      │
    │  ║      Add & Norm                               ║      │
    │  ║         ↓                                     ║      │
    │  ║  [2] Cross-Attention                         ║      │
    │  ║      Q=Decoder, K=Encoder输出, V=Encoder输出   ║      │
    │  ║      "我（Decoder）想知道源语言说了什么"          ║      │
    │  ║         ↓                                     ║      │
    │  ║      Add & Norm                               ║      │
    │  ║         ↓                                     ║      │
    │  ║  [3] Feed-Forward Network                     ║      │
    │  ║      非线性变换                                 ║      │
    │  ║         ↓                                     ║      │
    │  ║      Add & Norm                               ║      │
    │  ╚═══════════════════════════════════════════════╝      │
    │      ↓                                                  │
    │  ...重复 n_layers 次...                                 │
    │      ↓                                                  │
    │  输出: (batch, tgt_seq_len, d_model)                     │
    │      ↓                                                  │
    │  接 Linear(vocab_size) + Softmax → 预测下一个 token       │
    │                                                         │
    └─────────────────────────────────────────────────────────┘
    """)

    # =====================================================================
    # 三个 Attention 的区别
    # =====================================================================

    print("三个 Attention 的区别：")
    print("-" * 50)
    print("""
    ┌──────────────────┬──────────────┬──────────────┬──────────────────┐
    │     类型          │    Q 来源     │   K 来源     │    V 来源        │
    ├──────────────────┼──────────────┼──────────────┼──────────────────┤
    │ Encoder Self-Attn│ 自己(源语言)  │ 自己(源语言)  │ 自己(源语言)     │
    │ Decoder Self-Attn│ 自己(目标语言)│ 自己(目标语言)│ 自己(目标语言)   │
    │ Cross-Attention  │ Decoder      │ Encoder 输出 │ Encoder 输出     │
    └──────────────────┴──────────────┴──────────────┴──────────────────┘

    物理含义：

    Encoder Self-Attention:
      "源语言「I love eating」中，每个词和其他词的关系"
      → 无 Mask，双向理解

    Decoder Masked Self-Attention:
      "目标语言「我 爱」中，每个词和其他词的关系，但不能看未来"
      → 有 Causal Mask，单向生成

    Cross-Attention:
      "生成目标语言「爱」时，需要参考源语言的哪些词？"
      → Q="爱" 的表示，K/V="I love eating" 的表示
      → 注意力权重揭示对齐关系（如 "爱"↔"love"）
    """)

    # =====================================================================
    # Causal Mask 的作用演示
    # =====================================================================

    print("Causal Mask 的作用演示：")
    print("-" * 50)

    # 手动计算一个简单的 Self-Attention 有/无 Mask 的对比
    np.random.seed(42)
    X_demo = np.random.randn(1, 4, 8).astype(np.float32)  # batch=1, seq=4, d=8
    W_Q_demo = np.random.randn(8, 4).astype(np.float32) * 0.1
    W_K_demo = np.random.randn(8, 4).astype(np.float32) * 0.1
    W_V_demo = np.random.randn(8, 4).astype(np.float32) * 0.1
    W_O_demo = np.random.randn(4, 4).astype(np.float32) * 0.1

    # 无 Mask
    Q_demo = X_demo @ W_Q_demo
    K_demo = X_demo @ W_K_demo
    V_demo = X_demo @ W_V_demo
    scores_demo = Q_demo @ K_demo.transpose(0, 2, 1) / np.sqrt(4)
    attn_no_mask = softmax_numpy(scores_demo, axis=-1)[0]

    # 有 Causal Mask
    mask = create_causal_mask(4)[np.newaxis, :, :]  # (1, 4, 4)
    scores_masked = np.where(mask, -1e9, scores_demo)
    attn_with_mask = softmax_numpy(scores_masked, axis=-1)[0]

    print("\n无 Mask（Encoder 风格）：每个位置可以看到所有位置")
    print(np.round(attn_no_mask, 3))

    print("\n有 Causal Mask（Decoder 风格）：上三角被遮挡（权重为 0）")
    print(np.round(attn_with_mask, 3))

    print("""
    关键结论：
    - 无 Mask: 位置 0 的权重分散在所有 4 个位置 → 双向理解
    - 有 Mask: 位置 0 只能看到位置 0（权重 1.0），位置 3 可以看到所有 → 单向生成
    - 这就是为什么 GPT 能逐词生成：每次只能基于"已经生成的内容"来预测下一个词
    """)

    # =====================================================================
    # Decoder-Only 模型说明
    # =====================================================================

    print("Decoder-Only 模型（GPT / Claude / LLaMA）：")
    print("-" * 50)
    print("""
    现代主流 LLM 几乎全是 Decoder-Only，它们的 Decoder Block 只有 2 个子层：

        [1] Masked Self-Attention  ← Causal Mask
        [2] Feed-Forward Network

    和标准 Decoder 的区别：
    - 没有 Cross-Attention（因为没有 Encoder）
    - 统一所有任务为"生成"：翻译 → "翻译以下内容：{输入} → {输出}"
    - 架构更简单，更容易扩展到大规模

    你正在写的代码中，DecoderBlock 包含了 Cross-Attention。
    如果要改成 GPT 风格，只需：
    1. 去掉 self.cross_attention
    2. 去掉 self.norm2
    3. forward() 中跳过 Cross-Attention 步骤
    """)

    print("=" * 65)
    print("✅ Decoder 演示完成！")
    print("=" * 65)
