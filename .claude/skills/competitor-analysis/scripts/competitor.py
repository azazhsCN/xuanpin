"""
竞品分析模块
对标竞品进行全方位对比分析，识别差异化机会
"""
import json
import os
from dataclasses import dataclass, field, asdict
from typing import Dict, List, Any, Optional


@dataclass
class PriceComparison:
    """价格对比结果"""
    product_price: float = 0.0
    avg_competitor_price: float = 0.0
    min_competitor_price: float = 0.0
    max_competitor_price: float = 0.0
    price_position: str = ""
    price_competitiveness: str = ""
    price_strategy: str = ""

    def to_dict(self) -> Dict:
        return asdict(self)


@dataclass
class FeatureComparison:
    """功能特性对比"""
    unique_features: List[str] = field(default_factory=list)
    common_features: List[str] = field(default_factory=list)
    missing_features: List[str] = field(default_factory=list)
    feature_advantage_score: int = 0

    def to_dict(self) -> Dict:
        return asdict(self)


@dataclass
class ReviewComparison:
    """评价对比"""
    satisfaction_comparison: Dict[str, int] = field(default_factory=dict)
    positive_keywords_comparison: Dict[str, List[str]] = field(default_factory=dict)
    pain_points_gap: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict:
        return asdict(self)


@dataclass
class DifferentiationOpportunity:
    """差异化机会"""
    opportunity: str = ""
    description: str = ""
    priority: str = ""

    def to_dict(self) -> Dict:
        return asdict(self)


@dataclass
class MarketPositioning:
    """市场定位"""
    current_position: str = ""
    recommended_position: str = ""
    positioning_gap: str = ""

    def to_dict(self) -> Dict:
        return asdict(self)


@dataclass
class CompetitorAnalysisResult:
    """竞品分析结果"""
    competitor_count: int = 0
    price_comparison: PriceComparison = field(default_factory=PriceComparison)
    feature_comparison: FeatureComparison = field(default_factory=FeatureComparison)
    review_comparison: ReviewComparison = field(default_factory=ReviewComparison)
    differentiation_opportunities: List[DifferentiationOpportunity] = field(default_factory=list)
    market_positioning: MarketPositioning = field(default_factory=MarketPositioning)
    strategy_suggestions: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict:
        return {
            "competitor_count": self.competitor_count,
            "price_comparison": self.price_comparison.to_dict(),
            "feature_comparison": self.feature_comparison.to_dict(),
            "review_comparison": self.review_comparison.to_dict(),
            "differentiation_opportunities": [o.to_dict() for o in self.differentiation_opportunities],
            "market_positioning": self.market_positioning.to_dict(),
            "strategy_suggestions": self.strategy_suggestions
        }


class CompetitorAnalyzer:
    """
    竞品分析器
    执行多维度竞品对比分析
    """

    # 正面情感关键词
    POSITIVE_KEYWORDS = [
        "好", "棒", "满意", "推荐", "不错", "喜欢", "优质", "实惠",
        "划算", "新鲜", "正宗", "方便", "值得"
    ]

    # 负面情感关键词
    NEGATIVE_KEYWORDS = [
        "差", "坏", "失望", "退货", "垃圾", "不值", "假", "骗",
        "难吃", "过期", "破损"
    ]

    # 常见产品特性
    COMMON_FEATURES = {
        "农产品": ["天然", "有机", "绿色", "无添加", "产地直供"],
        "农产品-深加工": ["即食", "方便", "营养丰富", "传统工艺", "保鲜"],
        "食品": ["口感好", "味道佳", "包装精美", "保质期长"],
        "保健品": ["功效显著", "天然成分", "易吸收", "无副作用"]
    }

    def __init__(self, config: Dict = None):
        self.config = config or {}

    def analyze(self, product_data: Dict) -> CompetitorAnalysisResult:
        """
        执行竞品分析

        :param product_data: 产品数据
        :return: 竞品分析结果
        """
        # 提取数据
        product = product_data.get("product", product_data)
        product_name = product.get("product_name", "")
        product_price = self._safe_float(product.get("price", 0))
        product_description = product.get("description", "")
        product_reviews = product.get("reviews", [])
        product_features = product.get("specifications", {})
        product_category = product.get("category", "")
        competitors = product.get("competitors", [])

        if not competitors:
            return self._no_competitor_result()

        # 价格对比分析
        price_comparison = self._analyze_price(product_price, competitors)

        # 功能特性对比
        feature_comparison = self._analyze_features(
            product_description, product_features, product_category, competitors
        )

        # 评价对比分析
        review_comparison = self._analyze_reviews(product_reviews, competitors)

        # 差异化机会识别
        opportunities = self._identify_opportunities(
            price_comparison, feature_comparison, review_comparison, product_category
        )

        # 市场定位分析
        positioning = self._analyze_positioning(
            product_price, price_comparison, feature_comparison
        )

        # 策略建议
        suggestions = self._generate_suggestions(
            price_comparison, feature_comparison, opportunities
        )

        return CompetitorAnalysisResult(
            competitor_count=len(competitors),
            price_comparison=price_comparison,
            feature_comparison=feature_comparison,
            review_comparison=review_comparison,
            differentiation_opportunities=opportunities,
            market_positioning=positioning,
            strategy_suggestions=suggestions
        )

    def _safe_float(self, value) -> float:
        """安全转换为浮点数"""
        try:
            return float(value) if value is not None else 0.0
        except (ValueError, TypeError):
            return 0.0

    def _no_competitor_result(self) -> CompetitorAnalysisResult:
        """无竞品时的结果"""
        return CompetitorAnalysisResult(
            competitor_count=0,
            price_comparison=PriceComparison(
                price_position="无竞品数据",
                price_competitiveness="无法比较",
                price_strategy="建议补充竞品数据进行对比分析"
            ),
            feature_comparison=FeatureComparison(
                feature_advantage_score=70
            ),
            review_comparison=ReviewComparison(),
            differentiation_opportunities=[
                DifferentiationOpportunity(
                    opportunity="数据补充",
                    description="建议收集竞品数据进行对比分析",
                    priority="高"
                )
            ],
            market_positioning=MarketPositioning(
                current_position="待分析",
                recommended_position="待分析"
            ),
            strategy_suggestions=["建议收集主要竞品数据进行对比分析"]
        )

    def _analyze_price(self, product_price: float, competitors: List) -> PriceComparison:
        """价格对比分析"""
        competitor_prices = []
        for comp in competitors:
            try:
                price = float(comp.get("price", 0) or 0)
                if price > 0:
                    competitor_prices.append(price)
            except (ValueError, TypeError):
                continue

        if not competitor_prices:
            return PriceComparison(
                product_price=product_price,
                price_position="无法定位",
                price_competitiveness="无竞品价格数据",
                price_strategy="建议收集竞品价格信息"
            )

        avg_price = sum(competitor_prices) / len(competitor_prices)
        min_price = min(competitor_prices)
        max_price = max(competitor_prices)

        # 价格定位
        if product_price < min_price:
            position = "性价比定位"
            competitiveness = "价格最低，性价比优势明显"
            strategy = "可适当提升价格，强化价值感"
        elif product_price > max_price:
            position = "高端定位"
            competitiveness = "价格最高，需强化品质价值"
            strategy = "强化品质和品牌价值，避免价格战"
        elif product_price < avg_price * 0.9:
            position = "性价比定位"
            competitiveness = "价格优势明显"
            strategy = "保持价格优势，突出性价比卖点"
        elif product_price > avg_price * 1.1:
            position = "中高端定位"
            competitiveness = "价格略高，需强化差异化"
            strategy = "突出差异化优势，避免正面价格竞争"
        else:
            position = "中端定位"
            competitiveness = "价格相当"
            strategy = "突出差异化卖点，避免价格战"

        return PriceComparison(
            product_price=product_price,
            avg_competitor_price=round(avg_price, 2),
            min_competitor_price=min_price,
            max_competitor_price=max_price,
            price_position=position,
            price_competitiveness=competitiveness,
            price_strategy=strategy
        )

    def _analyze_features(self, description: str, specs: Dict,
                          category: str, competitors: List) -> FeatureComparison:
        """功能特性对比"""
        # 提取产品特性
        product_features = self._extract_features(description, specs, category)

        # 提取竞品特性
        competitor_features = set()
        for comp in competitors:
            comp_desc = comp.get("description", "")
            comp_specs = comp.get("specifications", {})
            comp_features = self._extract_features(comp_desc, comp_specs, category)
            competitor_features.update(comp_features)

        # 计算独特特性、共同特性和缺失特性
        unique_features = list(product_features - competitor_features)
        common_features = list(product_features & competitor_features)
        missing_features = list(competitor_features - product_features)

        # 计算特性优势分
        if competitor_features:
            uniqueness_ratio = len(unique_features) / len(product_features) if product_features else 0
            coverage_ratio = len(common_features) / len(competitor_features) if competitor_features else 0
            advantage_score = int(uniqueness_ratio * 50 + coverage_ratio * 50)
        else:
            advantage_score = 70

        return FeatureComparison(
            unique_features=unique_features[:5],
            common_features=common_features[:5],
            missing_features=missing_features[:5],
            feature_advantage_score=min(advantage_score, 100)
        )

    def _extract_features(self, description: str, specs: Dict, category: str) -> set:
        """从描述和规格中提取特性"""
        features = set()

        # 从描述中提取
        if description:
            # 特性关键词
            feature_keywords = [
                "天然", "有机", "绿色", "无添加", "传统", "手工", "新鲜",
                "即食", "方便", "营养", "健康", "低糖", "低脂",
                "包装精美", "便携", "送礼", "礼品", "礼盒"
            ]
            for kw in feature_keywords:
                if kw in description:
                    features.add(kw)

        # 从规格中提取
        if specs:
            for key, value in specs.items():
                key_lower = key.lower()
                if any(kw in key_lower for kw in ["产地", "来源", "工艺"]):
                    features.add(f"{key}: {value}")

        # 从类别推断
        if category in self.COMMON_FEATURES:
            # 不直接添加，只作为参考
            pass

        return features

    def _analyze_reviews(self, product_reviews: List, competitors: List) -> ReviewComparison:
        """评价对比分析"""
        # 产品满意度
        product_satisfaction = self._calculate_satisfaction(product_reviews)

        # 竞品满意度
        competitor_satisfactions = []
        competitor_keywords = []

        for comp in competitors:
            comp_reviews = comp.get("reviews", [])
            if comp_reviews:
                sat = self._calculate_satisfaction(comp_reviews)
                competitor_satisfactions.append(sat)
                # 提取关键词
                keywords = self._extract_keywords(comp_reviews)
                competitor_keywords.extend(keywords)

        # 计算竞品平均满意度
        avg_competitor_satisfaction = (
            sum(competitor_satisfactions) / len(competitor_satisfactions)
            if competitor_satisfactions else 50
        )

        # 产品关键词
        product_keywords = self._extract_keywords(product_reviews)

        # 痛点差距分析
        pain_points_gap = []
        if product_satisfaction > avg_competitor_satisfaction:
            pain_points_gap.append("竞品存在用户痛点，产品满意度优势明显")
        elif product_satisfaction < avg_competitor_satisfaction:
            pain_points_gap.append("竞品满意度更高，需提升产品体验")

        return ReviewComparison(
            satisfaction_comparison={
                "product": product_satisfaction,
                "competitors_avg": int(avg_competitor_satisfaction)
            },
            positive_keywords_comparison={
                "product": product_keywords[:5],
                "competitors": list(set(competitor_keywords))[:5]
            },
            pain_points_gap=pain_points_gap
        )

    def _calculate_satisfaction(self, reviews: List) -> int:
        """计算满意度"""
        if not reviews:
            return 50

        positive = 0
        negative = 0

        for review in reviews:
            content = review.get("content", "") or review.get("text", "")
            if not content:
                continue

            has_positive = any(kw in content for kw in self.POSITIVE_KEYWORDS)
            has_negative = any(kw in content for kw in self.NEGATIVE_KEYWORDS)

            if has_positive and not has_negative:
                positive += 1
            elif has_negative and not has_positive:
                negative += 1

        total = positive + negative
        if total == 0:
            return 50

        return int(positive / total * 100)

    def _extract_keywords(self, reviews: List) -> List[str]:
        """提取关键词"""
        keywords = []
        for review in reviews[:50]:
            content = review.get("content", "") or review.get("text", "")
            if content:
                # 简单关键词提取
                for kw in self.POSITIVE_KEYWORDS:
                    if kw in content and kw not in keywords:
                        keywords.append(kw)
        return keywords[:10]

    def _identify_opportunities(self, price_comp: PriceComparison,
                                feature_comp: FeatureComparison,
                                review_comp: ReviewComparison,
                                category: str) -> List[DifferentiationOpportunity]:
        """识别差异化机会"""
        opportunities = []

        # 基于价格的机会
        if price_comp.price_position == "性价比定位":
            opportunities.append(DifferentiationOpportunity(
                opportunity="价格差异化",
                description="保持价格优势，强化性价比认知",
                priority="高"
            ))
        elif price_comp.price_position == "高端定位":
            opportunities.append(DifferentiationOpportunity(
                opportunity="价值差异化",
                description="强化品质和品牌价值，支撑高端定位",
                priority="高"
            ))

        # 基于特性的机会
        if feature_comp.unique_features:
            unique_str = "、".join(feature_comp.unique_features[:3])
            opportunities.append(DifferentiationOpportunity(
                opportunity="特性差异化",
                description=f"突出独特卖点：{unique_str}",
                priority="高"
            ))

        if feature_comp.missing_features:
            missing_str = "、".join(feature_comp.missing_features[:3])
            opportunities.append(DifferentiationOpportunity(
                opportunity="功能完善",
                description=f"可考虑增加：{missing_str}",
                priority="中"
            ))

        # 基于评价的机会
        sat_comp = review_comp.satisfaction_comparison
        if sat_comp.get("product", 0) > sat_comp.get("competitors_avg", 50):
            opportunities.append(DifferentiationOpportunity(
                opportunity="口碑差异化",
                description="满意度领先，可强化口碑营销",
                priority="中"
            ))

        # 基于类别的机会
        if "农产品" in category:
            opportunities.append(DifferentiationOpportunity(
                opportunity="地域差异化",
                description="强化产地优势和地域特色",
                priority="高"
            ))

        return opportunities[:5] if opportunities else [
            DifferentiationOpportunity(
                opportunity="综合优化",
                description="建议全面提升产品竞争力",
                priority="中"
            )
        ]

    def _analyze_positioning(self, product_price: float,
                             price_comp: PriceComparison,
                             feature_comp: FeatureComparison) -> MarketPositioning:
        """分析市场定位"""
        # 当前定位
        if price_comp.price_position == "性价比定位":
            current = "性价比产品"
        elif price_comp.price_position == "高端定位":
            current = "高端产品"
        elif price_comp.price_position == "中高端定位":
            current = "品质中高端"
        else:
            current = "品质中端"

        # 推荐定位
        if feature_comp.feature_advantage_score >= 70:
            if feature_comp.unique_features:
                recommended = "特色精品"
            else:
                recommended = "品质优选"
        else:
            recommended = "性价比选择"

        # 定位差距
        gap = ""
        if current != recommended:
            gap = f"当前定位为{current}，建议向{recommended}转型"

        return MarketPositioning(
            current_position=current,
            recommended_position=recommended,
            positioning_gap=gap if gap else "定位合理，持续优化"
        )

    def _generate_suggestions(self, price_comp: PriceComparison,
                              feature_comp: FeatureComparison,
                              opportunities: List) -> List[str]:
        """生成策略建议"""
        suggestions = []

        # 价格策略
        suggestions.append(price_comp.price_strategy)

        # 特性策略
        if feature_comp.unique_features:
            unique_str = "、".join(feature_comp.unique_features[:2])
            suggestions.append(f"强化独特卖点：{unique_str}，建立差异化认知")

        if feature_comp.missing_features:
            suggestions.append("关注竞品优势特性，考虑产品迭代优化")

        # 基于机会的建议
        for opp in opportunities[:3]:
            if opp.priority == "高":
                suggestions.append(f"{opp.description}")

        # 去重
        suggestions = list(dict.fromkeys(suggestions))
        return suggestions[:5] if suggestions else ["建议持续关注竞品动态，优化产品策略"]


# 命令行接口
if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="竞品分析")
    parser.add_argument("--input", "-i", required=True, help="输入文件路径(JSON)")
    parser.add_argument("--output", "-o", default="output/competitor_result.json", help="输出文件路径")

    args = parser.parse_args()

    # 加载数据
    with open(args.input, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # 执行分析
    analyzer = CompetitorAnalyzer()
    result = analyzer.analyze(data)

    # 保存结果
    output_dir = os.path.dirname(args.output)
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)

    with open(args.output, 'w', encoding='utf-8') as f:
        json.dump(result.to_dict(), f, ensure_ascii=False, indent=2)

    print(f"竞品数量: {result.competitor_count}")
    print(f"价格定位: {result.price_comparison.price_position}")
    print(f"特性优势分: {result.feature_comparison.feature_advantage_score}")
    print(f"结果已保存至: {args.output}")