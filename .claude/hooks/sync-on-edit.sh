#!/bin/bash
# PostToolUse hook -- 当在 Topic 目录下写入文件后，自动同步进度

PROJECT_DIR="${CLAUDE_PROJECT_DIR:-/Users/weixiaofeng/coding/LLM-Expert-Journey}"
cd "$PROJECT_DIR"

INPUT=$(cat)
FILE_PATH=$(echo "$INPUT" | python3 -c "import sys,json; d=json.load(sys.stdin); print(d.get('tool_input',{}).get('file_path',''))" 2>/dev/null)

if echo "$FILE_PATH" | grep -qE 'Phase.*/Topic-'; then
    python3 scripts/sync-progress.py 2>/dev/null
fi
