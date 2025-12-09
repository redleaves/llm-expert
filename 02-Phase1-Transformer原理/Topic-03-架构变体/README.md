# 🏗 Topic: 架构变体

> **从 BERT 到 LLaMA：理解不同的设计选择**

---

## 📋 专题卡片

| 项目 | 内容 |
|------|------|
| **所属阶段** | Phase 1 - Transformer原理 |
| **预计时长** | 2-3 周 |
| **前置知识** | 注意力机制, 位置编码 |
| **核心目标** | 理解现代 LLM 的架构设计，实现 Mini-Transformer |

---

## 🎯 学习目标

完成本专题后，你应该能够：

- [ ] 理解 Encoder-only vs Decoder-only 架构
- [ ] 理解 Pre-Norm vs Post-Norm
- [ ] 理解 RMSNorm vs LayerNorm
- [ ] 理解 SwiGLU vs ReLU
- [ ] 理解 GQA (Grouped Query Attention)
- [ ] 从零实现完整的 Mini-Transformer

---

## 📚 学习资源

### 论文
- **GPT-1/2/3** 系列
- **LLaMA** (2023) - 现代 LLM 架构
- **LLaMA 2** (2023)

### 代码
- nanoGPT
- LLaMA 官方代码

---

## 📂 核心知识点

### 1. 架构类型
| 类型 | 代表模型 | 用途 |
|------|----------|------|
| Encoder-only | BERT | 理解任务 |
| Decoder-only | GPT | 生成任务 |
| Encoder-Decoder | T5 | Seq2Seq |

### 2. 现代 LLM 标配（LLaMA风格）
- Decoder-only
- Pre-Norm (先归一化再计算)
- RMSNorm (更快的归一化)
- RoPE (旋转位置编码)
- SwiGLU (更好的激活函数)
- GQA (减少 KV Cache)

### 3. 关键对比

**Pre-Norm vs Post-Norm**：
```
Pre-Norm:  x + Attn(Norm(x))
Post-Norm: Norm(x + Attn(x))
```
Pre-Norm 训练更稳定

**RMSNorm vs LayerNorm**：
RMSNorm 去掉了均值，更快

---

## 💻 核心实践项目

### 项目：从零实现 Mini-Transformer (LLaMA风格)

包含：
- RMSNorm
- RoPE
- SwiGLU
- Multi-Head Attention
- 完整的 Transformer Block

---

## ✅ 检验标准

- [ ] 能画出 LLaMA 架构图
- [ ] 能解释每个设计选择的原因
- [ ] Mini-Transformer 能训练并生成文本
- [ ] 能对比不同架构的优缺点

---

## 📅 进度追踪

| 环节 | 状态 | 完成日期 |
|------|------|----------|
| 认识 | ⬜ | - |
| 理解 | ⬜ | - |
| 实践 | ⬜ | - |
| 验证 | ⬜ | - |
| 总结 | ⬜ | - |

---

> 开始日期：__________
> 
> 完成日期：__________

