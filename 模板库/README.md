# 📋 模板库

> **标准化的模板，让学习记录更规范、更高效**

---

## 📂 模板清单

| 模板文件 | 用途 | 使用场景 |
|----------|------|----------|
| [PHASE-TEMPLATE.md](./PHASE-TEMPLATE.md) | 阶段说明 | 新建一个 Phase 时使用 |
| [TOPIC-TEMPLATE.md](./TOPIC-TEMPLATE.md) | 专题说明 | 新建一个 Topic 时使用 |
| [UNDERSTANDING-TEMPLATE.md](./UNDERSTANDING-TEMPLATE.md) | 理解记录 | 记录每轮理解过程 |
| [PRACTICE-TEMPLATE.md](./PRACTICE-TEMPLATE.md) | 实践记录 | 记录代码实践项目 |
| [VERIFICATION-TEMPLATE.md](./VERIFICATION-TEMPLATE.md) | 验证记录 | 记录验证检验结果 |
| [SUMMARY-TEMPLATE.md](./SUMMARY-TEMPLATE.md) | 总结归档 | 专题完成后的总结 |
| [BLOCKER-TEMPLATE.md](./BLOCKER-TEMPLATE.md) | 卡点记录 | 记录学习中的困惑和阻塞点 |
| [WEEKLY-REVIEW-TEMPLATE.md](./WEEKLY-REVIEW-TEMPLATE.md) | 周复盘 | 每周学习复盘 |
| [PHASE-ASSESSMENT-TEMPLATE.md](./PHASE-ASSESSMENT-TEMPLATE.md) | 阶段评估 | Phase结束时综合考核 |
| [STRATEGY-TEMPLATE.md](./STRATEGY-TEMPLATE.md) | 教学策略 | 沉淀有效的教学方法 |
| [BLOCKER-PATTERN-TEMPLATE.md](./BLOCKER-PATTERN-TEMPLATE.md) | 卡点模式 | 沉淀常见卡点及解决方案 |

---

## 🔄 模板与学习闭环的对应关系

```
学习闭环：认识 → 理解 → 实践 → 验证 → 总结
              │      │      │      │
              ↓      ↓      ↓      ↓
模板对应：  TOPIC  UNDER  PRAC  VERI  SUMM
            -ANDING-TICE -FICA -ARY
                          -TION
```

**辅助模板：**
- `BLOCKER-TEMPLATE` → 贯穿全程，随时记录卡点
- `WEEKLY-REVIEW-TEMPLATE` → 每周复盘，宏观把控

---

## 📖 使用说明

### 新建专题时
```bash
# 1. 复制专题模板
cp 模板库/TOPIC-TEMPLATE.md 01-Phase0-基础准备/Topic-XX-新专题/README.md

# 2. 在专题目录下创建子目录
mkdir -p 01-认识 02-理解 03-实践 04-验证 05-总结
```

### 记录学习过程时
```bash
# 理解阶段
cp 模板库/UNDERSTANDING-TEMPLATE.md 02-理解/round-01.md

# 实践阶段
cp 模板库/PRACTICE-TEMPLATE.md 03-实践/project-description.md

# 验证阶段
cp 模板库/VERIFICATION-TEMPLATE.md 04-验证/verification.md

# 总结阶段
cp 模板库/SUMMARY-TEMPLATE.md 05-总结/summary.md
```

### 日常记录时
```bash
# 记录卡点（可以放在专题目录或日志目录）
cp 模板库/BLOCKER-TEMPLATE.md 日志/blockers.md

# 周复盘
cp 模板库/WEEKLY-REVIEW-TEMPLATE.md 日志/weekly-reviews/2025-W50-review.md
```

---

## ✏️ 模板维护

- **新增模板**：在本目录创建，并更新本 README
- **修改模板**：直接编辑模板文件，已使用的副本不受影响
- **命名规范**：`功能名-TEMPLATE.md`，全大写

---

## 📊 模板统计

- **总数**：11 个
- **最后更新**：2025-12-09

---

> "好的模板是高效学习的脚手架。"

