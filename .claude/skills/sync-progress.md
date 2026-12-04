---
name: sync-progress
description: 只读扫描学习产出 -- 报告各 Topic 环节的产出文件数（不修改看板）
argument-hint: [--json]
---

# sync-progress

只读扫描所有 Phase/Topic 目录，报告每个环节（认识/理解/实践/验证/总结）的**产出文件数**。

## 用法

```
/sync-progress              # 输出扫描报告
/sync-progress --json       # JSON 格式输出
```

## ⚠️ 重要：本命令不修改任何文件

- `PROGRESS-DASHBOARD.md` 由导师按 `NEXT.md` **手动维护**（单一真相源）。
- 报告中的数字是产出文件数，**不是完成度**："目录里有文件" ≠ "环节完成"。
- 完成判据以 `NEXT.md` 的收口清单为准。

## 历史教训（为什么改为只读）

旧版脚本按"目录里有文件就打✅"自动改写看板，导致：
1. 把人工修正的"实践 🔄 (7/10)"回退成 ✅（违反导师规则"验证不通过不得标记完成"）
2. 每次运行累积一个多余的 `---` 分隔符

因此 2026-12-04 起：脚本只读化，Stop / PostToolUse 自动同步 hooks 已移除，
SessionStart hook 改为注入 NEXT.md 学习指针。

## 工作机制

1. 遍历 `[0-9][0-9]-Phase*/Topic-*/` 下的所有专题目录
2. 统计 5 个环节目录中的实质产出文件数（跳过隐藏文件、`__pycache__`、占位文件）
3. 打印报告，提示以 NEXT.md 为准