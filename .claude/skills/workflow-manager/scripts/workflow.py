"""
工作流管理器
自动发现输入目录中的产品数据，执行分析，输出报告到输出目录
"""
import json
import os
import glob
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple


class WorkflowManager:
    """
    工作流管理器
    管理输入输出目录，自动发现和处理产品数据
    """

    # 支持的输入格式
    SUPPORTED_DATA_FORMATS = ['.json', '.csv']
    SUPPORTED_IMAGE_FORMATS = ['.jpg', '.jpeg', '.png', '.webp', '.gif']
    SUPPORTED_DOC_FORMATS = ['.pdf', '.docx', '.doc', '.txt']

    def __init__(self, base_path: str = None):
        """
        初始化工作流管理器

        :param base_path: 项目根目录
        """
        if base_path is None:
            # 自动检测项目根目录
            base_path = self._detect_project_root()

        self.base_path = Path(base_path)
        self.input_path = self.base_path / "input"
        self.output_path = self.base_path / "output"

        # 子目录
        self.products_path = self.input_path / "products"
        self.images_path = self.input_path / "images"
        self.documents_path = self.input_path / "documents"

        self.reports_path = self.output_path / "reports"
        self.data_path = self.output_path / "data"
        self.logs_path = self.output_path / "logs"

        # 确保目录存在
        self._ensure_directories()

    def _detect_project_root(self) -> str:
        """检测项目根目录"""
        current = Path.cwd()

        # 向上查找包含 .claude 目录的路径
        for parent in [current] + list(current.parents):
            if (parent / ".claude").exists():
                return str(parent)

        return str(current)

    def _ensure_directories(self):
        """确保所有目录存在"""
        for path in [
            self.products_path, self.images_path, self.documents_path,
            self.reports_path, self.data_path, self.logs_path
        ]:
            path.mkdir(parents=True, exist_ok=True)

    def discover_inputs(self) -> Dict[str, List[Dict]]:
        """
        发现输入目录中的所有数据

        :return: 分类后的输入文件列表
        """
        discovered = {
            "products": [],
            "images": [],
            "documents": [],
            "summary": {
                "total_files": 0,
                "by_type": {}
            }
        }

        # 发现产品数据文件
        for fmt in self.SUPPORTED_DATA_FORMATS:
            pattern = str(self.products_path / f"*{fmt}")
            files = glob.glob(pattern)
            for f in files:
                discovered["products"].append({
                    "path": f,
                    "name": os.path.basename(f),
                    "type": fmt[1:],  # 去掉点
                    "size": os.path.getsize(f)
                })

        # 发现图片文件
        for fmt in self.SUPPORTED_IMAGE_FORMATS:
            pattern = str(self.images_path / f"*{fmt}")
            files = glob.glob(pattern)
            for f in files:
                discovered["images"].append({
                    "path": f,
                    "name": os.path.basename(f),
                    "type": fmt[1:],
                    "size": os.path.getsize(f)
                })

        # 发现文档文件
        for fmt in self.SUPPORTED_DOC_FORMATS:
            pattern = str(self.documents_path / f"*{fmt}")
            files = glob.glob(pattern)
            for f in files:
                discovered["documents"].append({
                    "path": f,
                    "name": os.path.basename(f),
                    "type": fmt[1:],
                    "size": os.path.getsize(f)
                })

        # 统计摘要
        discovered["summary"]["total_files"] = (
            len(discovered["products"]) +
            len(discovered["images"]) +
            len(discovered["documents"])
        )
        discovered["summary"]["by_type"] = {
            "products": len(discovered["products"]),
            "images": len(discovered["images"]),
            "documents": len(discovered["documents"])
        }

        return discovered

    def load_product_data(self, file_path: str) -> Tuple[Dict, List[Dict]]:
        """
        加载产品数据文件

        :param file_path: 文件路径
        :return: (单个产品数据 或 None, 产品列表)
        """
        path = Path(file_path)

        if path.suffix.lower() == '.json':
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)

            # 判断是单个产品还是产品列表
            if isinstance(data, list):
                return None, data
            else:
                return data, [data]

        elif path.suffix.lower() == '.csv':
            # CSV处理
            import csv
            products = []
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        products.append(row)
            except UnicodeDecodeError:
                with open(path, 'r', encoding='gbk') as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        products.append(row)

            return None, products

        return None, []

    def generate_output_path(self, product_name: str, suffix: str, prefix: str = "report") -> str:
        """
        生成输出文件路径

        :param product_name: 产品名称
        :param suffix: 文件后缀 (如 .md, .html, .json)
        :param prefix: 文件前缀
        :return: 输出文件路径
        """
        date_str = datetime.now().strftime("%Y-%m-%d")
        # 清理产品名称中的特殊字符
        safe_name = "".join(c for c in product_name if c.isalnum() or c in '-_')

        filename = f"{date_str}_{safe_name}_{prefix}{suffix}"
        return str(self.reports_path / filename)

    def save_report(self, content: str, product_name: str, format: str = "md") -> str:
        """
        保存分析报告

        :param content: 报告内容
        :param product_name: 产品名称
        :param format: 报告格式 (md, html, json)
        :return: 保存的文件路径
        """
        suffix = f".{format}"
        output_path = self.generate_output_path(product_name, suffix, "report")

        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(content)

        return output_path

    def save_data(self, data: Dict, filename: str) -> str:
        """
        保存处理后的数据

        :param data: 数据内容
        :param filename: 文件名
        :return: 保存的文件路径
        """
        output_path = self.data_path / filename

        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        return str(output_path)

    def write_log(self, message: str, level: str = "INFO"):
        """
        写入日志

        :param message: 日志消息
        :param level: 日志级别
        """
        log_file = self.logs_path / "analysis.log"
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(f"[{timestamp}] [{level}] {message}\n")

    def get_status(self) -> Dict[str, Any]:
        """
        获取工作流状态

        :return: 状态信息
        """
        inputs = self.discover_inputs()

        return {
            "input_directory": str(self.input_path),
            "output_directory": str(self.output_path),
            "discovered_files": inputs["summary"],
            "ready_for_analysis": inputs["summary"]["total_files"] > 0,
            "last_check": datetime.now().isoformat()
        }

    def generate_status_report(self) -> str:
        """
        生成状态报告

        :return: Markdown格式的状态报告
        """
        inputs = self.discover_inputs()

        report = []
        report.append("# 输入目录状态报告\n")
        report.append(f"**检查时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

        report.append("## 发现的文件\n")
        report.append(f"| 类型 | 数量 |")
        report.append(f"|------|------|")
        report.append(f"| 产品数据 | {inputs['summary']['by_type']['products']} |")
        report.append(f"| 产品图片 | {inputs['summary']['by_type']['images']} |")
        report.append(f"| 文档文件 | {inputs['summary']['by_type']['documents']} |")
        report.append(f"| **总计** | **{inputs['summary']['total_files']}** |")

        # 产品文件详情
        if inputs["products"]:
            report.append("\n## 产品数据文件\n")
            for p in inputs["products"]:
                report.append(f"- `{p['name']}` ({p['type'].upper()}, {p['size']} bytes)")

        # 图片文件详情
        if inputs["images"]:
            report.append("\n## 图片文件\n")
            for img in inputs["images"]:
                report.append(f"- `{img['name']}` ({img['type'].upper()})")

        # 文档文件详情
        if inputs["documents"]:
            report.append("\n## 文档文件\n")
            for doc in inputs["documents"]:
                report.append(f"- `{doc['name']}` ({doc['type'].upper()})")

        # 操作建议
        report.append("\n## 操作建议\n")
        if inputs["summary"]["total_files"] == 0:
            report.append("⚠️ 输入目录为空，请将产品数据放入 `input/products/` 目录")
        elif inputs["summary"]["by_type"]["products"] > 0:
            report.append("✅ 发现产品数据，可以运行 `/start` 开始分析")
        elif inputs["summary"]["by_type"]["images"] > 0:
            report.append("✅ 发现图片，可以使用 `/smart-extract` 提取信息")
        else:
            report.append("💡 建议将产品数据放入 `input/products/` 目录")

        return "\n".join(report)


# 命令行接口
if __name__ == "__main__":
    import argparse
    import sys
    import io

    if sys.platform == 'win32':
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

    parser = argparse.ArgumentParser(description="工作流管理器")
    parser.add_argument("--status", "-s", action="store_true", help="显示输入目录状态")
    parser.add_argument("--discover", "-d", action="store_true", help="发现输入文件")

    args = parser.parse_args()

    manager = WorkflowManager()

    if args.status or args.discover:
        print(manager.generate_status_report())
    else:
        # 默认显示状态
        print(manager.generate_status_report())