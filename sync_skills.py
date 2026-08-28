#!/usr/bin/env python3
"""
跨框架技能同步脚本
====================
把 ``.claude/skills`` 下的技能同步到其他宿主工具的技能目录，
使同一套 ``SKILL.md`` + 脚本可被多宿主加载，无需复制维护多份源码。

默认目标：
- Codex CLI : ``.agents/skills``
- WorkBuddy : ``.workbuddy/skills``

同步规则：
- 复制每个技能目录（``SKILL.md``、``README.md``、``scripts/*.py``、``examples/**``）
- 一并复制共享库 ``_shared/``（DeepSeek Vision 分析引擎等）
- 排除 ``__pycache__``、``*.pyc``、``*.pyo``、``.git``，保证干净
- 默认幂等（仅覆盖/补充）；``--clean`` 才会删除目标中的多余文件

用法::

    python sync_skills.py                  # 同步到全部目标
    python sync_skills.py --dry-run        # 只列出将要复制/删除的文件
    python sync_skills.py --clean          # 先清空目标再复制（删除多余文件）
    python sync_skills.py --targets .agents skills .workbuddy skills
"""

from __future__ import annotations

import os
import sys
import io
import shutil
import argparse
from pathlib import Path
from typing import List, Tuple

# 需要排除的目录/文件
EXCLUDE_DIRS = {"__pycache__", ".git", ".svn", ".hg", ".idea", ".vscode", "node_modules"}
EXCLUDE_SUFFIXES = {".pyc", ".pyo", ".pyo", ".pyc"}
EXCLUDE_NAMES = {".DS_Store", "Thumbs.db"}

DEFAULT_TARGETS = [".agents/skills", ".workbuddy/skills"]


def detect_project_root() -> Path:
    """向上查找包含 .claude 的目录作为项目根。"""
    current = Path(__file__).resolve().parent
    for parent in [current] + list(current.parents):
        if (parent / ".claude").exists():
            return parent
    return current  # 找不到则退回当前目录


def should_ignore(rel: Path) -> bool:
    """判断相对路径是否应被排除。"""
    if any(part in EXCLUDE_DIRS for part in rel.parts):
        return True
    if rel.suffix.lower() in EXCLUDE_SUFFIXES:
        return True
    if rel.name in EXCLUDE_NAMES:
        return True
    return False


def list_source_files(source: Path) -> List[Path]:
    """递归列出源目录下应同步的文件（相对路径）。"""
    files: List[Path] = []
    for root, dirs, names in os.walk(source):
        # 就地过滤，避免进入排除目录
        dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]
        for name in names:
            p = Path(root) / name
            rel = p.relative_to(source)
            if not should_ignore(rel):
                files.append(rel)
    return sorted(files, key=lambda p: str(p))


def _clean_target(target: Path, source_files: List[Path]) -> List[Path]:
    """删除目标中多余的文件（相对路径）。返回被删除的清单。"""
    removed: List[Path] = []
    if not target.exists():
        return removed
    for existing in target.rglob("*"):
        if existing.is_dir():
            continue
        rel = existing.relative_to(target)
        if rel in source_files:
            continue
        existing.unlink()
        removed.append(rel)
    # 清理空的目录
    for existing in sorted(target.rglob("*"), reverse=True):
        if existing.is_dir():
            try:
                existing.rmdir()
            except OSError:
                pass
    return removed


def sync(source: Path, target: Path, dry_run: bool = False, clean: bool = False) -> Tuple[int, int, List[Path]]:
    """同步单个目标目录。返回 (复制数, 跳过数, 删除清单)。"""
    source_files = list_source_files(source)
    copied, skipped = 0, 0
    removed: List[Path] = []

    if clean:
        removed = _clean_target(target, source_files)

    if dry_run:
        print(f"  [dry-run] 目标: {target}")
        print(f"        将复制 {len(source_files)} 个文件")
        for rel in source_files:
            print(f"        + {rel}")
        for rel in removed:
            print(f"        - {rel}")
        return len(source_files), 0, removed

    for rel in source_files:
        src = source / rel
        dst = target / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        if dst.exists() and dst.stat().st_mtime >= src.stat().st_mtime and dst.stat().st_size == src.stat().st_size:
            skipped += 1
            continue
        shutil.copy2(src, dst)
        copied += 1

    return copied, skipped, removed


def main() -> int:
    if sys.platform == "win32":
        try:
            sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
        except Exception:
            pass

    parser = argparse.ArgumentParser(description="跨框架技能同步脚本")
    parser.add_argument("--dry-run", "-n", action="store_true", help="只预览，不实际写入")
    parser.add_argument("--clean", "-c", action="store_true", help="先清空目标中的多余文件再复制")
    parser.add_argument("--targets", nargs="+", help="目标目录（相对项目根），支持 --targets .agents skills .workbuddy skills")
    args = parser.parse_args()

    root = detect_project_root()
    source = root / ".claude" / "skills"
    if not source.exists():
        print(f"源技能目录不存在: {source}", file=sys.stderr)
        return 1

    # 解析目标（--targets 成对提供 目录前缀/子路径，默认使用 DEFAULT_TARGETS）
    targets: List[Path] = []
    if args.targets:
        it = iter(args.targets)
        prefix, sub = next(it, ""), next(it, "")
        targets.append(root / prefix / sub)
    else:
        for t in DEFAULT_TARGETS:
            targets.append(root / t)

    print(f"项目根: {root}")
    print(f"源目录: {source}")
    print(f"模式  : {'dry-run' if args.dry_run else 'sync'}{' + clean' if args.clean else ''}")
    print("-" * 60)

    total_copied, total_removed = 0, 0
    for target in targets:
        rel_target = target.relative_to(root) if target.is_relative_to(root) else target
        copied, skipped, removed = sync(source, target, dry_run=args.dry_run, clean=args.clean)
        total_copied += copied
        total_removed += len(removed)
        state = "预览" if args.dry_run else "完成"
        print(f"\n[{state}] {rel_target}  → 复制 {copied} 个, 跳过 {skipped} 个, 删除 {len(removed)} 个")

    print("-" * 60)
    print(f"总计: 复制 {total_copied} 个, 删除 {total_removed} 个")
    return 0


if __name__ == "__main__":
    sys.exit(main())
