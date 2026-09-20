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

## 🔄 round-XX 使用指南

### 设计理念

`round-XX` 用于支持"理解阶段"的**多轮迭代学习**，确保学生真正理解知识点。

### 何时创建新 round？

✅ **应该创建新 round 的情况**：
- 学习**新的大知识点**（如：装饰器 → 生成器 → 上下文管理器）
- 学生明确表示"不理解"，需要**重新讲解**同一知识点
- 遇到**卡点**，需要换个角度/方法再讲解

❌ **不应该创建新 round（应追加到当前 round）**：
- 同一知识体系的**不同子知识点**（如：基础装饰器 → 带参数装饰器 → 多装饰器叠加）
- 学生**一次性就理解**的内容
- 仅仅是**补充细节或示例**

### 单个 round 文件的组织

一个 round 文件内部应该：
- 🔥 用**语义标识**区分重点（见下方标识系统）
- 📚 按**知识点分章节**（可包含多个相关知识点）
- ✅ 标记**理解状态**（已理解/待深入/有疑问）

### 语义标识系统

| 标识 | 含义 | 使用场景 |
|------|------|----------|
| 🔥 **核心重点** | 必须掌握的核心概念 | 装饰器本质、闭包原理 |
| ⚠️ **易错点** | 容易理解错误的地方 | 装饰顺序、作用域陷阱 |
| 💡 **关键洞察** | 深刻理解的要点 | 装饰器就是函数包装函数 |
| 🔍 **细节补充** | 补充说明，非核心 | 私有约定、命名规范 |
| ❓ **学生疑问** | 学生主动提出的问题 | 导入机制、命名空间 |
| 📌 **实践要点** | 写代码时需要注意的 | `*args, **kwargs` 的使用 |

### 示例对比

**✅ 正确做法**：
```
round-01.md（装饰器完整知识体系）
├── 1. 基础装饰器 🔥
├── 2. 带参数的装饰器 🔥
├── 3. 多装饰器叠加 ⚠️
├── 4. functools.wraps 🔍
└── 5. 类装饰器 🔍
```

**❌ 错误做法**：
```
round-01.md（只有基础装饰器）
round-02.md（带参数装饰器）← 不应该，应追加到 round-01
round-03.md（多装饰器叠加）← 不应该，应追加到 round-01
```

### 何时进入下一个 round？

参考模板底部的"下一步"指引：
- 理解程度 ≥ 8 分 → 进入实践阶段
- 理解程度 < 8 分 → 创建 round-[X+1].md 继续理解
- 有明确卡点 → 记录到 BLOCKER-TEMPLATE，在新 round 中重点攻克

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

