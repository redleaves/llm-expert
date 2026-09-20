#!/usr/bin/env python3
"""
进度同步脚本 -- 扫描所有学习目录，自动更新 PROGRESS-DASHBOARD.md。

用法:
    python3 scripts/sync-progress.py          # 扫描并更新 dashboard
    python3 scripts/sync-progress.py --summary # 仅输出摘要（供 hook 使用）
    python3 scripts/sync-progress.py --check   # 检查哪些目录有内容变化

由 Claude Code hooks 自动调用，也可手动运行。
"""
import os
import re
import sys
import json
from datetime import datetime
from pathlib import Path
from collections import OrderedDict

# --- 配置 ---
PROJECT_ROOT = Path(os.environ.get('CLAUDE_PROJECT_DIR',
                    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
DASHBOARD_FILE = PROJECT_ROOT / 'PROGRESS-DASHBOARD.md'

# 五个学习阶段：目录名 → 显示名
STAGES = OrderedDict([
    ('01-认识', '认识'),
    ('02-理解', '理解'),
    ('03-实践', '实践'),
    ('04-验证', '验证'),
    ('05-总结', '总结'),
])

# Phase 映射: Phase序号 → 在 dashboard 中的标题关键词
PHASE_MAP = OrderedDict([
    ('Phase 0', 'Phase 0'),
    ('Phase 1', 'Phase 1'),
    ('Phase 2', 'Phase 2'),
    ('Phase 3', 'Phase 3'),
    ('Phase 4', 'Phase 4'),
    ('Phase 5', 'Phase 5'),
    ('Phase 6', 'Phase 6'),
])


def has_content(directory: Path) -> bool:
    """检查目录中是否有实质内容（不是空壳）"""
    if not directory.exists():
        return False

    # 收集所有非隐藏文件
    all_files = []
    for f in directory.rglob('*'):
        if f.is_file() and not f.name.startswith('.') and not f.name.startswith('._'):
            # 跳过常见的空占位文件
            if f.name in ('.gitkeep', '.DS_Store'):
                continue
            all_files.append(f)

    # 检查是否有 .md, .py, .ipynb, .js, .ts 等代码/文档文件
    content_exts = {'.md', '.py', '.ipynb', '.js', '.ts', '.go', '.rs',
                    '.cpp', '.c', '.java', '.yaml', '.yml', '.json', '.txt'}
    for f in all_files:
        if f.suffix in content_exts:
            return True
        # 也接受 code/ 下的任何文件
        if 'code' in f.parent.name or 'code' in str(f.relative_to(directory)):
            return True

    return False


def scan_topic(topic_dir: Path) -> dict:
    """扫描单个 Topic 的所有阶段状态"""
    stage_status = {}
    for dir_pattern, stage_name in STAGES.items():
        # 精确匹配
        stage_dir = topic_dir / dir_pattern
        if not stage_dir.exists():
            # 尝试模糊匹配（目录名可能包含其他字符）
            matches = list(topic_dir.glob(f'*{dir_pattern.split("-")[1]}*'))
            stage_dir = matches[0] if matches else topic_dir / dir_pattern

        stage_status[stage_name] = '✅' if has_content(stage_dir) else '⬜'

    # 判断整体状态
    completed = sum(1 for s in stage_status.values() if s == '✅')
    if completed == 5:
        overall = '✅ 已完成'
    elif completed > 0:
        overall = '🔄 进行中'
    else:
        overall = '⏳ 待开始'

    return {'stages': stage_status, 'overall': overall, 'completed': completed}


def scan_all() -> dict:
    """扫描所有 Phase 和 Topic，返回完整状态树"""
    results = OrderedDict()
    total_completed_topics = 0
    total_in_progress_topics = 0
    total_pending_topics = 0

    # 匹配 Phase 目录（如 01-Phase0-基础准备）
    phase_dirs = sorted(
        [d for d in PROJECT_ROOT.iterdir()
         if d.is_dir() and re.match(r'\d\d-Phase', d.name)],
        key=lambda d: d.name
    )

    for phase_dir in phase_dirs:
        # 从目录名提取 Phase 标识（如 "Phase 0"）
        phase_match = re.search(r'Phase\s*(\d+)', phase_dir.name)
        if not phase_match:
            continue
        phase_key = f'Phase {phase_match.group(1)}'

        # 扫描该 Phase 下的所有 Topic
        topic_dirs = sorted(
            [d for d in phase_dir.iterdir()
             if d.is_dir() and d.name.startswith('Topic-')],
            key=lambda d: d.name
        )

        topics = OrderedDict()
        for topic_dir in topic_dirs:
            # 从目录名提取 Topic 名称（去掉 Topic-XX- 前缀）
            topic_name = re.sub(r'^Topic-\d\d-', '', topic_dir.name)
            topic_data = scan_topic(topic_dir)
            topics[topic_name] = topic_data

            if topic_data['completed'] == 5:
                total_completed_topics += 1
            elif topic_data['completed'] > 0:
                total_in_progress_topics += 1
            else:
                total_pending_topics += 1

        results[phase_key] = {'dir_name': phase_dir.name, 'topics': topics}

    total = total_completed_topics + total_in_progress_topics + total_pending_topics
    results['_stats'] = {
        'total': total,
        'completed': total_completed_topics,
        'in_progress': total_in_progress_topics,
        'pending': total_pending_topics,
        'rate': f'{total_completed_topics / total * 100:.0f}%' if total > 0 else '0%'
    }

    return results


def update_dashboard(results: dict) -> bool:
    """更新 PROGRESS-DASHBOARD.md 中的状态表"""
    if not DASHBOARD_FILE.exists():
        print(f"ERROR: {DASHBOARD_FILE} not found", file=sys.stderr)
        return False

    with open(DASHBOARD_FILE, 'r', encoding='utf-8') as f:
        content = f.read()
    original = content

    # --- 更新每个 Phase 的专题状态表 ---
    for phase_key, phase_data in results.items():
        if phase_key == '_stats':
            continue

        for topic_name, topic_data in phase_data['topics'].items():
            stages = topic_data['stages']
            # 匹配 dashboard 表格行: | Topic名称 | 认识 | 理解 | 实践 | 验证 | 总结 | 状态 |
            # 注意 Topic 名称在 dashboard 中可能是简短形式
            # 构建正则匹配整行
            pattern = re.compile(
                r'(\|\s*' + re.escape(topic_name) + r'\s*)'
                r'(\|[^|]*)'  # 认识
                r'(\|[^|]*)'  # 理解
                r'(\|[^|]*)'  # 实践
                r'(\|[^|]*)'  # 验证
                r'(\|[^|]*)'   # 总结
                r'(\|[^|]*\|)'  # 状态
            )

            def replace_row(m):
                return (m.group(1) +
                        f'| {stages.get("认识", "⬜")} ' +
                        f'| {stages.get("理解", "⬜")} ' +
                        f'| {stages.get("实践", "⬜")} ' +
                        f'| {stages.get("验证", "⬜")} ' +
                        f'| {stages.get("总结", "⬜")} ' +
                        f'| {topic_data["overall"]} |')

            content = pattern.sub(replace_row, content)

    # --- 更新 Phase 整体状态行 ---
    for phase_key, phase_data in results.items():
        if phase_key == '_stats':
            continue
        # 计算该 Phase 的整体状态
        topics = phase_data['topics']
        all_done = all(t['completed'] == 5 for t in topics.values())
        any_started = any(t['completed'] > 0 for t in topics.values())
        if all_done:
            phase_status = '✅ 已完成'
        elif any_started:
            phase_status = '🔄 进行中'
        else:
            phase_status = '⏳ 待开始'

        phase_dir_name = phase_data['dir_name']
        # 更新 Phase 总表行（第一个表格）
        phase_row_pattern = re.compile(
            r'(\|\s*' + re.escape(phase_dir_name) + r'\s*\|[^|]*\|[^|]*\|[^|]*\|)'
        )

        def replace_phase_status(m):
            # 替换该行的状态列（第3列）
            parts = m.group(0).split('|')
            if len(parts) >= 4:
                parts[3] = f' {phase_status} '
            return '|'.join(parts)

        content = phase_row_pattern.sub(replace_phase_status, content)

    # --- 更新统计部分 ---
    stats = results['_stats']
    # 总专题数
    content = re.sub(
        r'(-\s*\*\*总专题数\*\*：)\d+',
        rf'\g<1>{stats["total"]}',
        content
    )
    # 已完成
    content = re.sub(
        r'(-\s*\*\*已完成\*\*：)\d+',
        rf'\g<1>{stats["completed"]}',
        content
    )
    # 进行中
    in_progress_names = []
    for phase_key, phase_data in results.items():
        if phase_key == '_stats':
            continue
        for topic_name, topic_data in phase_data['topics'].items():
            if 0 < topic_data['completed'] < 5:
                in_progress_names.append(topic_name)

    in_progress_str = f'{stats["in_progress"]}'
    if in_progress_names:
        in_progress_str += f'（{"、".join(in_progress_names)}）'
    content = re.sub(
        r'(-\s*\*\*进行中\*\*：)\d+.*',
        rf'\g<1>{in_progress_str}',
        content
    )
    # 待开始
    content = re.sub(
        r'(-\s*\*\*待开始\*\*：)\d+',
        rf'\g<1>{stats["pending"]}',
        content
    )
    # 完成率
    content = re.sub(
        r'(-\s*\*\*完成率\*\*：)[\d.]+%',
        rf'\g<1>{stats["rate"]}',
        content
    )

    # --- 更新"当前进度"部分 ---
    # 当前阶段
    current_phase = 'Phase 0 - 基础准备'
    current_topic = '待开始'
    for phase_key, phase_data in results.items():
        if phase_key == '_stats':
            continue
        for topic_name, topic_data in phase_data['topics'].items():
            if topic_data['overall'] == '🔄 进行中':
                current_phase = f'{phase_key} - {phase_data["dir_name"].split("-", 2)[-1] if len(phase_data["dir_name"].split("-", 2)) > 2 else phase_key}'
                current_topic = topic_name
                break

    content = re.sub(
        r'(\|\s*\*\*当前阶段\*\*\s*\|).*(\|)',
        rf'\1 {current_phase} \2',
        content
    )
    content = re.sub(
        r'(\|\s*\*\*当前专题\*\*\s*\|).*(\|)',
        rf'\1 {current_topic} \2',
        content
    )
    content = re.sub(
        r'(\|\s*\*\*整体进度\*\*\s*\|).*(\|)',
        rf'\1 {stats["completed"]}/{stats["total"]} 专题完成 \2',
        content
    )

    # --- 追加自动同步时间戳 ---
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M')
    # 移除旧的时间戳行
    content = re.sub(r'\n> 最后自动同步：.*\n', '\n', content)
    # 在更新日志前插入
    if '## 📝 更新日志' in content:
        content = content.replace(
            '## 📝 更新日志',
            f'> 最后自动同步：{timestamp}\n\n---\n\n## 📝 更新日志'
        )

    # --- 写入 ---
    if content != original:
        with open(DASHBOARD_FILE, 'w', encoding='utf-8') as f:
            f.write(content)
        return True
    return False


def print_summary(results: dict):
    """以简洁格式打印进度摘要"""
    stats = results['_stats']
    print(f"📊 整体进度：{stats['completed']}/{stats['total']} 专题完成 ({stats['rate']})")
    print()

    for phase_key, phase_data in results.items():
        if phase_key == '_stats':
            continue

        topics = phase_data['topics']
        phase_done = sum(1 for t in topics.values() if t['completed'] == 5)
        phase_total = len(topics)
        if phase_total == 0:
            continue

        phase_bar = '█' * phase_done + '░' * (phase_total - phase_done)
        print(f"  {phase_key}: [{phase_bar}] {phase_done}/{phase_total}")

        for topic_name, topic_data in topics.items():
            stages = topic_data['stages']
            stage_str = ''.join(stages[s] for s in STAGES.values())
            flag = '🔥' if topic_data['completed'] > 0 else '  '
            if topic_data['completed'] == 5:
                flag = '✅'
            print(f"    {flag} {topic_name}: {stage_str}  [{topic_data['overall']}]")

    print()
    # 提醒
    empty_count = sum(1 for phase_key, phase_data in results.items()
                      if phase_key != '_stats'
                      for topic_data in phase_data['topics'].values()
                      if topic_data['completed'] == 0)
    if empty_count > 0:
        print(f"💡 还有 {empty_count} 个专题尚未开始")


def main():
    import argparse
    parser = argparse.ArgumentParser(description='同步学习进度')
    parser.add_argument('--summary', action='store_true', help='仅输出摘要')
    parser.add_argument('--check', action='store_true', help='检查中有哪些变化')
    parser.add_argument('--json', action='store_true', help='以 JSON 格式输出')
    args = parser.parse_args()

    results = scan_all()

    if args.json:
        # 清理不可序列化的内容
        clean = {}
        for phase_key, phase_data in results.items():
            if phase_key == '_stats':
                clean['_stats'] = phase_data
            else:
                clean[phase_key] = {
                    'dir_name': phase_data['dir_name'],
                    'topics': {k: {'stages': v['stages'], 'overall': v['overall']}
                              for k, v in phase_data['topics'].items()}
                }
        print(json.dumps(clean, ensure_ascii=False, indent=2))
        return

    if args.summary:
        print_summary(results)
        return

    # 默认：更新 dashboard
    changed = update_dashboard(results)
    if changed:
        print("✅ PROGRESS-DASHBOARD.md 已更新")
    else:
        print("ℹ️  PROGRESS-DASHBOARD.md 无变化")
    print_summary(results)


if __name__ == '__main__':
    main()
