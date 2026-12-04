#!/usr/bin/env python3
"""
进度扫描报告脚本（只读）-- 扫描所有学习目录，报告各环节的产出文件情况。

⚠️ 本脚本【不修改】PROGRESS-DASHBOARD.md。
看板由导师按 NEXT.md 手动维护（单一真相源）。
历史教训：旧版按"目录里有文件就打✅"自动改写看板，曾把人工修正的
"实践 🔄 (7/10)"回退成 ✅，并累积了十几个多余的分隔符。

报告中的数字是【产出文件数】，不是完成度：
"目录里有文件" ≠ "环节完成"，完成判据以 NEXT.md 收口清单为准。

用法:
    python3 scripts/sync-progress.py           # 输出扫描报告
    python3 scripts/sync-progress.py --summary # 同上（兼容旧调用）
    python3 scripts/sync-progress.py --json    # JSON 格式报告
"""
import os
import re
import json
import argparse
from pathlib import Path
from collections import OrderedDict

# --- 配置 ---
PROJECT_ROOT = Path(os.environ.get('CLAUDE_PROJECT_DIR',
                    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

# 五个学习环节：目录名 → 显示名
STAGES = OrderedDict([
    ('01-认识', '认识'),
    ('02-理解', '理解'),
    ('03-实践', '实践'),
    ('04-验证', '验证'),
    ('05-总结', '总结'),
])

CONTENT_EXTS = {'.md', '.py', '.ipynb', '.js', '.ts', '.go', '.rs',
                '.cpp', '.c', '.java', '.yaml', '.yml', '.json', '.txt'}


def count_content_files(directory: Path) -> int:
    """统计目录中的实质产出文件数（跳过隐藏文件、缓存、占位文件）"""
    if not directory.exists():
        return 0

    count = 0
    for f in directory.rglob('*'):
        if not f.is_file():
            continue
        if f.name.startswith('.') or f.name.startswith('._'):
            continue
        if '__pycache__' in f.parts or f.suffix == '.pyc':
            continue
        if f.name in ('.gitkeep', '.DS_Store'):
            continue
        if f.suffix in CONTENT_EXTS or 'code' in f.parts:
            count += 1
    return count


def scan_topic(topic_dir: Path) -> dict:
    """扫描单个 Topic 的各环节产出文件数"""
    stage_counts = OrderedDict()
    for dir_name, stage_name in STAGES.items():
        stage_counts[stage_name] = count_content_files(topic_dir / dir_name)
    return {'stages': stage_counts,
            'has_output': any(c > 0 for c in stage_counts.values())}


def scan_all() -> dict:
    """扫描所有 Phase 和 Topic，返回产出文件数报告（只读）"""
    results = OrderedDict()

    phase_dirs = sorted(
        [d for d in PROJECT_ROOT.iterdir()
         if d.is_dir() and re.match(r'\d\d-Phase', d.name)],
        key=lambda d: d.name
    )

    for phase_dir in phase_dirs:
        phase_match = re.search(r'Phase\s*(\d+)', phase_dir.name)
        if not phase_match:
            continue
        phase_key = f'Phase {phase_match.group(1)}'

        topic_dirs = sorted(
            [d for d in phase_dir.iterdir()
             if d.is_dir() and d.name.startswith('Topic-')],
            key=lambda d: d.name
        )

        topics = OrderedDict()
        for topic_dir in topic_dirs:
            topic_name = re.sub(r'^Topic-\d\d-', '', topic_dir.name)
            topics[topic_name] = scan_topic(topic_dir)

        results[phase_key] = {'dir_name': phase_dir.name, 'topics': topics}

    return results


def print_report(results: dict):
    """打印只读扫描报告"""
    print('📊 学习产出扫描报告（只读，不修改看板）')
    print('   数字 = 该环节目录下的产出文件数，不代表环节完成')
    print()

    for phase_key, phase_data in results.items():
        topics = phase_data['topics']
        if not topics:
            print(f'  {phase_key}（{phase_data["dir_name"]}）: 无 Topic 目录（规划中）')
            continue
        print(f'  {phase_key}:')
        for topic_name, topic_data in topics.items():
            stages = topic_data['stages']
            stage_str = ' '.join(f'{name}:{count}' for name, count in stages.items())
            flag = '🔥' if topic_data['has_output'] else '  '
            print(f'    {flag} {topic_name}  [{stage_str}]')
        print()

    print('💡 进度状态请以 NEXT.md 为准；PROGRESS-DASHBOARD.md 由导师手动维护。')


def main():
    parser = argparse.ArgumentParser(description='只读扫描学习产出（不修改看板）')
    parser.add_argument('--summary', action='store_true', help='输出报告（默认行为，兼容旧调用）')
    parser.add_argument('--json', action='store_true', help='以 JSON 格式输出')
    args = parser.parse_args()

    results = scan_all()

    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        print_report(results)


if __name__ == '__main__':
    main()