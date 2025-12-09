# 👁 Topic: 注意力机制

> **Transformer 的核心：Attention Is All You Need**

---

## 📋 专题卡片

| 项目 | 内容 |
|------|------|
| **所属阶段** | Phase 1 - Transformer原理 |
| **预计时长** | 2-3 周 |
| **前置知识** | Phase 0 完成, 线性代数 |
| **核心目标** | 深入理解并实现 Multi-Head Self-Attention |

---

## 🎯 学习目标

完成本专题后，你应该能够：

- [ ] 理解 Attention 的直觉（为什么需要）
- [ ] 理解 Q、K、V 的作用
- [ ] 推导 Scaled Dot-Product Attention 公式
- [ ] 理解 Multi-Head 的意义
- [ ] 理解 Attention Mask 的作用
- [ ] 手写 Multi-Head Self-Attention
- [ ] 分析 Attention 的计算复杂度

---

## 📚 学习资源

### 必读论文
- **Attention Is All You Need** (2017) - 精读3遍

### 视频
- 李宏毅《Transformer》讲解
- Jay Alammar 的 Transformer 可视化

### 代码
- nanoGPT 中的 attention 实现
- HuggingFace transformers 源码

---

## 📂 核心知识点

### 1. Attention 公式

```
Attention(Q, K, V) = softmax(QK^T / √d_k) V
```

### 2. 为什么要 Scale？
- 避免点积过大导致 softmax 梯度消失
- 除以 √d_k 保持方差稳定

### 3. Multi-Head Attention
```
MultiHead(Q, K, V) = Concat(head_1, ..., head_h) W^O
where head_i = Attention(QW_i^Q, KW_i^K, VW_i^V)
```

### 4. Self-Attention vs Cross-Attention
- Self: Q, K, V 来自同一序列
- Cross: Q 来自一个序列，K, V 来自另一个

---

## 💻 实践项目

### 项目：手写 Multi-Head Self-Attention

```python
class MultiHeadAttention(nn.Module):
    def __init__(self, d_model, n_heads):
        # TODO: 实现
        pass
    
    def forward(self, x, mask=None):
        # TODO: 实现
        pass
```

---

## ✅ 检验标准

- [ ] 能画出 Attention 的计算流程图
- [ ] 能解释 Q, K, V 分别代表什么
- [ ] 能解释为什么是 O(n²) 复杂度
- [ ] 代码能正确运行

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

