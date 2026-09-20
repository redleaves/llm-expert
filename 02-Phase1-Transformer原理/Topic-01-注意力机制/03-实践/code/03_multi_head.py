"""
03_multi_head.py - Multi-Head Attention

多头注意力机制：让模型从多个角度关注信息

核心思想：
    - 单头 Attention 只能学习一种关注模式
    - 多头 Attention 可以同时学习多种关注模式
    - 每个头关注不同的方面（语法、语义、距离等）
    - 最后把多个头的输出拼接起来

公式：
    MultiHead(Q, K, V) = Concat(head_1, ..., head_h) @ W_O
    其中 head_i = Attention(Q @ W_Q_i, K @ W_K_i, V @ W_V_i)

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
    """Softmax 函数"""
    x_max = np.max(x, axis=axis, keepdims=True)
    exp_x = np.exp(x - x_max)
    return exp_x / np.sum(exp_x, axis=axis, keepdims=True)


def multi_head_attention_numpy(
    X: np.ndarray,
    W_Q: np.ndarray,
    W_K: np.ndarray,
    W_V: np.ndarray,
    W_O: np.ndarray,
    n_heads: int,
    mask: Optional[np.ndarray] = None
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Multi-Head Attention（多头注意力）- NumPy 实现
    
    Args:
        X: 输入, 形状 (batch_size, seq_len, d_model)
        W_Q: Query 权重, 形状 (d_model, d_model)
        W_K: Key 权重, 形状 (d_model, d_model)
        W_V: Value 权重, 形状 (d_model, d_model)
        W_O: 输出投影, 形状 (d_model, d_model)
        n_heads: 头数
        mask: 可选掩码, 形状 (batch_size, seq_len, seq_len)
    
    Returns:
        output: 形状 (batch_size, seq_len, d_model)
        attention_weights: 形状 (batch_size, n_heads, seq_len, seq_len)
    
    关键维度变化：
        输入: (batch, seq_len, d_model)
        ↓ 线性变换
        Q, K, V: (batch, seq_len, d_model)
        ↓ 拆分成多头
        Q, K, V: (batch, n_heads, seq_len, d_k)  # d_k = d_model / n_heads
        ↓ Attention
        output: (batch, n_heads, seq_len, d_k)
        ↓ 拼接
        output: (batch, seq_len, d_model)
        ↓ 输出投影
        output: (batch, seq_len, d_model)
    """
    batch_size, seq_len, d_model = X.shape
    d_k = d_model // n_heads  # 每个头的维度
    
    # Step 1: 线性变换得到 Q, K, V
    Q = np.matmul(X, W_Q)  # (batch, seq_len, d_model)
    K = np.matmul(X, W_K)
    V = np.matmul(X, W_V)
    
    # Step 2: 拆分成多头
    # (batch, seq_len, d_model) → (batch, seq_len, n_heads, d_k) → (batch, n_heads, seq_len, d_k)
    Q = Q.reshape(batch_size, seq_len, n_heads, d_k).transpose(0, 2, 1, 3)
    K = K.reshape(batch_size, seq_len, n_heads, d_k).transpose(0, 2, 1, 3)
    V = V.reshape(batch_size, seq_len, n_heads, d_k).transpose(0, 2, 1, 3)
    
    # Step 3: Scaled Dot-Product Attention（每个头独立计算）
    # Q @ K^T: (batch, n_heads, seq_len, d_k) @ (batch, n_heads, d_k, seq_len)
    #        = (batch, n_heads, seq_len, seq_len)
    attention_scores = np.matmul(Q, K.transpose(0, 1, 3, 2)) / np.sqrt(d_k)
    
    # 应用 Mask
    if mask is not None:
        # mask: (batch, seq_len, seq_len) → (batch, 1, seq_len, seq_len)
        if mask.ndim == 3:
            mask = mask[:, np.newaxis, :, :]
        attention_scores = np.where(mask, -1e9, attention_scores)
    
    # Softmax
    attention_weights = softmax_numpy(attention_scores, axis=-1)
    
    # 加权求和
    # (batch, n_heads, seq_len, seq_len) @ (batch, n_heads, seq_len, d_k)
    # = (batch, n_heads, seq_len, d_k)
    context = np.matmul(attention_weights, V)
    
    # Step 4: 拼接多头
    # (batch, n_heads, seq_len, d_k) → (batch, seq_len, n_heads, d_k) → (batch, seq_len, d_model)
    context = context.transpose(0, 2, 1, 3).reshape(batch_size, seq_len, d_model)
    
    # Step 5: 输出投影
    output = np.matmul(context, W_O)

    return output, attention_weights


# =============================================================================
# Part 2: PyTorch 实现
# =============================================================================

class MultiHeadAttention(nn.Module):
    """
    Multi-Head Attention - PyTorch 实现

    这是 Transformer 中最核心的组件
    """

    def __init__(self, d_model: int, n_heads: int, dropout: float = 0.1):
        super().__init__()
        assert d_model % n_heads == 0, "d_model 必须能被 n_heads 整除"

        self.d_model = d_model
        self.n_heads = n_heads
        self.d_k = d_model // n_heads  # 每个头的维度

        # Q, K, V 的线性变换（合并为一个大矩阵，效率更高）
        self.W_Q = nn.Linear(d_model, d_model, bias=False)
        self.W_K = nn.Linear(d_model, d_model, bias=False)
        self.W_V = nn.Linear(d_model, d_model, bias=False)

        # 输出投影
        self.W_O = nn.Linear(d_model, d_model, bias=False)

        self.dropout = nn.Dropout(p=dropout)

        # 保存 attention weights 用于可视化
        self.attention_weights = None

    def forward(
        self,
        query: torch.Tensor,
        key: torch.Tensor,
        value: torch.Tensor,
        mask: Optional[torch.Tensor] = None
    ) -> torch.Tensor:
        """
        Args:
            query: (batch, seq_len_q, d_model)
            key: (batch, seq_len_k, d_model)
            value: (batch, seq_len_v, d_model)
            mask: (batch, seq_len_q, seq_len_k) 或 (1, seq_len_q, seq_len_k)

        Returns:
            output: (batch, seq_len_q, d_model)

        注意：
            - Self-Attention: query = key = value = X
            - Cross-Attention: query 来自 Decoder，key/value 来自 Encoder
        """
        batch_size = query.size(0)

        # Step 1: 线性变换
        Q = self.W_Q(query)  # (batch, seq_len, d_model)
        K = self.W_K(key)
        V = self.W_V(value)

        # Step 2: 拆分成多头
        # (batch, seq_len, d_model) → (batch, n_heads, seq_len, d_k)
        Q = Q.view(batch_size, -1, self.n_heads, self.d_k).transpose(1, 2)
        K = K.view(batch_size, -1, self.n_heads, self.d_k).transpose(1, 2)
        V = V.view(batch_size, -1, self.n_heads, self.d_k).transpose(1, 2)

        # Step 3: Scaled Dot-Product Attention
        # (batch, n_heads, seq_len, d_k) @ (batch, n_heads, d_k, seq_len)
        attention_scores = torch.matmul(Q, K.transpose(-2, -1)) / math.sqrt(self.d_k)

        # 应用 Mask
        if mask is not None:
            if mask.dim() == 3:
                mask = mask.unsqueeze(1)  # (batch, 1, seq_len, seq_len)
            attention_scores = attention_scores.masked_fill(mask, float('-inf'))

        # Softmax + Dropout
        attention_weights = F.softmax(attention_scores, dim=-1)
        attention_weights = self.dropout(attention_weights)

        # 保存用于可视化
        self.attention_weights = attention_weights.detach()

        # 加权求和
        context = torch.matmul(attention_weights, V)

        # Step 4: 拼接多头
        # (batch, n_heads, seq_len, d_k) → (batch, seq_len, d_model)
        context = context.transpose(1, 2).contiguous().view(batch_size, -1, self.d_model)

        # Step 5: 输出投影
        output = self.W_O(context)

        return output


# =============================================================================
# Part 3: 测试和演示
# =============================================================================

if __name__ == "__main__":
    print("=" * 60)
    print("Multi-Head Attention 演示")
    print("=" * 60)

    # 配置
    batch_size = 2
    seq_len = 4
    d_model = 8
    n_heads = 2  # 2 个头，每个头 d_k = 4

    print(f"\n配置：")
    print(f"  batch_size = {batch_size}")
    print(f"  seq_len = {seq_len}")
    print(f"  d_model = {d_model}")
    print(f"  n_heads = {n_heads}")
    print(f"  d_k = d_model / n_heads = {d_model // n_heads}")

    # ========== NumPy 实现 ==========
    print("\n" + "-" * 40)
    print("NumPy 实现")
    print("-" * 40)

    np.random.seed(42)
    X = np.random.randn(batch_size, seq_len, d_model).astype(np.float32)
    W_Q = np.random.randn(d_model, d_model).astype(np.float32) * 0.1
    W_K = np.random.randn(d_model, d_model).astype(np.float32) * 0.1
    W_V = np.random.randn(d_model, d_model).astype(np.float32) * 0.1
    W_O = np.random.randn(d_model, d_model).astype(np.float32) * 0.1

    output_np, attn_np = multi_head_attention_numpy(X, W_Q, W_K, W_V, W_O, n_heads)

    print(f"\n输入形状: {X.shape}")
    print(f"输出形状: {output_np.shape}")
    print(f"Attention 权重形状: {attn_np.shape}")
    print(f"  (batch={batch_size}, n_heads={n_heads}, seq_len={seq_len}, seq_len={seq_len})")

    print(f"\n第一个样本，第一个头的 Attention 权重:")
    print(attn_np[0, 0].round(3))

    print(f"\n第一个样本，第二个头的 Attention 权重:")
    print(attn_np[0, 1].round(3))

    print("\n解读：两个头学到了不同的关注模式！")

    # ========== PyTorch 实现 ==========
    print("\n" + "-" * 40)
    print("PyTorch 实现")
    print("-" * 40)

    # 创建模型
    mha = MultiHeadAttention(d_model, n_heads, dropout=0.0)

    # 前向传播
    X_torch = torch.tensor(X)
    output_torch = mha(X_torch, X_torch, X_torch)  # Self-Attention

    print(f"\n输入形状: {X_torch.shape}")
    print(f"输出形状: {output_torch.shape}")
    print(f"Attention 权重形状: {mha.attention_weights.shape}")

    # ========== 带 Mask 的情况 ==========
    print("\n" + "-" * 40)
    print("带 Causal Mask（Decoder 风格）")
    print("-" * 40)

    # 创建 Causal Mask
    causal_mask = torch.triu(torch.ones(seq_len, seq_len), diagonal=1).bool()
    causal_mask = causal_mask.unsqueeze(0)  # (1, seq_len, seq_len)

    print(f"\nCausal Mask:")
    print(causal_mask[0].int().numpy())

    output_masked = mha(X_torch, X_torch, X_torch, mask=causal_mask)

    print(f"\n带 Mask 的 Attention 权重（第一个头）:")
    print(mha.attention_weights[0, 0].numpy().round(3))

    print("\n解读：上三角部分（未来位置）的权重变成了 0！")

    # ========== 多头的作用 ==========
    print("\n" + "-" * 40)
    print("多头的物理意义")
    print("-" * 40)

    print("""
为什么需要多头？

假设我们在处理句子："The cat sat on the mat"

Head 1 可能学习：语法关系
    - "cat" 关注 "The"（冠词-名词）
    - "sat" 关注 "cat"（主语-谓语）

Head 2 可能学习：语义关系
    - "sat" 关注 "mat"（动作-地点）
    - "cat" 关注 "sat"（施事-动作）

Head 3 可能学习：距离关系
    - 每个词主要关注相邻的词

Head 4 可能学习：指代关系
    - 代词关注它所指代的名词

多个头 = 多个视角 = 更全面的理解
    """)

    print("=" * 60)
    print("✅ Multi-Head Attention 演示完成！")
    print("=" * 60)

