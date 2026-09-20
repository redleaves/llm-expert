# Transformer 手写实现项目

> **日期**：2025-12-23  
> **阶段**：Phase 1 - Transformer 原理  
> **专题**：注意力机制  
> **环节**：实践阶段

---

## 🎯 项目目标

通过手写代码，深入理解 Transformer 的每个组件：

1. ✅ 理解 Embedding 和 Positional Encoding
2. ✅ 理解 Self-Attention 机制
3. ✅ 理解 Multi-Head Attention
4. ✅ 理解 Feed-Forward Network
5. ✅ 理解 Add & Norm（残差连接 + 层归一化）
6. ✅ 理解 Encoder 和 Decoder 的区别
7. ✅ 理解训练和推理的完整流程

---

## 📂 项目结构

```
03-实践/
├── project-description.md     # 本文件
├── code/
│   ├── 01_embedding.py        # Embedding + Positional Encoding
│   ├── 02_attention.py        # Self-Attention（单头）
│   ├── 03_multi_head.py       # Multi-Head Attention
│   ├── 04_feed_forward.py     # Feed-Forward Network
│   ├── 05_layer_norm.py       # Layer Normalization
│   ├── 06_encoder.py          # Encoder Block
│   ├── 07_decoder.py          # Decoder Block
│   ├── 08_transformer.py      # 完整 Transformer
│   ├── 09_train.py            # 训练流程
│   ├── 10_inference.py        # 推理流程
│   └── utils.py               # 工具函数
└── tests/
    └── test_all.py            # 测试脚本
```

---

## 🔧 技术选择

### 实现方式

| 组件 | 实现方式 | 原因 |
|------|---------|------|
| 基础组件 | NumPy + PyTorch | 先用 NumPy 理解原理，再用 PyTorch 实现 |
| 完整模型 | PyTorch | 方便训练和使用 GPU |
| 可视化 | Matplotlib | 可视化 Attention 权重 |

### 模型配置（Mini-Transformer）

```python
config = {
    "vocab_size": 1000,      # 词表大小（小规模）
    "d_model": 64,           # 嵌入维度
    "n_heads": 4,            # 注意力头数
    "d_ff": 256,             # FFN 中间层维度
    "n_layers": 2,           # 层数
    "max_seq_len": 32,       # 最大序列长度
    "dropout": 0.1           # Dropout 比例
}
```

---

## 📚 学习路径

### 阶段 1：理解基础组件

1. **Embedding + Positional Encoding**
   - Token Embedding：将 token ID 转换为向量
   - Positional Encoding：注入位置信息

2. **Self-Attention**
   - Q、K、V 的计算
   - Attention Score 的计算
   - 缩放和 Softmax
   - 加权求和

3. **Multi-Head Attention**
   - 多个头并行计算
   - 拼接和投影

4. **Feed-Forward Network**
   - 两层全连接
   - 激活函数

5. **Layer Normalization**
   - 归一化机制
   - 残差连接

### 阶段 2：组装完整模型

1. **Encoder Block**
   - Multi-Head Attention + Add & Norm
   - FFN + Add & Norm

2. **Decoder Block**
   - Masked Multi-Head Attention + Add & Norm
   - Cross-Attention + Add & Norm
   - FFN + Add & Norm

3. **完整 Transformer**
   - Encoder 堆叠
   - Decoder 堆叠
   - 输出层

### 阶段 3：训练和推理

1. **训练流程**
   - 数据准备
   - 前向传播
   - 损失计算
   - 反向传播
   - 参数更新

2. **推理流程**
   - 自回归生成
   - 贪婪搜索 vs Beam Search
   - 温度采样

---

## ✅ 验收标准

### 代码正确性

- [ ] 所有组件的维度变换正确
- [ ] Attention 权重和为 1
- [ ] Causal Mask 正确阻断未来信息
- [ ] 训练时 Loss 能够下降
- [ ] 推理时能生成合理的输出

### 理解深度

- [ ] 能解释每行代码的作用
- [ ] 能手动计算一个简单例子
- [ ] 能修改代码实现变体
- [ ] 能调试维度不匹配的错误

---

## 🚀 开始学习

按顺序学习每个文件，每个文件都有详细注释。

**建议学习方式**：
1. 阅读代码和注释
2. 运行测试，观察输出
3. 修改参数，观察变化
4. 尝试自己实现，对比差异

**Let's Go!** 💪

