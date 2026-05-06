"""
产品数据处理器
多模态产品数据的收集、清洗和标准化处理
"""
import json
import re
import csv
import os
from dataclasses import dataclass, field, asdict
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Dict, Any, Union


@dataclass
class ProductData:
    """产品数据结构"""
    product_id: str = ""
    product_name: str = ""
    category: str = ""
    description: str = ""
    price: float = 0.0
    specifications: Dict[str, Any] = field(default_factory=dict)
    images: List[str] = field(default_factory=list)
    reviews: List[Dict] = field(default_factory=list)
    sales_data: Dict[str, Any] = field(default_factory=dict)
    manufacturer: Dict[str, Any] = field(default_factory=dict)
    competitors: List[Dict] = field(default_factory=list)
    market_trend: Dict[str, Any] = field(default_factory=dict)
    source: str = ""
    collect_time: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self) -> Dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict) -> "ProductData":
        # 安全转换价格
        try:
            price = float(data.get("price", 0) or 0)
        except (ValueError, TypeError):
            price = 0.0

        return cls(
            product_id=data.get("product_id", ""),
            product_name=data.get("product_name", ""),
            category=data.get("category", ""),
            description=data.get("description", ""),
            price=price,
            specifications=data.get("specifications", {}),
            images=data.get("images", []),
            reviews=data.get("reviews", []),
            sales_data=data.get("sales_data", {}),
            manufacturer=data.get("manufacturer", {}),
            competitors=data.get("competitors", []),
            market_trend=data.get("market_trend", {}),
            source=data.get("source", ""),
        )


@dataclass
class ProcessedData:
    """处理后数据结构"""
    product: ProductData
    cleaned_description: str = ""
    review_summary: str = ""
    review_sentiment: Dict[str, Any] = field(default_factory=dict)
    image_info: List[Dict] = field(default_factory=list)
    competitor_summary: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict:
        return {
            "product": self.product.to_dict(),
            "cleaned_description": self.cleaned_description,
            "review_summary": self.review_summary,
            "review_sentiment": self.review_sentiment,
            "image_info": self.image_info,
            "competitor_summary": self.competitor_summary,
            "metadata": self.metadata
        }


class ProductDataProcessor:
    """
    产品数据处理器
    负责多模态数据的收集、预处理和标准化
    """

    def __init__(self, config: Dict = None):
        self.config = config or {}
        self.errors = []
        self.warnings = []

    def process(self, raw_data: Union[Dict, str, Path]) -> ProcessedData:
        """
        处理原始数据

        :param raw_data: 原始产品数据（字典或文件路径）
        :return: 处理后的标准化数据
        """
        # 支持文件路径输入
        if isinstance(raw_data, (str, Path)):
            raw_data = self._load_from_file(raw_data)

        # 创建产品数据对象
        product = ProductData.from_dict(raw_data)

        # 数据验证
        self._validate_data(product)

        # 文本清洗
        cleaned_description = self._clean_text(product.description)

        # 评论处理
        review_summary = self._aggregate_reviews(product.reviews)
        review_sentiment = self._analyze_review_sentiment(product.reviews)

        # 图片预处理
        image_info = self._preprocess_images(product.images)

        # 竞品数据整理
        competitor_summary = self._summarize_competitors(product.competitors)

        # 数据质量评估
        data_quality = self._assess_data_quality(product)

        return ProcessedData(
            product=product,
            cleaned_description=cleaned_description,
            review_summary=review_summary,
            review_sentiment=review_sentiment,
            image_info=image_info,
            competitor_summary=competitor_summary,
            metadata={
                "process_time": datetime.now().isoformat(),
                "data_quality": data_quality,
                "errors": self.errors,
                "warnings": self.warnings
            }
        )

    def _load_from_file(self, file_path: Union[str, Path]) -> Dict:
        """从文件加载数据"""
        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(f"文件不存在: {file_path}")

        suffix = path.suffix.lower()

        if suffix == '.json':
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        elif suffix == '.csv':
            return self._load_csv(path)
        else:
            raise ValueError(f"不支持的文件格式: {suffix}")

    def _load_csv(self, path: Path) -> Dict:
        """加载CSV文件"""
        try:
            with open(path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                rows = list(reader)
        except UnicodeDecodeError:
            # 尝试 GBK 编码
            with open(path, 'r', encoding='gbk') as f:
                reader = csv.DictReader(f)
                rows = list(reader)

        if len(rows) == 1:
            return rows[0]
        elif len(rows) > 1:
            # 多行数据，取第一行作为主数据
            self.warnings.append(f"CSV包含{len(rows)}行数据，仅处理第一行")
            return rows[0]
        else:
            return {}

    def _validate_data(self, product: ProductData) -> bool:
        """验证数据完整性"""
        self.errors = []
        self.warnings = []

        if not product.product_name:
            self.errors.append("产品名称缺失")

        if product.price <= 0:
            self.errors.append("价格无效或缺失")

        if not product.description:
            self.warnings.append("产品描述缺失")

        if not product.images:
            self.warnings.append("缺少产品图片")

        if not product.manufacturer:
            self.warnings.append("生产商信息缺失")

        return len(self.errors) == 0

    def _clean_text(self, text: str) -> str:
        """清洗文本"""
        if not text:
            return ""

        # 移除 HTML 标签
        text = re.sub(r"<[^>]+>", "", text)

        # 移除多余空白
        text = re.sub(r"\s+", " ", text)

        # 保留中文、英文、数字、常用标点
        text = re.sub(r"[^\u4e00-\u9fa5a-zA-Z0-9\s,.!?;:，。！？；：、%°]", "", text)

        return text.strip()

    def _aggregate_reviews(self, reviews: List[Dict]) -> str:
        """聚合评论"""
        if not reviews:
            return "暂无用户评论"

        contents = []
        for review in reviews[:100]:
            content = review.get("content", "") or review.get("text", "")
            if content:
                contents.append(content)

        if not contents:
            return "暂无有效评论内容"

        summary = f"共 {len(reviews)} 条评论，代表性评论摘要：\n"
        for i, content in enumerate(contents[:10], 1):
            summary += f"{i}. {content[:100]}{'...' if len(content) > 100 else ''}\n"

        return summary

    def _analyze_review_sentiment(self, reviews: List[Dict]) -> Dict[str, Any]:
        """分析评论情感"""
        if not reviews:
            return {
                "positive_ratio": 0,
                "negative_ratio": 0,
                "neutral_ratio": 0,
                "total_count": 0
            }

        positive_keywords = ["好", "棒", "满意", "推荐", "不错", "喜欢", "优质", "实惠", "划算", "新鲜", "正宗"]
        negative_keywords = ["差", "坏", "失望", "退货", "垃圾", "不值", "假", "骗", "难吃", "过期"]

        positive = 0
        negative = 0
        neutral = 0

        for review in reviews:
            content = review.get("content", "") or review.get("text", "")
            if not content:
                continue

            has_positive = any(kw in content for kw in positive_keywords)
            has_negative = any(kw in content for kw in negative_keywords)

            if has_positive and not has_negative:
                positive += 1
            elif has_negative and not has_positive:
                negative += 1
            else:
                neutral += 1

        total = positive + negative + neutral
        if total == 0:
            return {
                "positive_ratio": 0,
                "negative_ratio": 0,
                "neutral_ratio": 0,
                "total_count": 0
            }

        return {
            "positive_ratio": round(positive / total * 100, 2),
            "negative_ratio": round(negative / total * 100, 2),
            "neutral_ratio": round(neutral / total * 100, 2),
            "positive_count": positive,
            "negative_count": negative,
            "neutral_count": neutral,
            "total_count": total
        }

    def _preprocess_images(self, image_paths: List[str]) -> List[Dict]:
        """预处理图片"""
        results = []

        for path in image_paths:
            info = {"path": path, "valid": False}

            try:
                img_path = Path(path)
                if img_path.exists():
                    info["valid"] = True
                    info["size_kb"] = round(img_path.stat().st_size / 1024, 2)
                    info["extension"] = img_path.suffix.lower()
            except Exception as e:
                info["error"] = str(e)

            results.append(info)

        return results

    def _summarize_competitors(self, competitors: List[Dict]) -> str:
        """汇总竞品信息"""
        if not competitors:
            return "暂无竞品数据"

        summary = f"共 {len(competitors)} 个竞品：\n"
        for i, comp in enumerate(competitors[:5], 1):
            name = comp.get("name", comp.get("product_name", "未知产品"))
            price = comp.get("price", "未知")
            summary += f"{i}. {name} - 价格: {price}\n"

        return summary

    def _assess_data_quality(self, product: ProductData) -> Dict[str, Any]:
        """评估数据质量"""
        score = 0
        factors = {}

        # 基础信息完整性 (40分)
        if product.product_name:
            score += 10
            factors["has_name"] = True
        if product.description:
            score += 10
            factors["has_description"] = True
        if product.price > 0:
            score += 10
            factors["has_price"] = True
        if product.category:
            score += 10
            factors["has_category"] = True

        # 多模态数据 (30分)
        if product.images:
            score += min(len(product.images) * 5, 15)
            factors["image_count"] = len(product.images)
        if product.reviews:
            score += min(len(product.reviews) * 0.5, 15)
            factors["review_count"] = len(product.reviews)

        # 企业信息 (15分)
        if product.manufacturer:
            score += 10
            factors["has_manufacturer"] = True
        if product.specifications:
            score += 5
            factors["has_specifications"] = True

        # 竞品信息 (15分)
        if product.competitors:
            score += min(len(product.competitors) * 5, 15)
            factors["competitor_count"] = len(product.competitors)

        # 确定等级
        if score >= 80:
            level = "优秀"
        elif score >= 60:
            level = "良好"
        elif score >= 40:
            level = "一般"
        else:
            level = "较差"

        return {
            "score": min(score, 100),
            "level": level,
            "factors": factors,
            "missing_fields": self._get_missing_fields(product, factors)
        }

    def _get_missing_fields(self, product: ProductData, factors: Dict) -> List[str]:
        """获取缺失字段列表"""
        missing = []

        if not factors.get("has_description"):
            missing.append("产品描述")
        if not factors.get("has_category"):
            missing.append("产品类别")
        if not factors.get("image_count"):
            missing.append("产品图片")
        if not factors.get("review_count"):
            missing.append("用户评论")
        if not factors.get("has_manufacturer"):
            missing.append("生产商信息")
        if not factors.get("has_specifications"):
            missing.append("产品规格")

        return missing

    def process_batch(self, data_list: List[Dict]) -> List[ProcessedData]:
        """批量处理数据"""
        results = []
        for i, data in enumerate(data_list):
            try:
                result = self.process(data)
                results.append(result)
            except Exception as e:
                self.errors.append(f"处理第{i+1}条数据失败: {str(e)}")
        return results

    def save_processed_data(self, data: ProcessedData, output_path: str):
        """保存处理后的数据"""
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)

        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data.to_dict(), f, ensure_ascii=False, indent=2)


# 命令行接口
if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="产品数据处理器")
    parser.add_argument("--input", "-i", required=True, help="输入文件路径")
    parser.add_argument("--output", "-o", default="output/processed_data.json", help="输出文件路径")
    parser.add_argument("--batch", "-b", action="store_true", help="批量处理模式")

    args = parser.parse_args()

    processor = ProductDataProcessor()

    if args.batch:
        # 批量处理
        input_path = Path(args.input)
        if input_path.is_dir():
            files = list(input_path.glob("*.json"))
            for f in files:
                result = processor.process(f)
                output_file = Path(args.output) / f"processed_{f.name}"
                processor.save_processed_data(result, output_file)
                print(f"处理完成: {f.name}")
    else:
        # 单文件处理
        result = processor.process(args.input)
        processor.save_processed_data(result, args.output)
        print(f"处理完成，质量得分: {result.metadata['data_quality']['score']}")