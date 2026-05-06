#!/usr/bin/env python3
"""
产品数据验证钩子
验证产品数据格式和完整性
"""

import json
import sys
import os
import re
from datetime import datetime


def validate_product_data(file_path: str, content: str) -> list:
    """验证产品数据"""
    issues = []

    # JSON 文件验证
    if file_path.endswith('.json'):
        try:
            data = json.loads(content)

            # 检查产品数据必需字段
            if isinstance(data, dict):
                required_fields = ['product_name', 'price']
                for field in required_fields:
                    if field not in data:
                        issues.append(f"缺少必需字段: {field}")

                # 价格验证
                if 'price' in data:
                    try:
                        price = float(data['price'])
                        if price <= 0:
                            issues.append("价格必须大于0")
                    except (ValueError, TypeError):
                        issues.append("价格格式无效")

            # 列表数据验证
            elif isinstance(data, list):
                if len(data) == 0:
                    issues.append("产品数据列表为空")

        except json.JSONDecodeError as e:
            issues.append(f"JSON 格式错误: {e}")

    # Python 文件安全检查
    elif file_path.endswith('.py'):
        dangerous_patterns = [
            r'os\.system\(',
            r'eval\(',
            r'exec\(',
            r'subprocess\.call\(',
            r'__import__\(',
        ]
        for pattern in dangerous_patterns:
            if re.search(pattern, content):
                issues.append(f"检测到潜在危险代码: {pattern}")

    return issues


def main():
    """钩子主函数"""
    try:
        input_data = json.load(sys.stdin)

        tool_name = input_data.get("tool_name", "")
        tool_input = input_data.get("tool_input", {})

        if tool_name not in ["Write", "Edit"]:
            sys.exit(0)

        file_path = tool_input.get("file_path", "")
        content = tool_input.get("content", "")

        # 跳过非数据文件
        skip_extensions = ['.md', '.txt', '.log', '.bat', '.sh']
        if any(file_path.endswith(ext) for ext in skip_extensions):
            sys.exit(0)

        issues = validate_product_data(file_path, content)

        if issues:
            log_entry = {
                "timestamp": datetime.now().isoformat(),
                "file_path": file_path,
                "issues": issues,
                "tool_name": tool_name
            }

            log_file = os.path.join(os.path.dirname(__file__), '..', 'validation_log.json')
            try:
                with open(log_file, 'a', encoding='utf-8') as f:
                    f.write(json.dumps(log_entry, ensure_ascii=False) + '\n')
            except IOError as e:
                print(f"无法写入日志文件: {e}", file=sys.stderr)

            for issue in issues:
                print(f"⚠️ 数据验证警告: {issue}", file=sys.stderr)

        sys.exit(0)

    except Exception as e:
        print(f"验证钩子错误: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()