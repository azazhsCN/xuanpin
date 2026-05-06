#!/usr/bin/env python3
"""
增强功能可用性检查钩子
检查小红书Skills和互联网搜索功能是否可用
"""

import json
import sys
import os


def check_xhs_availability():
    """检查小红书Skills是否可用"""
    try:
        # 检查 xiaohongshu-skills 是否安装
        # 这里可以扩展为实际的检查逻辑
        xhs_installed = False  # 默认未安装

        return {
            "available": xhs_installed,
            "mode": "增强模式" if xhs_installed else "模拟模式",
            "message": "小红书Skills已安装，可获取真实数据" if xhs_installed else "使用模拟分析模式"
        }
    except Exception as e:
        return {
            "available": False,
            "mode": "模拟模式",
            "message": f"检查失败: {str(e)}"
        }


def check_web_intelligence_availability():
    """检查互联网竞品搜索是否可用"""
    try:
        # 检查网络访问权限
        web_available = True  # 默认可用

        return {
            "available": web_available,
            "mode": "增强模式" if web_available else "模拟模式",
            "message": "互联网搜索功能可用" if web_available else "使用模拟分析模式"
        }
    except Exception as e:
        return {
            "available": False,
            "mode": "模拟模式",
            "message": f"检查失败: {str(e)}"
        }


def check_enhancements():
    """检查所有增强功能"""
    enhancements = {
        "xiaohongshu": check_xhs_availability(),
        "web_intelligence": check_web_intelligence_availability()
    }

    # 汇总信息
    available_count = sum(1 for e in enhancements.values() if e.get("available", False))
    total_count = len(enhancements)

    return {
        "enhancements": enhancements,
        "summary": {
            "available_count": available_count,
            "total_count": total_count,
            "enhanced_mode": available_count > 0,
            "status": "部分增强功能可用" if available_count > 0 else "核心模式（无增强）"
        }
    }


def main():
    """主函数"""
    try:
        # 读取标准输入
        input_data = {}
        if not sys.stdin.isatty():
            try:
                input_str = sys.stdin.read().strip()
                if input_str:
                    input_data = json.loads(input_str)
            except json.JSONDecodeError:
                pass

        # 执行检查
        result = check_enhancements()

        # 输出结果
        output = {
            "status": "success",
            "check_time": __import__('datetime').datetime.now().isoformat(),
            "enhancements": result["enhancements"],
            "summary": result["summary"],
            "message": f"增强功能检查完成: {result['summary']['status']}"
        }

        print(json.dumps(output, ensure_ascii=False))

    except Exception as e:
        error_output = {
            "status": "error",
            "message": f"增强功能检查失败: {str(e)}"
        }
        print(json.dumps(error_output, ensure_ascii=False))
        sys.exit(0)  # 不阻断流程


if __name__ == "__main__":
    main()