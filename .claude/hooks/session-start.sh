#!/bin/bash
# SessionStart hook -- 注入 NEXT.md 学习指针（唯一进度真相源）
# stdout 的内容会作为上下文注入给 Claude
# 注意：不再自动改写 PROGRESS-DASHBOARD.md，看板由导师手动维护

PROJECT_DIR="${CLAUDE_PROJECT_DIR:-/Users/weixiaofeng/coding/LLM-Expert-Journey}"
cd "$PROJECT_DIR"

if [ -f NEXT.md ]; then
    echo "📍 以下是 NEXT.md 学习指针（开始学习只读这个文件；结束学习前必须更新它）："
    echo
    cat NEXT.md
else
    echo "⚠️ NEXT.md 不存在。请先与学生确认当前位置，重建学习指针后再开始教学。"
    python3 scripts/sync-progress.py 2>/dev/null || true
fi