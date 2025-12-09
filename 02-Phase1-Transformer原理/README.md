# 🔮 Phase 1: Transformer 原理

> **深入理解 Transformer，这是 LLM 的核心**

---

## 📋 阶段概览

| 项目 | 内容 |
|------|------|
| **目标** | 彻底理解 Transformer 架构，能从零实现 |
| **时长** | 6-8 周 |
| **前置要求** | Phase 0 完成 |
| **产出** | 从零实现 Mini-Transformer 并训练成功 |

---

## 📚 专题列表

| 序号 | 专题 | 时长 | 状态 |
|------|------|------|------|
| 1 | [注意力机制](./Topic-01-注意力机制/) | 2-3周 | ⏳ 待开始 |
| 2 | [位置编码](./Topic-02-位置编码/) | 1-2周 | ⏳ 待开始 |
| 3 | [架构变体](./Topic-03-架构变体/) | 2-3周 | ⏳ 待开始 |

---

## 🎯 阶段目标

完成本阶段后，你应该能够：

- [ ] 手写 Multi-Head Self-Attention
- [ ] 解释 Q、K、V 的作用和意义
- [ ] 理解并实现 RoPE 位置编码
- [ ] 理解 Pre-Norm vs Post-Norm 的区别
- [ ] 从零实现完整的 Transformer Block
- [ ] 在小数据集上训练出能生成文本的模型

---

## 📖 核心论文

必读论文（按顺序）：
1. **Attention Is All You Need** (2017) - Transformer 原论文
2. **RoPE** (2021) - 旋转位置编码
3. **GPT-2** (2019) - Decoder-only 架构
4. **LLaMA** (2023) - 现代 LLM 架构

---

## 💻 核心实践项目

### 项目：从零实现 Mini-Transformer

**代码结构**：
```
03-实践/code/
├── attention.py      # Multi-Head Attention
├── ffn.py           # Feed-Forward Network
├── embedding.py     # Token + Position Embedding
├── transformer.py   # Transformer Block
├── model.py         # 完整 GPT 模型
├── tokenizer.py     # 简单分词器
├── train.py         # 训练脚本
└── generate.py      # 生成脚本
```

**要求**：
- 不使用 nn.TransformerEncoder
- 每一行代码都要理解
- 能生成连贯的文本

---

## ✅ 阶段检验标准

- [ ] 能手推 Attention 的矩阵运算
- [ ] 能解释为什么 Attention 是 O(n²)
- [ ] 能画出 Transformer 架构图并解释每个组件
- [ ] Mini-Transformer 能训练并生成文本

---

> 开始日期：__________
> 
> 完成日期：__________

