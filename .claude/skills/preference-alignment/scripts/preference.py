"""
消费者偏好适配模块
基于4C营销理论分析消费者偏好匹配度
"""
import json
import re
import os
from dataclasses import dataclass, field, asdict
from typing import Dict, List, Any, Optional


@dataclass
class FourCAnalysis:
    """4C分析结果"""
    consumer: Dict[str, Any] = field(default_factory=dict)
    cost: Dict[str, Any] = field(default_factory=dict)
    convenience: Dict[str, Any] = field(default_factory=dict)
    communication: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict:
        return asdict(self)


@dataclass
class ConsumerProfile:
    """消费者画像"""
    demographics: str = ""
    behaviors: str = ""
    psychographics: str = ""
    media_habits: str = ""

    def to_dict(self) -> Dict:
        return asdict(self)


@dataclass
class PreferenceGap:
    """偏好差距"""
    function_gap: List[str] = field(default_factory=list)
    emotion_gap: List[str] = field(default_factory=list)
    culture_gap: List[str] = field(default_factory=list)
    price_gap: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict:
        return asdict(self)


@dataclass
class PreferenceResult:
    """偏好分析结果"""
    overall_match_score: int = 0
    match_level: str = ""
    four_c_analysis: FourCAnalysis = field(default_factory=FourCAnalysis)
    preference_gap: PreferenceGap = field(default_factory=PreferenceGap)
    consumer_profile: ConsumerProfile = field(default_factory=ConsumerProfile)
    optimization_suggestions: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict:
        return {
            "overall_match_score": self.overall_match_score,
            "match_level": self.match_level,
            "four_c_analysis": self.four_c_analysis.to_dict(),
            "preference_gap": self.preference_gap.to_dict(),
            "consumer_profile": self.consumer_profile.to_dict(),
            "optimization_suggestions": self.optimization_suggestions
        }


class PreferenceAnalyzer:
    """
    消费者偏好分析器
    基于4C理论进行偏好匹配分析
    """

    # 权重配置
    WEIGHTS = {
        "function": 0.30,
        "emotion": 0.25,
        "culture": 0.20,
        "price": 0.25
    }

    # 正面情感关键词
    POSITIVE_KEYWORDS = [
        "好", "棒", "满意", "推荐", "不错", "喜欢", "优质", "实惠",
        "划算", "新鲜", "正宗", "方便", "快", "值得", "惊喜"
    ]

    # 负面情感关键词
    NEGATIVE_KEYWORDS = [
        "差", "坏", "失望", "退货", "垃圾", "不值", "假", "骗",
        "慢", "贵", "难吃", "过期", "破损", "不好"
    ]

    # 功能需求关键词
    FUNCTION_KEYWORDS = {
        "健康": ["健康", "养生", "营养", "天然", "有机"],
        "便携": ["便携", "小包装", "随身", "方便携带"],
        "品质": ["品质", "高档", "精致", "优质"],
        "价格": ["便宜", "实惠", "性价比", "划算"],
        "礼品": ["送礼", "礼品", "礼盒", "包装精美"]
    }

    def __init__(self, config: Dict = None):
        self.config = config or {}

    def analyze(self, product_data: Dict) -> PreferenceResult:
        """
        执行偏好分析

        :param product_data: 产品数据（可以是原始数据或ProcessedData）
        :return: 偏好分析结果
        """
        # 提取核心数据
        product = product_data.get("product", product_data)
        reviews = product.get("reviews", [])
        price = self._safe_float(product.get("price", 0))
        category = product.get("category", "")
        description = product.get("description", "")
        competitors = product.get("competitors", [])

        # 4C分析
        four_c = self._analyze_four_c(product, reviews, price, category, competitors)

        # 计算匹配度
        match_score = self._calculate_match_score(four_c)
        match_level = self._get_match_level(match_score)

        # 识别偏好差距
        preference_gap = self._identify_preference_gap(product, reviews, four_c)

        # 构建消费者画像
        consumer_profile = self._build_consumer_profile(reviews, category, price)

        # 生成优化建议
        suggestions = self._generate_suggestions(four_c, preference_gap)

        return PreferenceResult(
            overall_match_score=match_score,
            match_level=match_level,
            four_c_analysis=four_c,
            preference_gap=preference_gap,
            consumer_profile=consumer_profile,
            optimization_suggestions=suggestions
        )

    def _safe_float(self, value) -> float:
        """安全转换为浮点数"""
        try:
            return float(value) if value is not None else 0.0
        except (ValueError, TypeError):
            return 0.0

    def _analyze_four_c(self, product: Dict, reviews: List, price: float,
                        category: str, competitors: List) -> FourCAnalysis:
        """4C维度分析"""
        return FourCAnalysis(
            consumer=self._analyze_consumer(product, reviews, category),
            cost=self._analyze_cost(product, reviews, price, competitors),
            convenience=self._analyze_convenience(product, reviews),
            communication=self._analyze_communication(product, reviews)
        )

    def _analyze_consumer(self, product: Dict, reviews: List, category: str) -> Dict:
        """分析消费者维度"""
        # 目标人群识别
        target_audience = self._identify_target_audience(product, reviews, category)

        # 购买动机分析
        motivations = self._analyze_purchase_motivation(reviews, category)

        # 计算分数
        score = 70  # 基础分

        if target_audience:
            score += 5
        if motivations:
            score += min(len(motivations) * 3, 15)

        # 评论情感影响
        sentiment = self._analyze_sentiment(reviews)
        score += int(sentiment["positive_ratio"] * 0.1)

        score = min(score, 100)

        return {
            "score": score,
            "target_audience": target_audience,
            "purchase_motivation": motivations,
            "insights": self._generate_consumer_insights(target_audience, motivations, sentiment)
        }

    def _analyze_cost(self, product: Dict, reviews: List, price: float,
                      competitors: List) -> Dict:
        """分析成本维度"""
        # 价格敏感度
        price_sensitivity = self._analyze_price_sensitivity(reviews, price, competitors)

        # 性价比感知
        value_perception = self._analyze_value_perception(reviews, price, competitors)

        # 计算分数
        score = 70

        # 价格竞争力
        if competitors:
            avg_competitor_price = self._get_average_competitor_price(competitors)
            if avg_competitor_price > 0:
                price_ratio = price / avg_competitor_price
                if price_ratio < 0.9:
                    score += 10
                elif price_ratio < 1.1:
                    score += 5
                elif price_ratio > 1.3:
                    score -= 10

        # 性价比评价影响
        if value_perception == "高":
            score += 10
        elif value_perception == "中":
            score += 5
        elif value_perception == "低":
            score -= 10

        score = max(0, min(score, 100))

        return {
            "score": score,
            "price_sensitivity": price_sensitivity,
            "value_perception": value_perception,
            "price_competitiveness": self._get_price_competitiveness(price, competitors),
            "insights": self._generate_cost_insights(price_sensitivity, value_perception, price, competitors)
        }

    def _analyze_convenience(self, product: Dict, reviews: List) -> Dict:
        """分析便利性维度"""
        score = 65  # 基础分

        # 分析评论中的便利性相关关键词
        convenience_keywords = ["方便", "快", "便捷", "省事", "简单", "容易"]
        inconvenience_keywords = ["麻烦", "慢", "不方便", "复杂", "难"]

        convenience_mentions = 0
        inconvenience_mentions = 0

        for review in reviews:
            content = review.get("content", "") or review.get("text", "")
            for kw in convenience_keywords:
                if kw in content:
                    convenience_mentions += 1
            for kw in inconvenience_keywords:
                if kw in content:
                    inconvenience_mentions += 1

        # 调整分数
        score += min(convenience_mentions * 2, 15)
        score -= min(inconvenience_mentions * 3, 20)
        score = max(0, min(score, 100))

        return {
            "score": score,
            "channel_accessibility": "中等" if score >= 60 else "较低",
            "logistics_experience": "较好" if score >= 70 else "一般",
            "insights": "便利性评价" + ("较好" if score >= 70 else "有提升空间")
        }

    def _analyze_communication(self, product: Dict, reviews: List) -> Dict:
        """分析沟通维度"""
        score = 65  # 基础分

        # 品牌认知度评估
        brand_name = product.get("manufacturer", {}).get("name", "")
        brand_awareness = "一般"
        if brand_name:
            brand_mentions = sum(1 for r in reviews
                               if brand_name in (r.get("content", "") or r.get("text", "")))
            if brand_mentions > len(reviews) * 0.3:
                brand_awareness = "较高"
                score += 10
            elif brand_mentions > len(reviews) * 0.1:
                brand_awareness = "中等"
                score += 5

        # 口碑分析
        sentiment = self._analyze_sentiment(reviews)
        word_of_mouth = "正面为主" if sentiment["positive_ratio"] > 60 else "中性偏正" if sentiment["positive_ratio"] > 40 else "混合"

        score += int((sentiment["positive_ratio"] - 50) * 0.2)
        score = max(0, min(score, 100))

        return {
            "score": score,
            "brand_awareness": brand_awareness,
            "word_of_mouth": word_of_mouth,
            "insights": f"品牌认知度{brand_awareness}，口碑{word_of_mouth}"
        }

    def _identify_target_audience(self, product: Dict, reviews: List, category: str) -> str:
        """识别目标人群"""
        audiences = []

        # 基于产品类别推断
        category_audiences = {
            "农产品": ["健康养生人群", "家庭主妇", "中老年消费者"],
            "农产品-深加工": ["健康养生人群", "上班族", "礼品购买者"],
            "农产品-生鲜": ["家庭消费者", "注重品质人群"],
            "食品": ["大众消费者", "休闲零食爱好者"],
            "保健品": ["中老年消费者", "健康养生人群"]
        }

        for key, audience_list in category_audiences.items():
            if key in category:
                audiences.extend(audience_list)
                break

        if not audiences:
            audiences = ["大众消费者"]

        # 基于评论内容补充
        review_text = " ".join([r.get("content", "") or r.get("text", "") for r in reviews[:50]])

        if "送礼" in review_text or "礼品" in review_text:
            if "礼品购买者" not in audiences:
                audiences.append("礼品购买者")
        if "孩子" in review_text or "宝宝" in review_text:
            if "年轻父母" not in audiences:
                audiences.append("年轻父母")
        if "老人" in review_text or "父母" in review_text:
            if "中年消费者" not in audiences:
                audiences.append("中年消费者")

        return "、".join(audiences[:3]) if audiences else "大众消费者"

    def _analyze_purchase_motivation(self, reviews: List, category: str) -> List[str]:
        """分析购买动机"""
        motivations = []

        review_text = " ".join([r.get("content", "") or r.get("text", "") for r in reviews[:100]])

        motivation_patterns = {
            "健康需求": ["健康", "养生", "营养", "身体好"],
            "口味偏好": ["好吃", "味道", "口感", "香"],
            "送礼需求": ["送礼", "礼品", "礼物", "送人"],
            "性价比": ["便宜", "实惠", "划算", "性价比"],
            "品质追求": ["品质", "高档", "正宗", "地道"],
            "便利需求": ["方便", "快捷", "省事"],
            "尝试新鲜": ["尝试", "新鲜", "第一次", "好奇"],
            "复购习惯": ["回购", "第二次", "一直买", "老客户"]
        }

        for motivation, keywords in motivation_patterns.items():
            if any(kw in review_text for kw in keywords):
                motivations.append(motivation)

        return motivations[:5] if motivations else ["基础消费需求"]

    def _analyze_sentiment(self, reviews: List) -> Dict:
        """分析评论情感"""
        if not reviews:
            return {"positive_ratio": 50, "negative_ratio": 0, "neutral_ratio": 50}

        positive = 0
        negative = 0
        neutral = 0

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
            else:
                neutral += 1

        total = positive + negative + neutral
        if total == 0:
            return {"positive_ratio": 50, "negative_ratio": 0, "neutral_ratio": 50}

        return {
            "positive_ratio": round(positive / total * 100, 2),
            "negative_ratio": round(negative / total * 100, 2),
            "neutral_ratio": round(neutral / total * 100, 2)
        }

    def _analyze_price_sensitivity(self, reviews: List, price: float, competitors: List) -> str:
        """分析价格敏感度"""
        review_text = " ".join([r.get("content", "") or r.get("text", "") for r in reviews])

        price_positive = sum(1 for kw in ["便宜", "实惠", "划算", "性价比高", "物超所值"] if kw in review_text)
        price_negative = sum(1 for kw in ["贵", "太贵", "不值", "价格高", "有点贵"] if kw in review_text)

        if price_positive > price_negative * 2:
            return "较低"
        elif price_negative > price_positive * 2:
            return "较高"
        else:
            return "中等"

    def _analyze_value_perception(self, reviews: List, price: float, competitors: List) -> str:
        """分析性价比感知"""
        review_text = " ".join([r.get("content", "") or r.get("text", "") for r in reviews])

        value_keywords = {
            "高": ["物超所值", "性价比高", "很值", "值得", "太划算"],
            "中": ["还可以", "一般", "还行", "凑合"],
            "低": ["不值", "太贵", "不值这个价", "性价比低"]
        }

        high_count = sum(1 for kw in value_keywords["高"] if kw in review_text)
        low_count = sum(1 for kw in value_keywords["低"] if kw in review_text)

        if high_count > low_count * 2:
            return "高"
        elif low_count > high_count * 2:
            return "低"
        else:
            return "中"

    def _get_average_competitor_price(self, competitors: List) -> float:
        """获取竞品平均价格"""
        if not competitors:
            return 0

        prices = []
        for comp in competitors:
            try:
                price = float(comp.get("price", 0) or 0)
                if price > 0:
                    prices.append(price)
            except (ValueError, TypeError):
                continue

        return sum(prices) / len(prices) if prices else 0

    def _get_price_competitiveness(self, price: float, competitors: List) -> str:
        """获取价格竞争力描述"""
        if not competitors:
            return "无竞品数据"

        avg_price = self._get_average_competitor_price(competitors)
        if avg_price == 0:
            return "无法比较"

        ratio = price / avg_price
        if ratio < 0.9:
            return "价格优势明显"
        elif ratio < 1.1:
            return "价格相当"
        elif ratio < 1.3:
            return "价格略高"
        else:
            return "价格偏高"

    def _generate_consumer_insights(self, target_audience: str,
                                     motivations: List, sentiment: Dict) -> str:
        """生成消费者洞察"""
        insights = []

        if target_audience:
            insights.append(f"目标人群为{target_audience}")

        if motivations:
            insights.append(f"主要购买动机：{', '.join(motivations[:3])}")

        if sentiment["positive_ratio"] > 70:
            insights.append("消费者满意度较高")
        elif sentiment["positive_ratio"] < 50:
            insights.append("消费者满意度有提升空间")

        return "；".join(insights) if insights else "需更多数据进行深度分析"

    def _generate_cost_insights(self, price_sensitivity: str,
                                value_perception: str, price: float,
                                competitors: List) -> str:
        """生成成本洞察"""
        insights = []

        insights.append(f"价格敏感度{price_sensitivity}")
        insights.append(f"性价比感知{value_perception}")

        if competitors:
            competitiveness = self._get_price_competitiveness(price, competitors)
            insights.append(f"竞品对比{competitiveness}")

        return "；".join(insights)

    def _calculate_match_score(self, four_c: FourCAnalysis) -> int:
        """计算偏好匹配度总分"""
        # 各维度权重
        weights = {
            "consumer": 0.30,
            "cost": 0.25,
            "convenience": 0.25,
            "communication": 0.20
        }

        total_score = 0
        for dimension, weight in weights.items():
            score = getattr(four_c, dimension, {}).get("score", 70)
            total_score += score * weight

        return int(total_score)

    def _get_match_level(self, score: int) -> str:
        """获取匹配等级"""
        if score >= 80:
            return "高度匹配"
        elif score >= 60:
            return "较好匹配"
        elif score >= 40:
            return "一般匹配"
        else:
            return "低匹配"

    def _identify_preference_gap(self, product: Dict, reviews: List,
                                 four_c: FourCAnalysis) -> PreferenceGap:
        """识别偏好差距"""
        function_gap = []
        emotion_gap = []
        culture_gap = []
        price_gap = []

        review_text = " ".join([r.get("content", "") or r.get("text", "") for r in reviews])

        # 功能差距分析
        function_issues = {
            "便携性不足": ["不方便携带", "太大", "包装太大", "不好带"],
            "口味需改进": ["不好吃", "味道一般", "口味不佳"],
            "品质不稳定": ["质量不稳定", "有时好有时坏", "品质参差不齐"]
        }

        for issue, keywords in function_issues.items():
            if any(kw in review_text for kw in keywords):
                function_gap.append(issue)

        # 情感差距分析
        emotion_issues = {
            "品牌故事薄弱": ["没听过", "不知道这个牌子", "第一次听说"],
            "情感连接不足": ["没什么特别", "普通", "一般般"]
        }

        for issue, keywords in emotion_issues.items():
            if any(kw in review_text for kw in keywords):
                emotion_gap.append(issue)

        # 价格差距分析
        if four_c.cost.get("price_sensitivity") == "较高":
            price_gap.append("价格接受度偏低")

        if four_c.cost.get("value_perception") == "低":
            price_gap.append("性价比感知不足")

        return PreferenceGap(
            function_gap=function_gap,
            emotion_gap=emotion_gap,
            culture_gap=culture_gap,
            price_gap=price_gap
        )

    def _build_consumer_profile(self, reviews: List, category: str, price: float) -> ConsumerProfile:
        """构建消费者画像"""
        # 人口统计特征
        if price < 30:
            demographics = "全年龄段，中低收入为主"
        elif price < 100:
            demographics = "25-50岁，中等收入群体"
        else:
            demographics = "30-50岁，中高收入群体"

        if "农产品" in category:
            demographics += "，一二三线城市均有分布"

        # 消费行为特征
        behaviors = "注重产品品质"
        if reviews:
            sentiment = self._analyze_sentiment(reviews)
            if sentiment["positive_ratio"] > 70:
                behaviors += "，忠诚度较高"
            else:
                behaviors += "，对品质有一定要求"

        # 心理特征
        psychographics = "追求性价比" if price < 50 else "注重品质生活"
        if "健康" in category or "养生" in category:
            psychographics += "，关注健康养生"

        # 媒介接触习惯
        media_habits = "微信、抖音、淘宝/京东"

        return ConsumerProfile(
            demographics=demographics,
            behaviors=behaviors,
            psychographics=psychographics,
            media_habits=media_habits
        )

    def _generate_suggestions(self, four_c: FourCAnalysis, gap: PreferenceGap) -> List[str]:
        """生成优化建议"""
        suggestions = []

        # 基于4C分析的建议
        if four_c.consumer.get("score", 0) < 70:
            suggestions.append("深入了解目标消费者需求，优化产品定位")

        if four_c.cost.get("score", 0) < 70:
            price_sensitivity = four_c.cost.get("price_sensitivity", "中等")
            if price_sensitivity == "较高":
                suggestions.append("考虑优化定价策略或增加产品价值感")
            else:
                suggestions.append("强化产品差异化优势，提升性价比感知")

        if four_c.convenience.get("score", 0) < 70:
            suggestions.append("优化购买渠道和物流体验")

        if four_c.communication.get("score", 0) < 70:
            suggestions.append("加强品牌宣传和口碑营销")

        # 基于偏好差距的建议
        for issue in gap.function_gap:
            suggestions.append(f"解决{issue}问题，提升产品功能体验")

        for issue in gap.emotion_gap:
            suggestions.append(f"改善{issue}，增强情感连接")

        for issue in gap.price_gap:
            suggestions.append(f"应对{issue}，优化价格策略")

        # 去重并限制数量
        suggestions = list(dict.fromkeys(suggestions))
        return suggestions[:5] if suggestions else ["产品与消费者偏好匹配度良好，建议保持现有策略"]


# 命令行接口
if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="消费者偏好适配分析")
    parser.add_argument("--input", "-i", required=True, help="输入文件路径(JSON)")
    parser.add_argument("--output", "-o", default="output/preference_result.json", help="输出文件路径")

    args = parser.parse_args()

    # 加载数据
    with open(args.input, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # 执行分析
    analyzer = PreferenceAnalyzer()
    result = analyzer.analyze(data)

    # 保存结果
    output_dir = os.path.dirname(args.output)
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)

    with open(args.output, 'w', encoding='utf-8') as f:
        json.dump(result.to_dict(), f, ensure_ascii=False, indent=2)

    print(f"偏好匹配度: {result.overall_match_score}分 ({result.match_level})")
    print(f"结果已保存至: {args.output}")