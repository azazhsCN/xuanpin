#!/usr/bin/env python3
"""
项目上下文加载钩子
加载电商选品项目的上下文信息
"""

import json
import sys
import os
import glob
from datetime import datetime


def get_project_context():
    """获取项目上下文"""
    context = []
    cwd = os.getcwd()

    # 检查产品数据目录
    data_dir = os.path.join(cwd, 'data')
    if os.path.exists(data_dir):
        files = glob.glob(os.path.join(data_dir, '**', '*.json'), recursive=True)
        if files:
            context.append(f"📦 产品数据: 发现 {len(files)} 个数据文件")
            for f in files[:3]:
                try:
                    file_size = os.path.getsize(f) / 1024
                    context.append(f"   - {os.path.basename(f)} ({file_size:.1f} KB)")
                except OSError:
                    context.append(f"   - {os.path.basename(f)}")

    # 检查输出目录
    output_dir = os.path.join(cwd, 'output')
    if os.path.exists(output_dir):
        reports = glob.glob(os.path.join(output_dir, '**', '*.md'), recursive=True)
        if reports:
            context.append(f"📊 分析报告: {len(reports)} 份报告已生成")

    # 检查原始数据
    src_dir = os.path.join(cwd, 'src')
    if os.path.exists(src_dir):
        context.append("🔧 开发模式: 检测到 src/ 源代码目录")

    # 检查示例数据
    examples_dir = os.path.join(cwd, '.claude', 'skills', '*', 'examples')
    example_files = glob.glob(examples_dir, recursive=True)
    if example_files:
        context.append("📚 示例数据: 技能模块包含示例数据")

    return context


def main():
    """钩子主函数"""
    try:
        input_data = json.load(sys.stdin)
        prompt = input_data.get("prompt", "")

        context = get_project_context()

        if context:
            context_text = "\n".join(context)
            additional_context = f"\n\n📋 电商选品项目上下文:\n{context_text}"

            output = {
                "hookSpecificOutput": {
                    "hookEventName": "UserPromptSubmit",
                    "additionalContext": additional_context
                }
            }
            print(json.dumps(output, ensure_ascii=False))

        sys.exit(0)

    except Exception as e:
        print(f"上下文加载钩子错误: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()