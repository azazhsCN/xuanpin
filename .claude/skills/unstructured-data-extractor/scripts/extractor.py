"""
非结构化数据提取模块
从产品图片、海报、文档等非结构化输入中提取产品信息
"""
import json
import os
import re
import sys
import io
from datetime import datetime
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple


# 共享模块目录（skills/_shared）：提供 DeepSeek Vision 分析引擎适配器
_SHARED_DIR = Path(__file__).resolve().parents[2] / "_shared"
if str(_SHARED_DIR) not in sys.path:
    sys.path.insert(0, str(_SHARED_DIR))


def _get_vision_client():
    """获取 DeepSeek Vision 客户端；共享模块缺失时返回 None。"""
    try:
        from model_adapter import DeepSeekVisionClient  # noqa: F401
        return DeepSeekVisionClient()
    except Exception:
        return None


def _coerce_price(value) -> Optional[float]:
    """把模型返回的价格稳健转成 float。"""
    try:
        if value is None or isinstance(value, (int, float)):
            return value if value is not None else None
        return float(str(value).replace("¥", "").replace(",", "").replace("元", "").strip())
    except (ValueError, TypeError):
        return None


@dataclass
class ExtractedField:
    """提取的字段"""
    value: Any
    source: str
    confidence: str  # 高/中/低
    raw_text: str = ""

    def to_dict(self) -> Dict:
        return asdict(self)


@dataclass
class ExtractionResult:
    """提取结果"""
    product_data: Dict[str, Any] = field(default_factory=dict)
    extraction_metadata: Dict[str, Any] = field(default_factory=dict)
    missing_required_fields: List[str] = field(default_factory=list)
    suggested_complements: List[str] = field(default_factory=list)
    extraction_notes: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict:
        return {
            "product_data": self.product_data,
            "extraction_metadata": self.extraction_metadata,
            "missing_required_fields": self.missing_required_fields,
            "suggested_complements": self.suggested_complements,
            "extraction_notes": self.extraction_notes
        }


class UnstructuredDataExtractor:
    """
    非结构化数据提取器
    从图片、文档等非结构化输入中提取产品信息
    """

    # 产品类别关键词映射
    CATEGORY_KEYWORDS = {
        "农产品-深加工": ["莲藕粉", "茶粉", "藕粉", "淀粉", "干货", "特产", "深加工"],
        "农产品-初加工": ["茶叶", "干货", "药材", "初级农产品"],
        "农产品-生鲜": ["新鲜", "生鲜", "水果", "蔬菜"],
        "食品": ["食品", "零食", "糕点", "饮料"],
        "保健品": ["保健", "滋补", "养生", "营养"],
        "工艺品": ["陶", "瓷器", "手工艺品", "民族特色"]
    }

    # 规格单位模式
    SPEC_PATTERNS = {
        "净含量": r"净含量[：:]\s*(\d+(?:\.\d+)?\s*[克kg毫升ml罐袋盒]+)",
        "重量": r"(\d+(?:\.\d+)?\s*[克kg公斤斤])",
        "规格": r"规格[：:]\s*(\S+)",
        "产地": r"产地[：:]\s*(\S+(?:省|市|县|区|镇)?)",
        "配料": r"配料[表]?[：:]\s*(.+?)(?:\n|$)",
        "保质期": r"保质期[：:]\s*(\d+\s*(?:天|个月|年))",
        "生产日期": r"生产日期[：:]\s*(\S+)"
    }

    # 价格模式
    PRICE_PATTERNS = [
        r"[¥￥]\s*(\d+(?:\.\d{1,2})?)",
        r"价格[：:]\s*(\d+(?:\.\d{1,2})?)",
        r"(\d+(?:\.\d{1,2})?)\s*元(?:/|每)",
        r"售价[：:]\s*(\d+(?:\.\d{1,2})?)"
    ]

    # 必填字段
    REQUIRED_FIELDS = ["product_name", "price"]

    # 建议补充字段
    SUGGESTED_FIELDS = {
        "reviews": "用户评论数据（影响情感分析）",
        "competitors": "竞品信息（影响竞争分析）",
        "manufacturer": "生产商信息（影响风险评估）",
        "description": "产品描述（影响卖点提取）",
        "category": "产品类别（影响分析维度）"
    }

    def __init__(self, config: Dict = None):
        self.config = config or {}
        self.extraction_sources = []

    def extract_from_text(self, text: str, source: str = "文本输入") -> ExtractionResult:
        """
        从文本中提取产品信息

        :param text: 输入文本
        :param source: 来源标识
        :return: 提取结果
        """
        self.extraction_sources.append(source)

        result = ExtractionResult()
        product_data = {}
        extraction_metadata = {}
        notes = []

        # 1. 提取产品名称
        product_name = self._extract_product_name(text)
        if product_name:
            product_data["product_name"] = product_name["value"]
            extraction_metadata["product_name"] = product_name
        else:
            result.missing_required_fields.append("product_name")

        # 2. 提取价格
        price = self._extract_price(text)
        if price:
            product_data["price"] = price["value"]
            extraction_metadata["price"] = price
        else:
            result.missing_required_fields.append("price")

        # 3. 提取产品类别
        category = self._infer_category(text, product_data.get("product_name", ""))
        if category:
            product_data["category"] = category["value"]
            extraction_metadata["category"] = category

        # 4. 提取产品描述
        description = self._extract_description(text)
        if description:
            product_data["description"] = description["value"]
            extraction_metadata["description"] = description

        # 5. 提取规格参数
        specifications = self._extract_specifications(text)
        if specifications:
            product_data["specifications"] = {k: v["value"] for k, v in specifications.items()}
            extraction_metadata["specifications"] = specifications

        # 6. 提取卖点
        selling_points = self._extract_selling_points(text)
        if selling_points:
            product_data["selling_points"] = selling_points

        # 7. 提取生产商信息
        manufacturer = self._extract_manufacturer(text)
        if manufacturer:
            product_data["manufacturer"] = manufacturer

        # 8. 生成元数据
        extraction_metadata["extraction_time"] = datetime.now().isoformat()
        extraction_metadata["sources"] = self.extraction_sources

        # 9. 计算整体置信度
        confidence_scores = []
        for field_name, field_data in extraction_metadata.items():
            if isinstance(field_data, dict) and "confidence" in field_data:
                score = {"高": 3, "中": 2, "低": 1}.get(field_data.get("confidence", "低"), 1)
                confidence_scores.append(score)

        if confidence_scores:
            avg_confidence = sum(confidence_scores) / len(confidence_scores)
            extraction_metadata["overall_confidence"] = "高" if avg_confidence >= 2.5 else "中" if avg_confidence >= 1.5 else "低"

        # 10. 生成补充建议
        for field, desc in self.SUGGESTED_FIELDS.items():
            if field not in product_data:
                result.suggested_complements.append(f"{field}: {desc}")

        # 11. 添加提取说明
        notes.append(f"从 {source} 提取了 {len(product_data)} 个字段")
        if result.missing_required_fields:
            notes.append(f"缺少必填字段: {', '.join(result.missing_required_fields)}")

        result.product_data = product_data
        result.extraction_metadata = extraction_metadata
        result.extraction_notes = notes

        return result

    def extract_from_image_description(self, image_description: str, source: str = "图片") -> ExtractionResult:
        """
        从图片描述中提取产品信息
        （当AI分析图片后提供文字描述时使用）

        :param image_description: 图片的文字描述
        :param source: 来源标识
        :return: 提取结果
        """
        return self.extract_from_text(image_description, source)

    def extract_from_image(self, image_path: str, source: str = "图片") -> ExtractionResult:
        """
        从产品图片中直接提取产品信息

        优先调用 DeepSeek Vision 模型（需配置 DEEPSEEK_API_KEY 或 .env），
        无模型 / 请求失败时回退到「缺失必填字段」并给出说明，不中断流程。

        :param image_path: 本地图片路径
        :param source: 来源标识
        :return: 提取结果
        """
        self.extraction_sources.append(source)

        result = ExtractionResult()
        notes = []
        client = _get_vision_client()

        if client is None or not client.is_available():
            result.extraction_metadata["extraction_time"] = datetime.now().isoformat()
            result.extraction_metadata["model_used"] = None
            result.extraction_metadata["sources"] = self.extraction_sources
            result.missing_required_fields = list(self.REQUIRED_FIELDS)
            notes.append(
                "Vision 模型未启用（未配置 DEEPSEEK_API_KEY），无法直接从图片提取信息。"
                "请配置模型后重试，或改用 --text/--file 提供图文描述。"
            )
            result.extraction_notes = notes
            return result

        result.extraction_metadata["model_used"] = client.config.model
        result.extraction_metadata["extraction_time"] = datetime.now().isoformat()
        result.extraction_metadata["sources"] = self.extraction_sources + [f"{source}:{image_path}"]

        try:
            product_data = client.extract_product_from_image(image_path)
        except Exception as e:  # noqa: BLE001
            product_data = None
            notes.append(f"Vision 模型解析异常，已回退: {e}")

        if not product_data:
            notes.append("Vision 模型未返回结构化结果，已回退到规则模式（无提取结果）。")
            result.missing_required_fields = list(self.REQUIRED_FIELDS)
            result.extraction_notes = notes or [
                "Vision 模型未返回结构化结果，请检查图片或模型配置。"
            ]
            return result

        # 填充产品字段
        if isinstance(product_data.get("product_name"), str) and product_data["product_name"].strip():
            result.product_data["product_name"] = product_data["product_name"].strip()
        if _coerce_price(product_data.get("price")) is not None:
            result.product_data["price"] = _coerce_price(product_data["price"])

        for key in ("category", "description", "specifications", "selling_points", "manufacturer"):
            if product_data.get(key):
                result.product_data[key] = product_data[key]

        # 置信度：来自模型，统一标记为高（可信标注来源）
        result.extraction_metadata["overall_confidence"] = "高"
        for key in result.product_data:
            result.extraction_metadata[key] = {
                "source": "Vision",
                "confidence": "高",
                "value": result.product_data[key],
            }

        # 缺失字段与补充建议
        for field_name in self.REQUIRED_FIELDS:
            if field_name not in result.product_data:
                result.missing_required_fields.append(field_name)
        for field_name, desc in self.SUGGESTED_FIELDS.items():
            if field_name not in result.product_data:
                result.suggested_complements.append(f"{field_name}: {desc}")

        notes.append(f"从 {source} 提取了 {len(result.product_data)} 个字段（Vision 模型）")
        result.extraction_notes = notes
        return result

    def merge_extractions(self, extractions: List[ExtractionResult]) -> ExtractionResult:
        """
        合并多次提取结果

        :param extractions: 提取结果列表
        :return: 合并后的结果
        """
        if not extractions:
            return ExtractionResult()

        if len(extractions) == 1:
            return extractions[0]

        merged = ExtractionResult()
        merged_product = {}
        merged_metadata = {}
        all_notes = []
        all_sources = []

        # 字段优先级：高置信度 > 中置信度 > 低置信度
        confidence_order = {"高": 3, "中": 2, "低": 1}

        for extraction in extractions:
            all_sources.extend(extraction.extraction_metadata.get("sources", []))
            all_notes.extend(extraction.extraction_notes)

            for field, value in extraction.product_data.items():
                if field not in merged_product:
                    merged_product[field] = value
                    # 复制元数据
                    if field in extraction.extraction_metadata:
                        merged_metadata[field] = extraction.extraction_metadata[field]
                else:
                    # 比较置信度，保留更高置信度的值
                    old_confidence = merged_metadata.get(field, {}).get("confidence", "低")
                    new_confidence = extraction.extraction_metadata.get(field, {}).get("confidence", "低")

                    if confidence_order.get(new_confidence, 1) > confidence_order.get(old_confidence, 1):
                        merged_product[field] = value
                        merged_metadata[field] = extraction.extraction_metadata[field]

        # 更新合并后的元数据
        merged_metadata["sources"] = list(set(all_sources))
        merged_metadata["extraction_time"] = datetime.now().isoformat()
        merged_metadata["merge_count"] = len(extractions)

        # 检查必填字段
        for field in self.REQUIRED_FIELDS:
            if field not in merged_product:
                merged.missing_required_fields.append(field)

        # 生成补充建议
        for field, desc in self.SUGGESTED_FIELDS.items():
            if field not in merged_product:
                merged.suggested_complements.append(f"{field}: {desc}")

        merged.product_data = merged_product
        merged.extraction_metadata = merged_metadata
        merged.extraction_notes = all_notes + [f"合并了 {len(extractions)} 个数据源"]

        return merged

    def _extract_product_name(self, text: str) -> Optional[Dict]:
        """提取产品名称"""
        # 常见产品名称模式
        patterns = [
            r"产品名称[：:]\s*(.+?)(?:\n|$)",
            r"品名[：:]\s*(.+?)(?:\n|$)",
            r"【(.+?)】",  # 方括号内的名称
            r"『(.+?)』",
            r"(.{2,10}(?:粉|茶|酒|膏|丸|片|胶囊|饮品|食品|特产))"
        ]

        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                name = match.group(1).strip()
                # 清理名称
                name = re.sub(r"[\s\t]+", "", name)
                if len(name) >= 2 and len(name) <= 20:
                    # 判断置信度
                    confidence = "高" if "名称" in pattern or "品名" in pattern else "中"
                    return {
                        "value": name,
                        "source": "文本提取",
                        "confidence": confidence,
                        "raw_text": match.group(0)
                    }

        return None

    def _extract_price(self, text: str) -> Optional[Dict]:
        """提取价格"""
        for pattern in self.PRICE_PATTERNS:
            match = re.search(pattern, text)
            if match:
                try:
                    price = float(match.group(1))
                    if 0 < price < 100000:  # 合理价格范围
                        return {
                            "value": price,
                            "source": "文本提取",
                            "confidence": "中",  # 价格可能过期，需要确认
                            "raw_text": match.group(0)
                        }
                except (ValueError, IndexError):
                    continue

        return None

    def _infer_category(self, text: str, product_name: str = "") -> Optional[Dict]:
        """推断产品类别"""
        search_text = f"{product_name} {text}".lower()

        for category, keywords in self.CATEGORY_KEYWORDS.items():
            for keyword in keywords:
                if keyword.lower() in search_text:
                    return {
                        "value": category,
                        "source": "关键词推断",
                        "confidence": "中",
                        "raw_text": keyword
                    }

        # 默认类别
        if any(kw in search_text for kw in ["食品", "零食", "饮料"]):
            return {
                "value": "食品",
                "source": "关键词推断",
                "confidence": "中",
                "raw_text": "食品"
            }

        return {
            "value": "其他",
            "source": "默认推断",
            "confidence": "低",
            "raw_text": ""
        }

    def _extract_description(self, text: str) -> Optional[Dict]:
        """提取产品描述"""
        # 描述通常在产品名称之后，规格之前
        patterns = [
            r"产品简介[：:]\s*(.+?)(?:\n\s*\n|\n规格|\n配料|\n产地|$)",
            r"产品描述[：:]\s*(.+?)(?:\n\s*\n|\n规格|\n配料|\n产地|$)",
            r"产品特点[：:]\s*(.+?)(?:\n\s*\n|\n规格|\n配料|\n产地|$)"
        ]

        for pattern in patterns:
            match = re.search(pattern, text, re.DOTALL)
            if match:
                desc = match.group(1).strip()
                desc = re.sub(r"\s+", " ", desc)
                if len(desc) >= 10:
                    return {
                        "value": desc[:500],  # 限制长度
                        "source": "文本提取",
                        "confidence": "高",
                        "raw_text": desc[:100] + "..."
                    }

        # 如果没有明确标记，提取长文本段落作为描述
        paragraphs = re.split(r"\n\s*\n", text)
        for para in paragraphs:
            para = para.strip()
            if len(para) >= 50 and len(para) <= 1000:
                # 检查是否像产品描述
                if any(kw in para for kw in ["采用", "精选", "优质", "传统", "工艺", "特色"]):
                    return {
                        "value": para,
                        "source": "文本推断",
                        "confidence": "中",
                        "raw_text": para[:100] + "..."
                    }

        return None

    def _extract_specifications(self, text: str) -> Dict[str, Dict]:
        """提取规格参数"""
        specifications = {}

        for spec_name, pattern in self.SPEC_PATTERNS.items():
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                specifications[spec_name] = {
                    "value": match.group(1).strip(),
                    "source": "文本提取",
                    "confidence": "高",
                    "raw_text": match.group(0)
                }

        return specifications

    def _extract_selling_points(self, text: str) -> List[str]:
        """提取产品卖点"""
        selling_points = []

        # 卖点关键词
        point_patterns = [
            r"产品卖点[：:]\s*(.+?)(?:\n|$)",
            r"产品特点[：:]\s*(.+?)(?:\n|$)",
            r"产品优势[：:]\s*(.+?)(?:\n|$)"
        ]

        for pattern in point_patterns:
            match = re.search(pattern, text)
            if match:
                points_text = match.group(1)
                # 分割多个卖点
                points = re.split(r"[，,；;、]", points_text)
                for point in points:
                    point = point.strip()
                    if point and len(point) >= 2:
                        selling_points.append(point)

        # 从文本中识别常见卖点
        selling_keywords = [
            "正宗", "天然", "有机", "绿色", "无添加", "传统工艺",
            "产地直供", "新鲜", "精选", "优质", "手工", "原生态"
        ]

        for keyword in selling_keywords:
            if keyword in text and keyword not in selling_points:
                selling_points.append(keyword)

        return selling_points[:5]  # 限制数量

    def _extract_manufacturer(self, text: str) -> Optional[Dict]:
        """提取生产商信息"""
        manufacturer = {}

        # 生产商名称
        patterns = [
            r"生产商[：:]\s*(.+?)(?:\n|$)",
            r"生产企业[：:]\s*(.+?)(?:\n|$)",
            r"制造商[：:]\s*(.+?)(?:\n|$)",
            r"生产厂家[：:]\s*(.+?)(?:\n|$)"
        ]

        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                manufacturer["name"] = match.group(1).strip()
                break

        # 生产地址
        addr_patterns = [
            r"生产地址[：:]\s*(.+?)(?:\n|$)",
            r"厂址[：:]\s*(.+?)(?:\n|$)",
            r"地址[：:]\s*(.+?)(?:\n|$)"
        ]

        for pattern in addr_patterns:
            match = re.search(pattern, text)
            if match:
                manufacturer["location"] = match.group(1).strip()
                break

        # 认证信息
        cert_patterns = [
            r"认证[：:]\s*(.+?)(?:\n|$)",
            r"资质[：:]\s*(.+?)(?:\n|$)"
        ]

        for pattern in cert_patterns:
            match = re.search(pattern, text)
            if match:
                certs = match.group(1).strip()
                manufacturer["certifications"] = [c.strip() for c in re.split(r"[，,、]", certs)]

        return manufacturer if manufacturer else None

    def generate_standard_json(self, result: ExtractionResult) -> str:
        """
        生成标准化的产品JSON

        :param result: 提取结果
        :return: JSON字符串
        """
        output = {
            **result.product_data,
            "_metadata": {
                "extraction": result.extraction_metadata,
                "missing_fields": result.missing_required_fields,
                "suggested_complements": result.suggested_complements,
                "notes": result.extraction_notes
            }
        }

        return json.dumps(output, ensure_ascii=False, indent=2)

    def generate_extraction_report(self, result: ExtractionResult) -> str:
        """
        生成提取报告

        :param result: 提取结果
        :return: Markdown格式报告
        """
        report = []
        report.append("# 产品信息提取报告\n")

        # 提取概览
        report.append("## 一、提取概览\n")
        report.append(f"- **提取时间**: {result.extraction_metadata.get('extraction_time', '未知')}")
        report.append(f"- **数据来源**: {', '.join(result.extraction_metadata.get('sources', ['未知']))}")
        report.append(f"- **整体置信度**: {result.extraction_metadata.get('overall_confidence', '未知')}")
        report.append(f"- **提取字段数**: {len(result.product_data)}")
        report.append("")

        # 提取的字段
        report.append("## 二、提取的字段\n")
        report.append("| 字段 | 值 | 置信度 | 来源 |")
        report.append("|------|-----|--------|------|")

        for field, value in result.product_data.items():
            if field.startswith("_"):
                continue
            meta = result.extraction_metadata.get(field, {})
            confidence = meta.get("confidence", "-")
            source = meta.get("source", "-")

            if isinstance(value, dict):
                value_str = json.dumps(value, ensure_ascii=False)[:50]
            elif isinstance(value, list):
                value_str = ", ".join(str(v) for v in value[:3])
            else:
                value_str = str(value)[:50]

            report.append(f"| {field} | {value_str} | {confidence} | {source} |")

        report.append("")

        # 缺失字段
        if result.missing_required_fields:
            report.append("## 三、缺失的必填字段\n")
            for field in result.missing_required_fields:
                report.append(f"- ⚠️ **{field}** - 必须补充")
            report.append("")

        # 建议补充
        if result.suggested_complements:
            report.append("## 四、建议补充的信息\n")
            for suggestion in result.suggested_complements:
                report.append(f"- 💡 {suggestion}")
            report.append("")

        # 提取说明
        if result.extraction_notes:
            report.append("## 五、提取说明\n")
            for note in result.extraction_notes:
                report.append(f"- {note}")
            report.append("")

        report.append("---")
        report.append("*报告由非结构化数据提取模块自动生成*")

        return "\n".join(report)


# 命令行接口
if __name__ == "__main__":
    import argparse

    # Windows 下默认 gbk 编码无法输出 ⚠ 等字符，统一改为 utf-8
    if sys.platform == 'win32':
        try:
            sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
            sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')
        except Exception:
            pass

    parser = argparse.ArgumentParser(description="非结构化数据提取")
    parser.add_argument("--text", "-t", help="输入文本")
    parser.add_argument("--file", "-f", help="输入文件路径（文本/文档）")
    parser.add_argument("--image", help="产品图片路径（调用 Vision 模型提取）")
    parser.add_argument("--output", "-o", default="output/extracted_product.json", help="输出文件路径")

    args = parser.parse_args()

    extractor = UnstructuredDataExtractor()

    if args.text:
        result = extractor.extract_from_text(args.text)
    elif args.file:
        with open(args.file, 'r', encoding='utf-8') as file:
            text = file.read()
        result = extractor.extract_from_text(text, source=args.file)
    elif args.image:
        result = extractor.extract_from_image(args.image)
    else:
        print("请提供 --text、--file 或 --image 参数")
        exit(1)

    # 输出结果
    print(extractor.generate_extraction_report(result))

    # 保存JSON
    output_dir = os.path.dirname(args.output)
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)

    with open(args.output, 'w', encoding='utf-8') as f:
        f.write(extractor.generate_standard_json(result))

    print(f"\n结果已保存至: {args.output}")