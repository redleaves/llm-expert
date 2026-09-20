"""
02_attention.py - Self-Attention 机制

这是 Transformer 的核心：Self-Attention（自注意力机制）

公式：
    Attention(Q, K, V) = softmax(QK^T / √d_k) @ V

关键概念：
    1. Q (Query): "我想找什么信息？"
    2. K (Key): "我能提供什么信息？"
    3. V (Value): "我的实际内容是什么？"
    4. √d_k: 缩放因子，防止点积过大导致 softmax 饱和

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
    """
    Softmax 函数 - 将分数转换为概率分布
    
    公式：softmax(x_i) = exp(x_i) / sum(exp(x_j))
    
    技巧：减去最大值防止数值溢出
    """
    # 减去最大值（数值稳定性）
    x_max = np.max(x, axis=axis, keepdims=True)
    exp_x = np.exp(x - x_max)
    return exp_x / np.sum(exp_x, axis=axis, keepdims=True)


def scaled_dot_product_attention_numpy(
    Q: np.ndarray,
    K: np.ndarray,
    V: np.ndarray,
    mask: Optional[np.ndarray] = None
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Scaled Dot-Product Attention（缩放点积注意力）
    
    公式：Attention(Q, K, V) = softmax(QK^T / √d_k) @ V
    
    Args:
        Q: Query, 形状 (batch_size, seq_len, d_k)
        K: Key, 形状 (batch_size, seq_len, d_k)
        V: Value, 形状 (batch_size, seq_len, d_v)
        mask: 可选的掩码, 形状 (batch_size, seq_len, seq_len)
              值为 True 的位置会被设为 -inf
    
    Returns:
        output: 形状 (batch_size, seq_len, d_v)
        attention_weights: 形状 (batch_size, seq_len, seq_len)
    
    步骤：
        1. 计算 Q @ K^T → 得到 Attention Score
        2. 缩放：除以 √d_k
        3. （可选）应用 Mask
        4. Softmax：转换为概率分布
        5. 加权求和：Attention_Weights @ V
    """
    # 获取维度
    d_k = Q.shape[-1]
    
    # Step 1: 计算 Attention Score
    # Q: (batch, seq_len, d_k)
    # K^T: (batch, d_k, seq_len)
    # Q @ K^T: (batch, seq_len, seq_len)
    attention_scores = np.matmul(Q, K.transpose(0, 2, 1))
    
    # Step 2: 缩放
    # 除以 √d_k 防止点积过大导致 softmax 饱和
    attention_scores = attention_scores / np.sqrt(d_k)
    
    # Step 3: 应用 Mask（可选）
    # 对于 Decoder，需要遮挡未来的位置
    if mask is not None:
        # mask 为 True 的位置设为 -inf（softmax 后变成 0）
        attention_scores = np.where(mask, -1e9, attention_scores)
    
    # Step 4: Softmax
    # 将分数转换为概率分布（每行和为 1）
    attention_weights = softmax_numpy(attention_scores, axis=-1)
    
    # Step 5: 加权求和
    # attention_weights: (batch, seq_len, seq_len)
    # V: (batch, seq_len, d_v)
    # output: (batch, seq_len, d_v)
    output = np.matmul(attention_weights, V)
    
    return output, attention_weights


def self_attention_numpy(
    X: np.ndarray,
    W_Q: np.ndarray,
    W_K: np.ndarray,
    W_V: np.ndarray,
    mask: Optional[np.ndarray] = None
) -> Tuple[np.ndarray, np.ndarray]:
    """
    完整的 Self-Attention
    
    Args:
        X: 输入, 形状 (batch_size, seq_len, d_model)
        W_Q: Query 权重, 形状 (d_model, d_k)
        W_K: Key 权重, 形状 (d_model, d_k)
        W_V: Value 权重, 形状 (d_model, d_v)
        mask: 可选的掩码
    
    Returns:
        output: 形状 (batch_size, seq_len, d_v)
        attention_weights: 形状 (batch_size, seq_len, seq_len)
    """
    # Step 1: 计算 Q, K, V
    # X @ W_Q: (batch, seq_len, d_model) @ (d_model, d_k) = (batch, seq_len, d_k)
    Q = np.matmul(X, W_Q)
    K = np.matmul(X, W_K)
    V = np.matmul(X, W_V)
    
    # Step 2: Scaled Dot-Product Attention
    output, attention_weights = scaled_dot_product_attention_numpy(Q, K, V, mask)
    
    return output, attention_weights


def create_causal_mask(seq_len: int) -> np.ndarray:
    """
    创建 Causal Mask（因果掩码）

    用于 Decoder，防止看到未来的 token

    返回一个上三角矩阵（对角线以上为 True）

    例如 seq_len=4:
        [[False, True,  True,  True ],
         [False, False, True,  True ],
         [False, False, False, True ],
         [False, False, False, False]]

    位置 (i, j) 为 True 表示：位置 i 不能看到位置 j
    """
    mask = np.triu(np.ones((seq_len, seq_len)), k=1).astype(bool)
    return mask


# =============================================================================
# Part 2: PyTorch 实现
# =============================================================================

class ScaledDotProductAttention(nn.Module):
    """缩放点积注意力"""

    def __init__(self, dropout: float = 0.1):
        super().__init__()
        self.dropout = nn.Dropout(p=dropout)

    def forward(
        self,
        Q: torch.Tensor,
        K: torch.Tensor,
        V: torch.Tensor,
        mask: Optional[torch.Tensor] = None
    ) -> Tuple[torch.Tensor, torch.Tensor]:
        """
        Args:
            Q: (batch, seq_len, d_k)
            K: (batch, seq_len, d_k)
            V: (batch, seq_len, d_v)
            mask: (batch, seq_len, seq_len) 或 (1, seq_len, seq_len)

        Returns:
            output: (batch, seq_len, d_v)
            attention_weights: (batch, seq_len, seq_len)
        """
        d_k = Q.size(-1)

        # Q @ K^T / √d_k
        attention_scores = torch.matmul(Q, K.transpose(-2, -1)) / math.sqrt(d_k)

        # 应用 Mask
        if mask is not None:
            attention_scores = attention_scores.masked_fill(mask, float('-inf'))

        # Softmax
        attention_weights = F.softmax(attention_scores, dim=-1)
        attention_weights = self.dropout(attention_weights)

        # 加权求和
        output = torch.matmul(attention_weights, V)

        return output, attention_weights


# =============================================================================
# Part 3: 测试和演示
# =============================================================================

if __name__ == "__main__":
    print("=" * 60)
    print("Self-Attention 演示")
    print("=" * 60)

    # 配置
    batch_size = 1
    seq_len = 4
    d_model = 8
    d_k = d_v = 8

    # 创建测试数据
    np.random.seed(42)
    X = np.random.randn(batch_size, seq_len, d_model).astype(np.float32)
    W_Q = np.random.randn(d_model, d_k).astype(np.float32) * 0.1
    W_K = np.random.randn(d_model, d_k).astype(np.float32) * 0.1
    W_V = np.random.randn(d_model, d_v).astype(np.float32) * 0.1

    print(f"\n配置：batch_size={batch_size}, seq_len={seq_len}, d_model={d_model}")
    print(f"输入 X 形状: {X.shape}")

    # ========== 无 Mask（Encoder 风格）==========
    print("\n" + "-" * 40)
    print("无 Mask（Encoder / BERT 风格）")
    print("-" * 40)

    output, attn_weights = self_attention_numpy(X, W_Q, W_K, W_V, mask=None)

    print(f"\n输出形状: {output.shape}")
    print(f"Attention 权重形状: {attn_weights.shape}")
    print(f"\nAttention 权重矩阵（每行和为 1）:")
    print(attn_weights[0].round(3))
    print(f"\n每行的和: {attn_weights[0].sum(axis=1).round(3)}")

    # 验证：每个位置都能看到所有位置
    print("\n解读：")
    print("  - 位置 0 可以看到位置 0, 1, 2, 3（所有位置）")
    print("  - 这是双向 Attention（Encoder 风格）")

    # ========== 有 Causal Mask（Decoder 风格）==========
    print("\n" + "-" * 40)
    print("有 Causal Mask（Decoder / GPT 风格）")
    print("-" * 40)

    # 创建 Causal Mask
    causal_mask = create_causal_mask(seq_len)
    print(f"\nCausal Mask（True 表示不能看）:")
    print(causal_mask)

    # 添加 batch 维度
    causal_mask_batch = causal_mask[np.newaxis, :, :]  # (1, seq_len, seq_len)

    output_masked, attn_weights_masked = self_attention_numpy(
        X, W_Q, W_K, W_V, mask=causal_mask_batch
    )

    print(f"\nAttention 权重矩阵（有 Mask）:")
    print(attn_weights_masked[0].round(3))
    print(f"\n每行的和: {attn_weights_masked[0].sum(axis=1).round(3)}")

    # 验证：未来位置的权重为 0
    print("\n解读：")
    print("  - 位置 0 只能看到位置 0（权重 1.0）")
    print("  - 位置 1 只能看到位置 0, 1")
    print("  - 位置 2 只能看到位置 0, 1, 2")
    print("  - 位置 3 可以看到位置 0, 1, 2, 3（所有之前的位置）")
    print("  - 这是单向 Attention（Decoder 风格）")

    # ========== Attention 的物理意义 ==========
    print("\n" + "-" * 40)
    print("Attention 的物理意义")
    print("-" * 40)

    print("""
例子：句子 "我 爱 吃 苹果"（seq_len=4）

无 Mask（Encoder）的 Attention 权重：
        我    爱    吃    苹果
我    [0.25, 0.25, 0.25, 0.25]  ← 平均看所有词
爱    [0.30, 0.40, 0.15, 0.15]  ← 重点关注 "我" 和 "爱"
吃    [0.20, 0.30, 0.25, 0.25]  ← 平衡地看
苹果  [0.15, 0.15, 0.35, 0.35]  ← 重点关注 "吃" 和 "苹果"

有 Mask（Decoder）的 Attention 权重：
        我    爱    吃    苹果
我    [1.00, 0.00, 0.00, 0.00]  ← 只能看自己
爱    [0.45, 0.55, 0.00, 0.00]  ← 只能看 "我" 和 "爱"
吃    [0.20, 0.30, 0.50, 0.00]  ← 只能看 "我"、"爱"、"吃"
苹果  [0.10, 0.15, 0.35, 0.40]  ← 可以看所有之前的词

关键区别：
- Encoder（无 Mask）：每个词都能看到所有词 → 双向理解
- Decoder（有 Mask）：每个词只能看到之前的词 → 单向生成
    """)

    print("=" * 60)
    print("✅ Self-Attention 演示完成！")
    print("=" * 60)

