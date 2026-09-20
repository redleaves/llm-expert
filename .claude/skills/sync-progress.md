---
name: sync-progress
description: 手动同步学习进度 -- 扫描所有 Topic 目录并更新 PROGRESS-DASHBOARD.md
argument-hint: [--summary|--check|--json]
---

# sync-progress

扫描所有 Phase/Topic 目录，根据实际文件内容更新 `PROGRESS-DASHBOARD.md`。

## 用法

```
/sync-progress              # 完整同步：扫描 + 更新 dashboard
/sync-progress --summary    # 仅打印进度摘要，不修改文件
/sync-progress --check      # 检查哪些目录有变化
/sync-progress --json       # JSON 格式输出
```

## 工作机制

1. 遍历 `[0-9][0-9]-Phase*/Topic-*/` 下的所有专题目录
2. 检查每个专题的 5 个阶段目录（认识/理解/实践/验证/总结）是否有实质内容
3. 更新 `PROGRESS-DASHBOARD.md` 中的状态表、统计数据和进度信息

## 自动触发

此脚本也由以下 Claude Code hooks 自动调用：
- **SessionStart**: 每次新会话开始时显示进度摘要
- **Stop**: 每次会话结束时自动同步
- **PostToolUse** (Edit/Write): 在 Topic 目录下写入文件后自动同步
