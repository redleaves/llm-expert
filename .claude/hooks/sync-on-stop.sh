#!/bin/bash
# Stop hook -- 会话结束时自动同步进度到 PROGRESS-DASHBOARD.md
# 异步执行，不阻塞会话关闭

PROJECT_DIR="${CLAUDE_PROJECT_DIR:-/Users/weixiaofeng/coding/LLM-Expert-Journey}"
cd "$PROJECT_DIR"
python3 scripts/sync-progress.py
