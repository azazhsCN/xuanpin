"""
负面因素识别分析器
从产品/生产商/市场/营销四个层面识别负面因素和滞销风险
"""
import json
import os
import re
from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, Any, List, Optional


@dataclass
class NegativeFactorResult:
    """负面因素识别结果"""
    overall_risk_level: str = "中"
    risk_score: int = 50
    negative_factors: Dict[str, Any] = field(default_factory=dict)
    top_3_risks: List[Dict] = field(default_factory=list)
    recommendation: str = ""
    analysis_time: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self) -> Dict:
        return {
            "overall_risk_level": self.overall_risk_level,
            "risk_score": self.risk_score,
            "negative_factors": self.negative_factors,
            "top_3_risks": self.top_3_risks,
            "recommendation": self.recommendation,
            "analysis_time": self.analysis_time
        }


class NegativeFactorAnalyzer:
    """
    负面因素识别分析器

    负面因素分类体系：
    ├── 产品层面
    │   ├── 同质化严重
    │   ├── 品质问题
    │   ├── 包装缺陷
    │   └── 定价不合理
    ├── 生产商层面
    │   ├── 企业信用风险
    │   ├── 生产能力不足
    │   └── 资质认证缺失
    ├── 市场层面
    │   ├── 市场需求饱和
    │   ├── 竞争过度激烈
    │   └── 趋势下行
    └── 营销层面
        ├── 卖点不清晰
        ├── 目标人群错位
        └── 渠道不匹配
    """

    def __init__(self, config: Dict = None):
        self.config = config or {}

        # 负面情感关键词
        self.negative_keywords = [
            "差", "坏", "失望", "退货", "垃圾", "不值", "假", "骗",
            "难吃", "过期", "发霉", "变质", "破损", "异味", "太甜",
            "太咸", "太淡", "不好", "一般", "不满意", "不新鲜"
        ]

        # 正面情感关键词
        self.positive_keywords = [
            "好", "棒", "满意", "推荐", "不错", "喜欢", "优质",
            "实惠", "划算", "新鲜", "正宗", "美味", "好吃"
        ]

    def analyze(self, data: Dict) -> NegativeFactorResult:
        """
        执行负面因素识别分析

        :param data: 产品数据（可以是原始数据或处理后的数据）
        :return: 负面因素识别结果
        """
        result = NegativeFactorResult()

        # 提取或构建产品信息
        product = data.get("product", data)
        review_sentiment = data.get("review_sentiment", {})
        metadata = data.get("metadata", {})

        # 四层面分析
        product_factors = self._analyze_product_level(product, review_sentiment)
        manufacturer_factors = self._analyze_manufacturer_level(product)
        market_factors = self._analyze_market_level(product)
        marketing_factors = self._analyze_marketing_level(product, data)

        result.negative_factors = {
            "product": product_factors,
            "manufacturer": manufacturer_factors,
            "market": market_factors,
            "marketing": marketing_factors
        }

        # 计算综合风险评分
        risk_score = self._calculate_risk_score(
            product_factors, manufacturer_factors, market_factors, marketing_factors
        )
        result.risk_score = risk_score

        # 确定风险等级
        result.overall_risk_level = self._determine_risk_level(risk_score)

        # 识别主要风险
        result.top_3_risks = self._identify_top_risks(result.negative_factors)

        # 生成建议
        result.recommendation = self._generate_recommendation(result)

        return result

    def _analyze_product_level(self, product: Dict, review_sentiment: Dict) -> Dict:
        """分析产品层面风险"""
        factors = {
            "homogeneity_score": 0,      # 同质化评分 1-5
            "quality_risk": "低",        # 品质风险等级
            "packaging_issues": [],      # 包装问题
            "pricing_issue_score": 0,    # 定价问题评分 1-5
            "details": ""
        }

        # 同质化评估（基于竞品数量）
        competitors = product.get("competitors", [])
        if len(competitors) > 10:
            factors["homogeneity_score"] = 5
        elif len(competitors) > 5:
            factors["homogeneity_score"] = 4
        elif len(competitors) > 3:
            factors["homogeneity_score"] = 3
        elif len(competitors) > 1:
            factors["homogeneity_score"] = 2
        else:
            factors["homogeneity_score"] = 1

        # 品质风险评估（基于评论情感）
        negative_ratio = review_sentiment.get("negative_ratio", 0)
        if negative_ratio > 30:
            factors["quality_risk"] = "高"
        elif negative_ratio > 15:
            factors["quality_risk"] = "中"
        else:
            factors["quality_risk"] = "低"

        # 定价评估（基于竞品价格对比）
        price = float(product.get("price", 0) or 0)
        if competitors and price > 0:
            competitor_prices = [
                float(c.get("price", 0) or 0)
                for c in competitors
                if c.get("price")
            ]
            if competitor_prices:
                avg_price = sum(competitor_prices) / len(competitor_prices)
                if price > avg_price * 1.3:
                    factors["pricing_issue_score"] = 5
                elif price > avg_price * 1.1:
                    factors["pricing_issue_score"] = 3
                else:
                    factors["pricing_issue_score"] = 1

        # 包装问题（基于评论关键词）
        reviews = product.get("reviews", [])
        packaging_keywords = ["包装", "盒子", "袋子", "外观", "颜值"]
        packaging_issues = []
        for review in reviews[:50]:
            content = review.get("content", "")
            if any(kw in content for kw in packaging_keywords):
                if any(neg in content for neg in self.negative_keywords):
                    packaging_issues.append(content[:50])
        if packaging_issues:
            factors["packaging_issues"] = packaging_issues[:3]

        # 生成详情
        details = []
        if factors["homogeneity_score"] >= 4:
            details.append("市场竞争激烈，产品同质化程度较高")
        if factors["quality_risk"] == "高":
            details.append("用户负面评价较多，品质存在风险")
        if factors["pricing_issue_score"] >= 4:
            details.append("定价偏高，市场竞争力不足")
        factors["details"] = "；".join(details) if details else "产品层面风险可控"

        return factors

    def _analyze_manufacturer_level(self, product: Dict) -> Dict:
        """分析生产商层面风险"""
        factors = {
            "credit_risk": "低",
            "production_capacity": "未知",
            "certification_status": "未知",
            "details": ""
        }

        manufacturer = product.get("manufacturer", {})
        if not manufacturer:
            factors["credit_risk"] = "高"
            factors["production_capacity"] = "未知"
            factors["certification_status"] = "缺失"
            factors["details"] = "生产商信息缺失，无法评估企业风险"
            return factors

        # 信用风险评估
        credit_level = manufacturer.get("credit_level", "") or ""
        credit_level_lower = credit_level.lower() if credit_level else ""
        if credit_level in ["C", "D"] or credit_level_lower in ["差", "低"]:
            factors["credit_risk"] = "高"
        elif credit_level in ["B"] or credit_level_lower in ["中", "一般"]:
            factors["credit_risk"] = "中"
        else:
            factors["credit_risk"] = "低"

        # 资质认证状态
        certifications = manufacturer.get("certifications", [])
        if not certifications:
            factors["certification_status"] = "缺失"
        elif len(certifications) >= 3:
            factors["certification_status"] = "完整"
        else:
            factors["certification_status"] = "部分缺失"

        # 生产能力评估
        factors["production_capacity"] = "充足"  # 默认假设

        # 生成详情
        details = []
        if factors["credit_risk"] == "高":
            details.append("企业信用存在风险")
        if factors["certification_status"] == "缺失":
            details.append("资质认证缺失")
        factors["details"] = "；".join(details) if details else "生产商资质良好"

        return factors

    def _analyze_market_level(self, product: Dict) -> Dict:
        """分析市场层面风险"""
        factors = {
            "saturation_score": 0,       # 饱和度评分 1-5
            "competition_score": 0,      # 竞争评分 1-5
            "trend": "未知",             # 市场趋势
            "details": ""
        }

        # 市场趋势数据
        market_trend = product.get("market_trend", {})

        if market_trend:
            # 增长率
            growth_rate = market_trend.get("growth_rate", "")
            if "-" in str(growth_rate):
                factors["trend"] = "下行"
            elif growth_rate and "+" in str(growth_rate):
                factors["trend"] = "上升"
            else:
                factors["trend"] = "平稳"

            # 竞争指数
            competition_index = market_trend.get("competition_index", 0)
            if competition_index > 70:
                factors["competition_score"] = 5
            elif competition_index > 50:
                factors["competition_score"] = 4
            elif competition_index > 30:
                factors["competition_score"] = 3
            else:
                factors["competition_score"] = 2

            # 需求水平
            demand_level = market_trend.get("demand_level", "")
            if demand_level == "低":
                factors["saturation_score"] = 5
            elif demand_level == "中等":
                factors["saturation_score"] = 3
            else:
                factors["saturation_score"] = 2
        else:
            # 无市场数据时的默认评估
            competitors = product.get("competitors", [])
            if len(competitors) > 10:
                factors["competition_score"] = 5
                factors["saturation_score"] = 4
            elif len(competitors) > 5:
                factors["competition_score"] = 3
                factors["saturation_score"] = 3
            else:
                factors["competition_score"] = 2
                factors["saturation_score"] = 2
            factors["trend"] = "未知"

        # 生成详情
        details = []
        if factors["saturation_score"] >= 4:
            details.append("市场需求可能趋于饱和")
        if factors["competition_score"] >= 4:
            details.append("市场竞争激烈")
        if factors["trend"] == "下行":
            details.append("市场趋势下行")
        factors["details"] = "；".join(details) if details else "市场环境相对乐观"

        return factors

    def _analyze_marketing_level(self, product: Dict, data: Dict) -> Dict:
        """分析营销层面风险"""
        factors = {
            "selling_point_clarity": "未知",
            "audience_match": "未知",
            "channel_fit": "未知",
            "details": ""
        }

        # 卖点清晰度评估
        description = product.get("description", "") or data.get("cleaned_description", "")
        if description:
            # 检查是否有明确的卖点关键词
            selling_keywords = ["特产", "正宗", "优质", "新鲜", "精选", "有机", "绿色"]
            selling_count = sum(1 for kw in selling_keywords if kw in description)
            if selling_count >= 3:
                factors["selling_point_clarity"] = "清晰"
            elif selling_count >= 1:
                factors["selling_point_clarity"] = "一般"
            else:
                factors["selling_point_clarity"] = "模糊"
        else:
            factors["selling_point_clarity"] = "模糊"

        # 目标人群匹配度（基于评论分析）
        reviews = product.get("reviews", [])
        if reviews:
            positive_ratio = sum(
                1 for r in reviews
                if any(kw in r.get("content", "") for kw in self.positive_keywords)
            ) / len(reviews) if reviews else 0
            if positive_ratio > 0.6:
                factors["audience_match"] = "高"
            elif positive_ratio > 0.3:
                factors["audience_match"] = "中"
            else:
                factors["audience_match"] = "低"
        else:
            factors["audience_match"] = "未知"

        # 渠道适配性（默认评估）
        factors["channel_fit"] = "中"

        # 生成详情
        details = []
        if factors["selling_point_clarity"] == "模糊":
            details.append("产品卖点不够清晰")
        if factors["audience_match"] == "低":
            details.append("目标人群匹配度较低")
        factors["details"] = "；".join(details) if details else "营销策略基本合理"

        return factors

    def _calculate_risk_score(
        self,
        product_factors: Dict,
        manufacturer_factors: Dict,
        market_factors: Dict,
        marketing_factors: Dict
    ) -> int:
        """计算综合风险评分"""
        score = 0

        # 产品层面权重 35%
        product_score = 0
        product_score += product_factors.get("homogeneity_score", 0) * 5
        product_score += 20 if product_factors.get("quality_risk") == "高" else (
            10 if product_factors.get("quality_risk") == "中" else 0
        )
        product_score += product_factors.get("pricing_issue_score", 0) * 4
        score += product_score * 0.35

        # 生产商层面权重 20%
        manufacturer_score = 0
        manufacturer_score += 25 if manufacturer_factors.get("credit_risk") == "高" else (
            15 if manufacturer_factors.get("credit_risk") == "中" else 0
        )
        manufacturer_score += 15 if manufacturer_factors.get("certification_status") == "缺失" else 0
        score += manufacturer_score * 0.20

        # 市场层面权重 30%
        market_score = 0
        market_score += market_factors.get("saturation_score", 0) * 5
        market_score += market_factors.get("competition_score", 0) * 5
        market_score += 15 if market_factors.get("trend") == "下行" else 0
        score += market_score * 0.30

        # 营销层面权重 15%
        marketing_score = 0
        marketing_score += 15 if marketing_factors.get("selling_point_clarity") == "模糊" else 0
        marketing_score += 10 if marketing_factors.get("audience_match") == "低" else 0
        score += marketing_score * 0.15

        return min(int(score), 100)

    def _determine_risk_level(self, risk_score: int) -> str:
        """确定风险等级"""
        if risk_score >= 61:
            return "高"
        elif risk_score >= 31:
            return "中"
        else:
            return "低"

    def _identify_top_risks(self, negative_factors: Dict) -> List[Dict]:
        """识别主要风险"""
        risks = []

        # 产品层面风险
        product = negative_factors.get("product", {})
        if product.get("homogeneity_score", 0) >= 4:
            risks.append({
                "risk": "产品同质化严重",
                "impact": "高",
                "probability": "高",
                "dimension": "产品"
            })
        if product.get("quality_risk") == "高":
            risks.append({
                "risk": "产品品质存在风险",
                "impact": "高",
                "probability": "中",
                "dimension": "产品"
            })
        if product.get("pricing_issue_score", 0) >= 4:
            risks.append({
                "risk": "定价偏高，竞争力不足",
                "impact": "中",
                "probability": "高",
                "dimension": "产品"
            })

        # 生产商层面风险
        manufacturer = negative_factors.get("manufacturer", {})
        if manufacturer.get("credit_risk") == "高":
            risks.append({
                "risk": "企业信用存在风险",
                "impact": "高",
                "probability": "中",
                "dimension": "生产商"
            })
        if manufacturer.get("certification_status") == "缺失":
            risks.append({
                "risk": "资质认证缺失",
                "impact": "中",
                "probability": "高",
                "dimension": "生产商"
            })

        # 市场层面风险
        market = negative_factors.get("market", {})
        if market.get("competition_score", 0) >= 4:
            risks.append({
                "risk": "市场竞争激烈",
                "impact": "高",
                "probability": "高",
                "dimension": "市场"
            })
        if market.get("saturation_score", 0) >= 4:
            risks.append({
                "risk": "市场需求趋于饱和",
                "impact": "中",
                "probability": "中",
                "dimension": "市场"
            })
        if market.get("trend") == "下行":
            risks.append({
                "risk": "市场趋势下行",
                "impact": "高",
                "probability": "中",
                "dimension": "市场"
            })

        # 营销层面风险
        marketing = negative_factors.get("marketing", {})
        if marketing.get("selling_point_clarity") == "模糊":
            risks.append({
                "risk": "产品卖点不清晰",
                "impact": "中",
                "probability": "高",
                "dimension": "营销"
            })
        if marketing.get("audience_match") == "低":
            risks.append({
                "risk": "目标人群匹配度低",
                "impact": "中",
                "probability": "中",
                "dimension": "营销"
            })

        # 按影响程度排序
        impact_order = {"高": 3, "中": 2, "低": 1}
        risks.sort(key=lambda x: impact_order.get(x.get("impact", "低"), 0), reverse=True)

        return risks[:3]

    def _generate_recommendation(self, result: NegativeFactorResult) -> str:
        """生成风险规避建议"""
        recommendations = []

        for risk in result.top_3_risks:
            dimension = risk.get("dimension", "")
            risk_name = risk.get("risk", "")

            if "同质化" in risk_name:
                recommendations.append("挖掘产品独特卖点，突出差异化优势")
            elif "品质" in risk_name:
                recommendations.append("加强品质管控，提升用户满意度")
            elif "定价" in risk_name:
                recommendations.append("优化定价策略，提高性价比竞争力")
            elif "信用" in risk_name:
                recommendations.append("核查企业资质，评估合作风险")
            elif "认证" in risk_name:
                recommendations.append("完善资质认证，提升产品可信度")
            elif "竞争" in risk_name:
                recommendations.append("制定差异化竞争策略，避开正面竞争")
            elif "饱和" in risk_name:
                recommendations.append("寻找细分市场机会，避开红海竞争")
            elif "趋势" in risk_name:
                recommendations.append("关注市场动态，适时调整选品策略")
            elif "卖点" in risk_name:
                recommendations.append("提炼核心卖点，优化产品描述")
            elif "人群" in risk_name:
                recommendations.append("精准定位目标人群，优化营销策略")

        if recommendations:
            return "；".join(recommendations[:5])
        else:
            return "产品整体风险可控，建议持续关注市场动态"

    def save_result(self, result: NegativeFactorResult, output_path: str):
        """保存分析结果"""
        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(result.to_dict(), f, ensure_ascii=False, indent=2)


# 命令行接口
if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="负面因素识别分析器")
    parser.add_argument("--input", "-i", required=True, help="输入文件路径")
    parser.add_argument("--output", "-o", default="output/negative_analysis.json", help="输出文件路径")

    args = parser.parse_args()

    # 加载数据
    with open(args.input, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # 分析
    analyzer = NegativeFactorAnalyzer()
    result = analyzer.analyze(data)

    # 保存结果
    analyzer.save_result(result, args.output)

    print(f"分析完成:")
    print(f"  风险等级: {result.overall_risk_level}")
    print(f"  风险评分: {result.risk_score}")
    print(f"  主要风险: {', '.join([r['risk'] for r in result.top_3_risks])}")