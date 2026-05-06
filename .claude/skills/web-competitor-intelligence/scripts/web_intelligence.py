"""
互联网竞品情报模块
搜索电商平台竞品信息、市场定价、行业趋势
"""
import json
import os
import random
from datetime import datetime
from dataclasses import dataclass, field, asdict
from typing import Dict, List, Any, Optional


@dataclass
class ProductInfo:
    """产品信息"""
    name: str = ""
    platform: str = ""
    price: float = 0.0
    original_price: float = 0.0
    sales: int = 0
    rating: float = 0.0
    reviews: int = 0
    shop: str = ""

    def to_dict(self) -> Dict:
        return asdict(self)


@dataclass
class PriceAnalysis:
    """价格分析"""
    min_price: float = 0.0
    max_price: float = 0.0
    avg_price: float = 0.0
    price_distribution: Dict[str, str] = field(default_factory=dict)

    def to_dict(self) -> Dict:
        return asdict(self)


@dataclass
class ReviewAnalysis:
    """评价分析"""
    positive_keywords: List[str] = field(default_factory=list)
    negative_keywords: List[str] = field(default_factory=list)
    sentiment: Dict[str, int] = field(default_factory=dict)

    def to_dict(self) -> Dict:
        return asdict(self)


@dataclass
class MarketTrends:
    """市场趋势"""
    hot_products: List[str] = field(default_factory=list)
    new_trends: List[str] = field(default_factory=list)
    seasonal_features: str = ""

    def to_dict(self) -> Dict:
        return asdict(self)


@dataclass
class Insights:
    """情报洞察"""
    competition_level: str = ""
    pricing_suggestion: str = ""
    differentiation_opportunities: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict:
        return asdict(self)


@dataclass
class WebIntelligenceResult:
    """竞品情报结果"""
    search_keyword: str = ""
    search_platforms: List[str] = field(default_factory=list)
    search_time: str = ""
    total_results: int = 0
    products: List[ProductInfo] = field(default_factory=list)
    price_analysis: PriceAnalysis = field(default_factory=PriceAnalysis)
    review_analysis: ReviewAnalysis = field(default_factory=ReviewAnalysis)
    market_trends: MarketTrends = field(default_factory=MarketTrends)
    insights: Insights = field(default_factory=Insights)
    data_source: str = "模拟分析"

    def to_dict(self) -> Dict:
        return {
            "search_keyword": self.search_keyword,
            "search_platforms": self.search_platforms,
            "search_time": self.search_time,
            "total_results": self.total_results,
            "products": [p.to_dict() for p in self.products],
            "price_analysis": self.price_analysis.to_dict(),
            "review_analysis": self.review_analysis.to_dict(),
            "market_trends": self.market_trends.to_dict(),
            "insights": self.insights.to_dict(),
            "data_source": self.data_source
        }


class WebCompetitorIntelligence:
    """
    互联网竞品情报分析器
    搜索电商平台竞品信息和市场趋势
    """

    # 搜索模板
    SEARCH_TEMPLATES = {
        "taobao": "{product} 淘宝 价格 销量",
        "jd": "{product} 京东 自营",
        "pdd": "{product} 拼多多 优惠",
        "trend": "{category} 行业趋势 2026"
    }

    # 平台列表
    PLATFORMS = ["淘宝", "京东", "拼多多"]

    # 正面关键词
    POSITIVE_KEYWORDS = [
        "正宗", "好吃", "实惠", "新鲜", "包装好", "物流快",
        "性价比高", "品质好", "回购", "推荐"
    ]

    # 负面关键词
    NEGATIVE_KEYWORDS = [
        "分量少", "物流慢", "不新鲜", "口感差", "包装破损",
        "不值", "差评", "退货"
    ]

    # 类别趋势映射
    CATEGORY_TRENDS = {
        "农产品": {
            "hot": ["产地直供", "有机认证", "绿色食品"],
            "new": ["溯源系统", "预售模式", "定制包装"],
            "seasonal": "节假日和季节性需求明显"
        },
        "农产品-深加工": {
            "hot": ["即食方便", "小包装", "礼盒装"],
            "new": ["无添加", "低糖低脂", "功能性"],
            "seasonal": "冬季销量高于夏季"
        },
        "食品": {
            "hot": ["健康零食", "低卡", "无添加"],
            "new": ["新口味", "跨界联名", "限定款"],
            "seasonal": "节假日礼盒需求旺盛"
        }
    }

    def __init__(self, config: Dict = None):
        self.config = config or {}

    def search(self, keyword: str, platforms: List[str] = None,
               category: str = "", max_results: int = 10) -> WebIntelligenceResult:
        """
        执行竞品情报搜索

        :param keyword: 搜索关键词
        :param platforms: 搜索平台列表
        :param category: 产品类别
        :param max_results: 最大结果数量
        :return: 情报结果
        """
        if platforms is None:
            platforms = self.PLATFORMS

        result = WebIntelligenceResult(
            search_keyword=keyword,
            search_platforms=platforms,
            search_time=datetime.now().isoformat(),
            data_source="模拟分析"
        )

        # 模拟搜索（实际应用中可接入真实API）
        result = self._simulate_search(keyword, platforms, category, max_results)

        return result

    def _simulate_search(self, keyword: str, platforms: List[str],
                         category: str, max_results: int) -> WebIntelligenceResult:
        """模拟搜索分析"""
        result = WebIntelligenceResult(
            search_keyword=keyword,
            search_platforms=platforms,
            search_time=datetime.now().isoformat(),
            data_source="模拟分析"
        )

        # 生成产品列表
        result.products = self._generate_products(keyword, platforms, max_results)
        result.total_results = len(result.products) * random.randint(10, 50)

        # 价格分析
        result.price_analysis = self._analyze_prices(result.products)

        # 评价分析
        result.review_analysis = self._analyze_reviews(category)

        # 市场趋势
        result.market_trends = self._analyze_trends(keyword, category)

        # 情报洞察
        result.insights = self._generate_insights(result)

        return result

    def _generate_products(self, keyword: str, platforms: List[str],
                          count: int) -> List[ProductInfo]:
        """生成产品列表"""
        products = []

        # 价格基础
        base_price = 30 + len(keyword) * 5

        shop_names = {
            "淘宝": ["旗舰店", "专卖店", "官方店", "特产店"],
            "京东": ["自营旗舰店", "自营店", "旗舰店", "专营店"],
            "拼多多": ["官方旗舰店", "品牌店", "直营店", "特产馆"]
        }

        for i in range(count):
            platform = platforms[i % len(platforms)]
            shop_suffix = random.choice(shop_names.get(platform, ["店"]))

            # 价格波动
            price = base_price + random.uniform(-10, 20)
            original_price = price * random.uniform(1.1, 1.5)

            product = ProductInfo(
                name=f"{keyword} {random.choice(['特级', '精选', '优质', '传统'])} {random.choice(['500g', '250g', '礼盒装', '家庭装'])}",
                platform=platform,
                price=round(price, 2),
                original_price=round(original_price, 2),
                sales=random.randint(100, 50000),
                rating=round(random.uniform(4.5, 5.0), 1),
                reviews=random.randint(50, 10000),
                shop=f"{keyword[:2]}{random.choice(['食', '特', '优', '农'])}{shop_suffix}"
            )
            products.append(product)

        # 按销量排序
        products.sort(key=lambda x: x.sales, reverse=True)
        return products

    def _analyze_prices(self, products: List[ProductInfo]) -> PriceAnalysis:
        """分析价格"""
        if not products:
            return PriceAnalysis()

        prices = [p.price for p in products]
        min_price = min(prices)
        max_price = max(prices)
        avg_price = sum(prices) / len(prices)

        # 价格分布
        ranges = [
            (0, min_price + 10, "低价区"),
            (min_price + 10, avg_price + 10, "中价区"),
            (avg_price + 10, max_price + 20, "高价区")
        ]

        distribution = {}
        for low, high, name in ranges:
            count = sum(1 for p in prices if low <= p < high)
            pct = round(count / len(prices) * 100)
            distribution[f"{low:.0f}-{high:.0f}元"] = f"{pct}%"

        return PriceAnalysis(
            min_price=round(min_price, 2),
            max_price=round(max_price, 2),
            avg_price=round(avg_price, 2),
            price_distribution=distribution
        )

    def _analyze_reviews(self, category: str) -> ReviewAnalysis:
        """分析评价"""
        positive = random.sample(self.POSITIVE_KEYWORDS, 4)
        negative = random.sample(self.NEGATIVE_KEYWORDS, 3)

        # 情感分布
        positive_pct = random.randint(65, 80)
        negative_pct = random.randint(8, 18)

        return ReviewAnalysis(
            positive_keywords=positive,
            negative_keywords=negative,
            sentiment={
                "positive": positive_pct,
                "negative": negative_pct,
                "neutral": 100 - positive_pct - negative_pct
            }
        )

    def _analyze_trends(self, keyword: str, category: str) -> MarketTrends:
        """分析市场趋势"""
        trends = MarketTrends()

        # 根据类别获取趋势
        for key, trend_data in self.CATEGORY_TRENDS.items():
            if key in category:
                trends.hot_products = trend_data["hot"][:3]
                trends.new_trends = trend_data["new"][:3]
                trends.seasonal_features = trend_data["seasonal"]
                break

        # 默认趋势
        if not trends.hot_products:
            trends.hot_products = ["热销款", "口碑款", "性价比款"]
            trends.new_trends = ["新品上市", "升级款", "限量款"]
            trends.seasonal_features = "需求相对稳定"

        return trends

    def _generate_insights(self, result: WebIntelligenceResult) -> Insights:
        """生成情报洞察"""
        insights = Insights()

        # 竞争程度
        if result.total_results > 500:
            insights.competition_level = "竞争激烈"
        elif result.total_results > 200:
            insights.competition_level = "竞争中等"
        else:
            insights.competition_level = "竞争较小"

        # 定价建议
        avg = result.price_analysis.avg_price
        insights.pricing_suggestion = f"建议定价{avg * 0.9:.0f}-{avg * 1.1:.0f}元区间"

        # 差异化机会
        opportunities = []
        if result.review_analysis.negative_keywords:
            opportunities.append(f"解决{result.review_analysis.negative_keywords[0]}痛点")
        if result.market_trends.new_trends:
            opportunities.append(f"跟进{result.market_trends.new_trends[0]}趋势")
        opportunities.append("强化差异化卖点")

        insights.differentiation_opportunities = opportunities[:3]

        return insights

    def search_platform(self, keyword: str, platform: str,
                        category: str = "") -> Dict:
        """
        单平台搜索

        :param keyword: 关键词
        :param platform: 平台名称
        :param category: 产品类别
        :return: 搜索结果
        """
        result = self.search(keyword, [platform], category, max_results=5)

        return {
            "platform": platform,
            "keyword": keyword,
            "products": [p.to_dict() for p in result.products],
            "price_range": {
                "min": result.price_analysis.min_price,
                "max": result.price_analysis.max_price,
                "avg": result.price_analysis.avg_price
            }
        }

    def compare_platforms(self, keyword: str, category: str = "") -> Dict:
        """
        多平台对比

        :param keyword: 关键词
        :param category: 产品类别
        :return: 对比结果
        """
        comparison = {
            "keyword": keyword,
            "platforms": {},
            "summary": {}
        }

        all_prices = []

        for platform in self.PLATFORMS:
            result = self.search_platform(keyword, platform, category)
            comparison["platforms"][platform] = result
            all_prices.append(result["price_range"]["avg"])

        # 汇总
        comparison["summary"] = {
            "lowest_platform": min(comparison["platforms"].items(),
                                   key=lambda x: x[1]["price_range"]["avg"])[0],
            "highest_platform": max(comparison["platforms"].items(),
                                    key=lambda x: x[1]["price_range"]["avg"])[0],
            "avg_price_all_platforms": round(sum(all_prices) / len(all_prices), 2)
        }

        return comparison

    def analyze_market_trend(self, category: str) -> Dict:
        """
        分析市场趋势

        :param category: 产品类别
        :return: 趋势分析结果
        """
        trends = self.CATEGORY_TRENDS.get(category, self.CATEGORY_TRENDS.get("农产品", {}))

        return {
            "category": category,
            "analysis_time": datetime.now().isoformat(),
            "hot_products": trends.get("hot", ["热门产品"]),
            "new_trends": trends.get("new", ["新趋势"]),
            "seasonal_features": trends.get("seasonal", "季节性特征明显"),
            "recommendations": [
                f"关注{trends.get('hot', ['热门'])[0]}类产品",
                f"可考虑{trends.get('new', ['新品'])[0]}方向",
                "定期监控市场变化"
            ]
        }


# 命令行接口
if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="互联网竞品情报分析")
    parser.add_argument("--keyword", "-k", required=True, help="搜索关键词")
    parser.add_argument("--platform", "-p", default="all", help="搜索平台(taobao/jd/pdd/all)")
    parser.add_argument("--category", "-c", default="", help="产品类别")
    parser.add_argument("--output", "-o", default="output/web_intelligence.json", help="输出文件路径")

    args = parser.parse_args()

    # 确定平台
    platform_map = {
        "taobao": ["淘宝"],
        "jd": ["京东"],
        "pdd": ["拼多多"],
        "all": ["淘宝", "京东", "拼多多"]
    }
    platforms = platform_map.get(args.platform.lower(), ["淘宝", "京东", "拼多多"])

    # 执行搜索
    intelligence = WebCompetitorIntelligence()
    result = intelligence.search(args.keyword, platforms, args.category)

    # 保存结果
    output_dir = os.path.dirname(args.output)
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)

    with open(args.output, 'w', encoding='utf-8') as f:
        json.dump(result.to_dict(), f, ensure_ascii=False, indent=2)

    print(f"关键词: {args.keyword}")
    print(f"平台: {', '.join(platforms)}")
    print(f"产品数量: {len(result.products)}")
    print(f"价格区间: {result.price_analysis.min_price}-{result.price_analysis.max_price}元")
    print(f"平均价格: {result.price_analysis.avg_price}元")
    print(f"结果已保存至: {args.output}")