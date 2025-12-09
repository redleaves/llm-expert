# 🎯 Topic: 预训练目标

> **定义模型要学习什么**

---

## 📋 专题卡片

| 项目 | 内容 |
|------|------|
| **所属阶段** | Phase 2 - LLM核心实现 |
| **预计时长** | 2 周 |
| **前置知识** | Tokenization |
| **核心目标** | 理解并实现 Causal Language Modeling |

---

## 🎯 学习目标

- [ ] 理解 Causal LM (GPT) 目标
- [ ] 理解 Masked LM (BERT) 目标
- [ ] 实现完整的训练循环
- [ ] 理解 Cross Entropy Loss
- [ ] 理解 Perplexity 指标

---

## 📂 核心知识点

### Causal LM
```
目标：预测下一个 token
P(x_t | x_1, ..., x_{t-1})
```

### Masked LM
```
目标：预测被遮蔽的 token
P(x_mask | context)
```

---

## ✅ 检验标准

- [ ] 能解释 CLM 和 MLM 的区别
- [ ] 能实现完整的训练循环
- [ ] 理解 Loss 曲线的含义

---

> 待完善...

