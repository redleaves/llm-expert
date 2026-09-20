"""
04_feed_forward.py - Feed-Forward Network (FFN)

Position-wise Feed-Forward Network（逐位置前馈网络）

结构：
    FFN(x) = max(0, xW_1 + b_1)W_2 + b_2
    
    或者用现代激活函数：
    FFN(x) = GELU(xW_1 + b_1)W_2 + b_2

关键点：
    1. 两层全连接网络
    2. 中间层维度通常是 d_model 的 4 倍（d_ff = 4 * d_model）
    3. 对每个位置独立应用（Position-wise）
    4. 提供非线性变换能力

作者：LLM 学习之旅
日期：2025-12-23
"""

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F


# =============================================================================
# Part 1: NumPy 实现
# =============================================================================

def relu(x: np.ndarray) -> np.ndarray:
    """ReLU 激活函数"""
    return np.maximum(0, x)


def gelu(x: np.ndarray) -> np.ndarray:
    """GELU 激活函数（GPT、BERT 使用）"""
    return 0.5 * x * (1 + np.tanh(np.sqrt(2 / np.pi) * (x + 0.044715 * x**3)))


def feed_forward_numpy(
    X: np.ndarray,
    W_1: np.ndarray,
    b_1: np.ndarray,
    W_2: np.ndarray,
    b_2: np.ndarray,
    activation: str = "relu"
) -> np.ndarray:
    """
    Feed-Forward Network - NumPy 实现
    
    Args:
        X: 输入, 形状 (batch_size, seq_len, d_model)
        W_1: 第一层权重, 形状 (d_model, d_ff)
        b_1: 第一层偏置, 形状 (d_ff,)
        W_2: 第二层权重, 形状 (d_ff, d_model)
        b_2: 第二层偏置, 形状 (d_model,)
        activation: 激活函数，"relu" 或 "gelu"
    
    Returns:
        输出, 形状 (batch_size, seq_len, d_model)
    
    维度变化：
        (batch, seq_len, d_model)  输入
        ↓ 第一层线性变换
        (batch, seq_len, d_ff)     中间层（扩展 4 倍）
        ↓ 激活函数
        (batch, seq_len, d_ff)
        ↓ 第二层线性变换
        (batch, seq_len, d_model)  输出（压缩回原维度）
    """
    # 第一层：线性变换 + 激活
    hidden = np.matmul(X, W_1) + b_1  # (batch, seq_len, d_ff)
    
    if activation == "relu":
        hidden = relu(hidden)
    elif activation == "gelu":
        hidden = gelu(hidden)
    
    # 第二层：线性变换
    output = np.matmul(hidden, W_2) + b_2  # (batch, seq_len, d_model)
    
    return output


# =============================================================================
# Part 2: PyTorch 实现
# =============================================================================

class FeedForward(nn.Module):
    """
    Position-wise Feed-Forward Network
    
    FFN(x) = Activation(xW_1 + b_1)W_2 + b_2
    """
    
    def __init__(
        self,
        d_model: int,
        d_ff: int,
        dropout: float = 0.1,
        activation: str = "relu"
    ):
        super().__init__()
        
        self.linear1 = nn.Linear(d_model, d_ff)
        self.linear2 = nn.Linear(d_ff, d_model)
        self.dropout = nn.Dropout(p=dropout)
        
        if activation == "relu":
            self.activation = F.relu
        elif activation == "gelu":
            self.activation = F.gelu
        else:
            raise ValueError(f"Unknown activation: {activation}")
    
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Args:
            x: (batch_size, seq_len, d_model)
        Returns:
            (batch_size, seq_len, d_model)
        """
        # 第一层 + 激活 + Dropout
        x = self.linear1(x)
        x = self.activation(x)
        x = self.dropout(x)
        
        # 第二层
        x = self.linear2(x)
        
        return x


class SwiGLU(nn.Module):
    """
    SwiGLU 激活函数（LLaMA 等现代模型使用）
    
    SwiGLU(x) = Swish(xW_1) * (xV)
    其中 Swish(x) = x * sigmoid(x)
    
    特点：
        - 性能优于 ReLU 和 GELU
        - 需要额外的参数矩阵 V
        - 被 LLaMA、PaLM 等模型采用
    """
    
    def __init__(self, d_model: int, d_ff: int, dropout: float = 0.1):
        super().__init__()
        
        self.w1 = nn.Linear(d_model, d_ff, bias=False)
        self.w2 = nn.Linear(d_ff, d_model, bias=False)
        self.w3 = nn.Linear(d_model, d_ff, bias=False)  # 额外的 gate
        self.dropout = nn.Dropout(p=dropout)
    
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # SwiGLU: Swish(xW_1) * (xW_3)
        swish = F.silu(self.w1(x))  # silu = swish
        gate = self.w3(x)
        x = swish * gate
        x = self.dropout(x)
        x = self.w2(x)
        return x


# =============================================================================
# Part 3: 测试和演示
# =============================================================================

if __name__ == "__main__":
    print("=" * 60)
    print("Feed-Forward Network 演示")
    print("=" * 60)

    # 配置
    batch_size = 2
    seq_len = 4
    d_model = 8
    d_ff = 32  # 通常是 d_model 的 4 倍

    print(f"\n配置：")
    print(f"  batch_size = {batch_size}")
    print(f"  seq_len = {seq_len}")
    print(f"  d_model = {d_model}")
    print(f"  d_ff = {d_ff} (= {d_ff // d_model} × d_model)")

    # ========== NumPy 实现 ==========
    print("\n" + "-" * 40)
    print("NumPy 实现")
    print("-" * 40)

    np.random.seed(42)
    X = np.random.randn(batch_size, seq_len, d_model).astype(np.float32)
    W_1 = np.random.randn(d_model, d_ff).astype(np.float32) * 0.1
    b_1 = np.zeros(d_ff).astype(np.float32)
    W_2 = np.random.randn(d_ff, d_model).astype(np.float32) * 0.1
    b_2 = np.zeros(d_model).astype(np.float32)

    print(f"\n输入形状: {X.shape}")

    # ReLU 版本
    output_relu = feed_forward_numpy(X, W_1, b_1, W_2, b_2, activation="relu")
    print(f"输出形状 (ReLU): {output_relu.shape}")

    # GELU 版本
    output_gelu = feed_forward_numpy(X, W_1, b_1, W_2, b_2, activation="gelu")
    print(f"输出形状 (GELU): {output_gelu.shape}")

    # ========== PyTorch 实现 ==========
    print("\n" + "-" * 40)
    print("PyTorch 实现")
    print("-" * 40)

    X_torch = torch.tensor(X)

    # 标准 FFN
    ffn = FeedForward(d_model, d_ff, dropout=0.0, activation="relu")
    output_ffn = ffn(X_torch)
    print(f"\n标准 FFN 输出形状: {output_ffn.shape}")

    # SwiGLU FFN
    ffn_swiglu = SwiGLU(d_model, d_ff, dropout=0.0)
    output_swiglu = ffn_swiglu(X_torch)
    print(f"SwiGLU FFN 输出形状: {output_swiglu.shape}")

    # ========== FFN 的作用 ==========
    print("\n" + "-" * 40)
    print("FFN 的物理意义")
    print("-" * 40)

    print("""
为什么需要 FFN？

1. 非线性变换
   - Attention 本质上是线性变换（加权求和）
   - FFN 提供非线性变换能力
   - 让模型能学习更复杂的特征

2. 特征扩展
   - 先扩展到 4 倍维度（d_model → d_ff）
   - 再压缩回原维度（d_ff → d_model）
   - 类似于"思考空间"的扩展

3. Position-wise
   - 对每个位置独立应用
   - 每个 token 有自己的"思考过程"
   - 但共享相同的参数

维度变化示意：
    输入: (batch, seq_len, 8)
         ↓ 扩展
    中间: (batch, seq_len, 32)  ← 更大的"思考空间"
         ↓ 压缩
    输出: (batch, seq_len, 8)
    """)

    # ========== 激活函数对比 ==========
    print("\n" + "-" * 40)
    print("激活函数对比")
    print("-" * 40)

    x = np.linspace(-3, 3, 7)
    print(f"\n输入: {x}")
    print(f"ReLU:  {relu(x).round(3)}")
    print(f"GELU:  {gelu(x).round(3)}")

    print("""
激活函数特点：

ReLU: max(0, x)
    - 简单高效
    - 负值变成 0（信息丢失）
    - 原始 Transformer 使用

GELU: x * Φ(x)
    - 更平滑
    - 负值不完全变成 0
    - BERT, GPT 使用

SwiGLU: Swish(xW_1) * (xV)
    - 最新的选择
    - 性能更好
    - LLaMA, PaLM 使用
    """)

    print("=" * 60)
    print("✅ Feed-Forward Network 演示完成！")
    print("=" * 60)

