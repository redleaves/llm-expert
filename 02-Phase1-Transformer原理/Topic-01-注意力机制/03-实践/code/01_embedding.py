"""
01_embedding.py - Embedding + Positional Encoding

这是 Transformer 的第一步：将 token ID 转换为向量，并注入位置信息。

流程：
    Token IDs → Token Embedding → + Positional Encoding → 输出

关键概念：
    1. Token Embedding：学习每个词的向量表示
    2. Positional Encoding：注入位置信息（Attention 本身不感知位置）

作者：LLM 学习之旅
日期：2025-12-23
"""

import numpy as np
import torch
import torch.nn as nn
import math


# =============================================================================
# Part 1: NumPy 实现（理解原理）
# =============================================================================

def token_embedding_numpy(token_ids: np.ndarray, vocab_size: int, d_model: int) -> np.ndarray:
    """
    Token Embedding - 将 token ID 转换为向量
    
    原理：
        - 每个 token 有一个唯一的 ID（0 到 vocab_size-1）
        - 维护一个 Embedding 矩阵 (vocab_size, d_model)
        - 通过查表（look-up）获取每个 token 的向量
    
    Args:
        token_ids: 形状 (batch_size, seq_len)，值范围 [0, vocab_size)
        vocab_size: 词表大小
        d_model: 嵌入维度
    
    Returns:
        形状 (batch_size, seq_len, d_model)
    
    例子：
        token_ids = [[1, 2, 3]]  # batch_size=1, seq_len=3
        # 假设 vocab_size=10, d_model=4
        # Embedding 矩阵 (10, 4)
        # 输出 = Embedding[1], Embedding[2], Embedding[3]
        # 形状 (1, 3, 4)
    """
    # 创建 Embedding 矩阵（实际训练中这是可学习的参数）
    # 使用 Xavier 初始化
    np.random.seed(42)  # 固定随机种子，便于复现
    embedding_matrix = np.random.randn(vocab_size, d_model) * np.sqrt(2.0 / (vocab_size + d_model))
    
    # 查表：直接用 token_ids 作为索引
    # token_ids: (batch_size, seq_len)
    # embedding_matrix: (vocab_size, d_model)
    # 输出: (batch_size, seq_len, d_model)
    return embedding_matrix[token_ids]


def positional_encoding_numpy(seq_len: int, d_model: int) -> np.ndarray:
    """
    Positional Encoding - 生成位置编码
    
    原理：
        - Self-Attention 是排列不变的（不感知位置）
        - 需要显式注入位置信息
        - 使用正弦/余弦函数生成位置编码
    
    公式：
        PE(pos, 2i)   = sin(pos / 10000^(2i/d_model))
        PE(pos, 2i+1) = cos(pos / 10000^(2i/d_model))
    
    其中：
        pos: 位置（0 到 seq_len-1）
        i: 维度索引（0 到 d_model/2-1）
    
    为什么用正弦/余弦？
        1. 值域固定在 [-1, 1]，不会随位置增大
        2. 不同频率编码不同尺度的位置信息
        3. 可以学习相对位置关系（PE(pos+k) 可以表示为 PE(pos) 的线性变换）
    
    Args:
        seq_len: 序列长度
        d_model: 嵌入维度
    
    Returns:
        形状 (seq_len, d_model)
    """
    # 创建位置矩阵
    position = np.arange(seq_len)[:, np.newaxis]  # (seq_len, 1)
    
    # 创建维度索引
    div_term = np.exp(np.arange(0, d_model, 2) * (-np.log(10000.0) / d_model))
    # div_term = 1 / 10000^(2i/d_model)
    # 形状: (d_model/2,)
    
    # 计算位置编码
    pe = np.zeros((seq_len, d_model))
    pe[:, 0::2] = np.sin(position * div_term)  # 偶数维度用 sin
    pe[:, 1::2] = np.cos(position * div_term)  # 奇数维度用 cos
    
    return pe


def embedding_with_position_numpy(token_ids: np.ndarray, vocab_size: int, d_model: int) -> np.ndarray:
    """
    完整的 Embedding 层：Token Embedding + Positional Encoding
    
    Args:
        token_ids: 形状 (batch_size, seq_len)
        vocab_size: 词表大小
        d_model: 嵌入维度
    
    Returns:
        形状 (batch_size, seq_len, d_model)
    """
    batch_size, seq_len = token_ids.shape
    
    # Step 1: Token Embedding
    token_emb = token_embedding_numpy(token_ids, vocab_size, d_model)
    # (batch_size, seq_len, d_model)
    
    # Step 2: Positional Encoding
    pos_enc = positional_encoding_numpy(seq_len, d_model)
    # (seq_len, d_model)
    
    # Step 3: 相加（广播）
    # token_emb: (batch_size, seq_len, d_model)
    # pos_enc:   (seq_len, d_model) → 广播为 (1, seq_len, d_model)
    output = token_emb + pos_enc
    
    return output


# =============================================================================
# Part 2: PyTorch 实现（用于实际训练）
# =============================================================================

class TokenEmbedding(nn.Module):
    """Token Embedding 层"""
    
    def __init__(self, vocab_size: int, d_model: int):
        super().__init__()
        self.embedding = nn.Embedding(vocab_size, d_model)
        self.d_model = d_model
    
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Args:
            x: (batch_size, seq_len)，token IDs
        Returns:
            (batch_size, seq_len, d_model)
        """
        # 乘以 sqrt(d_model) 是原始 Transformer 的做法
        # 目的是让 embedding 的值和 positional encoding 在同一尺度
        return self.embedding(x) * math.sqrt(self.d_model)


class PositionalEncoding(nn.Module):
    """Positional Encoding 层（使用正弦/余弦函数）"""

    def __init__(self, d_model: int, max_seq_len: int = 512, dropout: float = 0.1):
        super().__init__()
        self.dropout = nn.Dropout(p=dropout)

        # 预计算位置编码（不需要训练）
        pe = torch.zeros(max_seq_len, d_model)
        position = torch.arange(0, max_seq_len, dtype=torch.float).unsqueeze(1)
        div_term = torch.exp(torch.arange(0, d_model, 2).float() * (-math.log(10000.0) / d_model))

        pe[:, 0::2] = torch.sin(position * div_term)
        pe[:, 1::2] = torch.cos(position * div_term)

        # 添加 batch 维度: (max_seq_len, d_model) → (1, max_seq_len, d_model)
        pe = pe.unsqueeze(0)

        # 注册为 buffer（不是参数，但会随模型保存）
        self.register_buffer('pe', pe)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Args:
            x: (batch_size, seq_len, d_model)
        Returns:
            (batch_size, seq_len, d_model)
        """
        seq_len = x.size(1)
        x = x + self.pe[:, :seq_len, :]
        return self.dropout(x)


class TransformerEmbedding(nn.Module):
    """完整的 Embedding 层：Token Embedding + Positional Encoding"""

    def __init__(self, vocab_size: int, d_model: int, max_seq_len: int = 512, dropout: float = 0.1):
        super().__init__()
        self.token_embedding = TokenEmbedding(vocab_size, d_model)
        self.positional_encoding = PositionalEncoding(d_model, max_seq_len, dropout)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Args:
            x: (batch_size, seq_len)，token IDs
        Returns:
            (batch_size, seq_len, d_model)
        """
        return self.positional_encoding(self.token_embedding(x))


# =============================================================================
# Part 3: 测试和演示
# =============================================================================

if __name__ == "__main__":
    print("=" * 60)
    print("Embedding + Positional Encoding 演示")
    print("=" * 60)

    # 配置
    vocab_size = 100
    d_model = 8
    batch_size = 2
    seq_len = 4

    # 创建测试数据
    token_ids = np.array([
        [1, 5, 3, 7],   # 第一个句子
        [2, 8, 4, 6]    # 第二个句子
    ])

    print(f"\n配置：vocab_size={vocab_size}, d_model={d_model}")
    print(f"输入 token_ids 形状: {token_ids.shape}")
    print(f"token_ids:\n{token_ids}")

    # ========== NumPy 实现 ==========
    print("\n" + "-" * 40)
    print("NumPy 实现")
    print("-" * 40)

    # Token Embedding
    token_emb = token_embedding_numpy(token_ids, vocab_size, d_model)
    print(f"\nToken Embedding 形状: {token_emb.shape}")
    print(f"Token Embedding[0, 0] (第一个句子第一个词):\n{token_emb[0, 0]}")

    # Positional Encoding
    pos_enc = positional_encoding_numpy(seq_len, d_model)
    print(f"\nPositional Encoding 形状: {pos_enc.shape}")
    print(f"位置 0 的编码: {pos_enc[0]}")
    print(f"位置 1 的编码: {pos_enc[1]}")

    # 完整 Embedding
    output = embedding_with_position_numpy(token_ids, vocab_size, d_model)
    print(f"\n完整输出形状: {output.shape}")

    # ========== PyTorch 实现 ==========
    print("\n" + "-" * 40)
    print("PyTorch 实现")
    print("-" * 40)

    # 创建模型
    embedding_layer = TransformerEmbedding(vocab_size, d_model, max_seq_len=32, dropout=0.0)

    # 前向传播
    token_ids_torch = torch.tensor(token_ids, dtype=torch.long)
    output_torch = embedding_layer(token_ids_torch)

    print(f"\n输入形状: {token_ids_torch.shape}")
    print(f"输出形状: {output_torch.shape}")
    print(f"输出[0, 0] (第一个句子第一个词):\n{output_torch[0, 0].detach().numpy()}")

    # ========== 可视化位置编码 ==========
    print("\n" + "-" * 40)
    print("位置编码可视化（前 4 个位置，前 8 个维度）")
    print("-" * 40)

    pe = positional_encoding_numpy(seq_len, d_model)
    print("\n位置编码矩阵:")
    print("维度:     ", end="")
    for i in range(d_model):
        print(f"  dim{i}  ", end="")
    print()

    for pos in range(seq_len):
        print(f"位置 {pos}: ", end="")
        for dim in range(d_model):
            print(f"{pe[pos, dim]:7.3f} ", end="")
        print()

    print("\n" + "=" * 60)
    print("✅ Embedding 演示完成！")
    print("=" * 60)

