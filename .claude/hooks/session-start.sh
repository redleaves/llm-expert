#!/bin/bash
# SessionStart hook -- 在学习会话开始时显示当前进度摘要
# stdout 的内容会作为上下文注入给 Claude

PROJECT_DIR="${CLAUDE_PROJECT_DIR:-/Users/weixiaofeng/coding/LLM-Expert-Journey}"
cd "$PROJECT_DIR"
python3 scripts/sync-progress.py --summary 2>/dev/null || true
