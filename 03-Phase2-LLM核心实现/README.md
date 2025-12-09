# 🚀 Phase 2: LLM 核心实现

> **掌握完整的 LLM 训练流程**

---

## 📋 阶段概览

| 项目 | 内容 |
|------|------|
| **目标** | 掌握从数据到模型的完整训练流程 |
| **时长** | 6-8 周 |
| **前置要求** | Phase 1 完成 |
| **产出** | 训练出能生成连贯文本的小型语言模型 |

---

## 📚 专题列表

| 序号 | 专题 | 时长 | 状态 |
|------|------|------|------|
| 1 | [Tokenization](./Topic-01-Tokenization/) | 1-2周 | ⏳ 待开始 |
| 2 | [预训练目标](./Topic-02-预训练目标/) | 2周 | ⏳ 待开始 |
| 3 | [训练技术](./Topic-03-训练技术/) | 2-3周 | ⏳ 待开始 |

---

## 🎯 阶段目标

完成本阶段后，你应该能够：

- [ ] 理解 BPE/SentencePiece 分词原理
- [ ] 训练自己的 Tokenizer
- [ ] 理解 Causal LM 和 Masked LM 的区别
- [ ] 实现完整的训练循环
- [ ] 使用混合精度训练
- [ ] 使用学习率调度（Warmup + Cosine Decay）
- [ ] 训练出10M+参数的语言模型

---

## 📖 核心知识点

### Tokenization
- BPE (Byte Pair Encoding)
- WordPiece
- SentencePiece
- Tokenizer 训练

### 预训练目标
- Causal Language Modeling (GPT)
- Masked Language Modeling (BERT)
- 下一句预测

### 训练技术
- 学习率调度
- 梯度裁剪
- 混合精度 (FP16/BF16)
- 梯度累积
- 权重衰减

---

## 💻 核心实践项目

### 项目：复现 nanoGPT 并训练自己的模型

**Step 1**: 运行 nanoGPT
- Clone nanoGPT
- 在 Shakespeare 数据集训练
- 理解每一行代码

**Step 2**: 改进 nanoGPT
- 添加 RoPE
- 添加 RMSNorm
- 添加 SwiGLU

**Step 3**: 训练自己的模型
- 收集中文语料
- 训练 Tokenizer
- 训练 10M 参数模型

---

## ✅ 阶段检验标准

- [ ] 能解释 BPE 算法
- [ ] 能从零实现训练循环
- [ ] 模型能生成连贯的文本
- [ ] 理解训练曲线的含义

---

> 开始日期：__________
> 
> 完成日期：__________

