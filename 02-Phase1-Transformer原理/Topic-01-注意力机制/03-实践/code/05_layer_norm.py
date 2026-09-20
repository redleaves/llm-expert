"""
05_layer_norm.py - Layer Normalization + 残差连接

Add & Norm 是 Transformer 中的重要组件：
    1. Add（残差连接）：x + Sublayer(x)
    2. Norm（层归一化）：LayerNorm(x + Sublayer(x))

关键点：
    1. 残差连接：防止梯度消失，让深层网络可训练
    2. Layer Norm：稳定训练，加速收敛
    
两种顺序：
    - Post-Norm: LayerNorm(x + Sublayer(x))  ← 原始 Transformer
    - Pre-Norm: x + Sublayer(LayerNorm(x))   ← GPT-2, LLaMA 等

作者：LLM 学习之旅
日期：2025-12-23
"""

import numpy as np
import torch
import torch.nn as nn


# =============================================================================
# Part 1: NumPy 实现
# =============================================================================

def layer_norm_numpy(
    X: np.ndarray,
    gamma: np.ndarray,
    beta: np.ndarray,
    eps: float = 1e-6
) -> np.ndarray:
    """
    Layer Normalization - NumPy 实现
    
    公式：
        y = gamma * (x - mean) / sqrt(var + eps) + beta
    
    其中：
        mean: 在最后一个维度上计算
        var: 在最后一个维度上计算
        gamma: 可学习的缩放参数
        beta: 可学习的偏移参数
        eps: 防止除零的小常数
    
    Args:
        X: 输入, 形状 (batch_size, seq_len, d_model)
        gamma: 缩放参数, 形状 (d_model,)
        beta: 偏移参数, 形状 (d_model,)
        eps: 防止除零
    
    Returns:
        归一化后的输出, 形状与输入相同
    
    与 Batch Norm 的区别：
        - Batch Norm: 在 batch 维度上归一化
        - Layer Norm: 在特征维度上归一化
        - 对于 NLP，Layer Norm 更合适（序列长度可变）
    """
    # 计算均值和方差（在最后一个维度上）
    mean = np.mean(X, axis=-1, keepdims=True)
    var = np.var(X, axis=-1, keepdims=True)
    
    # 归一化
    X_norm = (X - mean) / np.sqrt(var + eps)
    
    # 缩放和偏移
    output = gamma * X_norm + beta
    
    return output


def add_and_norm_numpy(
    X: np.ndarray,
    sublayer_output: np.ndarray,
    gamma: np.ndarray,
    beta: np.ndarray,
    eps: float = 1e-6
) -> np.ndarray:
    """
    Add & Norm（残差连接 + 层归一化）- Post-Norm 版本
    
    公式：LayerNorm(x + Sublayer(x))
    
    Args:
        X: 原始输入
        sublayer_output: 子层（Attention 或 FFN）的输出
        gamma, beta: LayerNorm 参数
    
    Returns:
        归一化后的输出
    """
    # 残差连接
    residual = X + sublayer_output
    
    # 层归一化
    output = layer_norm_numpy(residual, gamma, beta, eps)
    
    return output


# =============================================================================
# Part 2: PyTorch 实现
# =============================================================================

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
        x_norm = (x - mean) / torch.sqrt(var + self.eps)
        return self.gamma * x_norm + self.beta


class RMSNorm(nn.Module):
    """
    RMS Normalization（LLaMA 使用）
    
    公式：
        y = x / sqrt(mean(x^2) + eps) * gamma
    
    特点：
        - 不减去均值，只除以 RMS
        - 计算更快
        - 效果相当
    """
    
    def __init__(self, d_model: int, eps: float = 1e-6):
        super().__init__()
        self.gamma = nn.Parameter(torch.ones(d_model))
        self.eps = eps
    
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        rms = torch.sqrt(torch.mean(x ** 2, dim=-1, keepdim=True) + self.eps)
        return x / rms * self.gamma


class AddNorm(nn.Module):
    """Add & Norm (残差连接 + 层归一化) - Post-Norm 版本"""

    def __init__(self, d_model: int, dropout: float = 0.1):
        super().__init__()
        self.norm = LayerNorm(d_model)
        self.dropout = nn.Dropout(p=dropout)

    def forward(self, x: torch.Tensor, sublayer_output: torch.Tensor) -> torch.Tensor:
        """
        Post-Norm: LayerNorm(x + Dropout(Sublayer(x)))
        """
        return self.norm(x + self.dropout(sublayer_output))


class PreNorm(nn.Module):
    """Pre-Norm 版本（GPT-2, LLaMA 等使用）"""

    def __init__(self, d_model: int, sublayer: nn.Module, dropout: float = 0.1):
        super().__init__()
        self.norm = LayerNorm(d_model)
        self.sublayer = sublayer
        self.dropout = nn.Dropout(p=dropout)

    def forward(self, x: torch.Tensor, *args, **kwargs) -> torch.Tensor:
        """
        Pre-Norm: x + Dropout(Sublayer(LayerNorm(x)))
        """
        return x + self.dropout(self.sublayer(self.norm(x), *args, **kwargs))


# =============================================================================
# Part 3: 测试和演示
# =============================================================================

if __name__ == "__main__":
    print("=" * 60)
    print("Layer Normalization 演示")
    print("=" * 60)

    # 配置
    batch_size = 2
    seq_len = 3
    d_model = 4

    print(f"\n配置：")
    print(f"  batch_size = {batch_size}")
    print(f"  seq_len = {seq_len}")
    print(f"  d_model = {d_model}")

    # ========== NumPy 实现 ==========
    print("\n" + "-" * 40)
    print("NumPy 实现")
    print("-" * 40)

    np.random.seed(42)
    X = np.random.randn(batch_size, seq_len, d_model).astype(np.float32)
    gamma = np.ones(d_model).astype(np.float32)
    beta = np.zeros(d_model).astype(np.float32)

    print(f"\n输入 X[0, 0] (第一个样本，第一个位置):")
    print(f"  值: {X[0, 0].round(3)}")
    print(f"  均值: {X[0, 0].mean():.3f}")
    print(f"  标准差: {X[0, 0].std():.3f}")

    output = layer_norm_numpy(X, gamma, beta)

    print(f"\n归一化后 output[0, 0]:")
    print(f"  值: {output[0, 0].round(3)}")
    print(f"  均值: {output[0, 0].mean():.6f} (接近 0)")
    print(f"  标准差: {output[0, 0].std():.6f} (接近 1)")

    # ========== PyTorch 实现 ==========
    print("\n" + "-" * 40)
    print("PyTorch 实现")
    print("-" * 40)

    X_torch = torch.tensor(X)

    # LayerNorm
    ln = LayerNorm(d_model)
    output_ln = ln(X_torch)
    print(f"\nLayerNorm 输出形状: {output_ln.shape}")
    print(f"输出[0, 0] 均值: {output_ln[0, 0].mean().item():.6f}")
    print(f"输出[0, 0] 标准差: {output_ln[0, 0].std().item():.6f}")

    # RMSNorm
    rms = RMSNorm(d_model)
    output_rms = rms(X_torch)
    print(f"\nRMSNorm 输出形状: {output_rms.shape}")

    # ========== 残差连接的作用 ==========
    print("\n" + "-" * 40)
    print("残差连接的作用")
    print("-" * 40)

    print("""
为什么需要残差连接？

问题：深层网络的梯度消失
    Layer 1 → Layer 2 → ... → Layer 32
    梯度从 Layer 32 反向传播到 Layer 1 时会变得非常小

解决：残差连接
    output = x + Sublayer(x)

梯度分析：
    ∂output/∂x = 1 + ∂Sublayer(x)/∂x

    即使 ∂Sublayer(x)/∂x 很小，梯度也至少有 1
    → 梯度可以"直通"到前面的层

类比：
    没有残差：信息必须经过所有处理
    有残差：信息有"快速通道"直接传递

结果：
    - 可以训练更深的网络
    - 收敛更快
    - 效果更好
    """)

    # ========== Post-Norm vs Pre-Norm ==========
    print("\n" + "-" * 40)
    print("Post-Norm vs Pre-Norm")
    print("-" * 40)

    print("""
两种 Add & Norm 的顺序：

Post-Norm（原始 Transformer）：
    output = LayerNorm(x + Sublayer(x))

    流程：x → Sublayer → Add → Norm → output

    特点：
        - 训练可能不稳定
        - 需要 warmup
        - 原始论文使用

Pre-Norm（GPT-2, LLaMA）：
    output = x + Sublayer(LayerNorm(x))

    流程：x → Norm → Sublayer → Add → output

    特点：
        - 训练更稳定
        - 不需要 warmup
        - 现代模型常用

为什么 Pre-Norm 更稳定？
    - Norm 在 Sublayer 之前，控制了输入的范围
    - 残差连接更"纯净"，直接加原始 x
    - 梯度流动更顺畅
    """)

    print("=" * 60)
    print("✅ Layer Normalization 演示完成！")
    print("=" * 60)

