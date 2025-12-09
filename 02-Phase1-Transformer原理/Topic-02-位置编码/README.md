# 📍 Topic: 位置编码

> **让 Transformer 理解序列顺序**

---

## 📋 专题卡片

| 项目 | 内容 |
|------|------|
| **所属阶段** | Phase 1 - Transformer原理 |
| **预计时长** | 1-2 周 |
| **前置知识** | 注意力机制, 三角函数 |
| **核心目标** | 理解并实现 RoPE 位置编码 |

---

## 🎯 学习目标

完成本专题后，你应该能够：

- [ ] 理解为什么 Transformer 需要位置编码
- [ ] 理解正弦位置编码的设计思想
- [ ] 理解绝对位置 vs 相对位置编码
- [ ] 理解并实现 RoPE (Rotary Position Embedding)
- [ ] 了解 ALiBi 位置编码
- [ ] 理解位置编码与长度外推的关系

---

## 📚 学习资源

### 论文
- **RoPE: Rotary Position Embedding** (2021)
- **ALiBi: Train Short, Test Long** (2021)

### 博客
- 苏剑林关于 RoPE 的博客
- EleutherAI RoPE 讲解

---

## 📂 核心知识点

### 1. 为什么需要位置编码？
Attention 是排列不变的（permutation invariant），不包含位置信息

### 2. 正弦位置编码（原始Transformer）
```
PE(pos, 2i) = sin(pos / 10000^(2i/d))
PE(pos, 2i+1) = cos(pos / 10000^(2i/d))
```

### 3. RoPE 核心思想
将位置信息编码到旋转矩阵中：
```
q_rotated = q * cos(θ) + rotate_half(q) * sin(θ)
```

优点：
- 相对位置信息通过内积自然体现
- 更好的长度外推能力

### 4. ALiBi
不加位置编码，而是在 attention score 上加位置偏置

---

## 💻 实践项目

### 项目：实现 RoPE

```python
def apply_rotary_pos_emb(q, k, cos, sin):
    # TODO: 实现
    pass
```

---

## ✅ 检验标准

- [ ] 能解释为什么需要位置编码
- [ ] 能实现正弦位置编码
- [ ] 能实现 RoPE
- [ ] 能解释 RoPE 的优势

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

