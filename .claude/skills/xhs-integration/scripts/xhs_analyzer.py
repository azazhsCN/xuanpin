"""
小红书集成模块
搜索产品相关笔记、分析内容趋势、获取消费者洞察
"""
import json
import os
import random
from datetime import datetime
from dataclasses import dataclass, field, asdict
from typing import Dict, List, Any, Optional


@dataclass
class HotNote:
    """热门笔记"""
    title: str = ""
    author: str = ""
    likes: int = 0
    collects: int = 0
    comments: int = 0
    note_type: str = "图文"
    tags: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict:
        return asdict(self)


@dataclass
class SentimentAnalysis:
    """情感分析结果"""
    positive_ratio: float = 0.0
    negative_ratio: float = 0.0
    neutral_ratio: float = 0.0
    top_positive_keywords: List[str] = field(default_factory=list)
    top_negative_keywords: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict:
        return asdict(self)


@dataclass
class ContentTrends:
    """内容趋势"""
    hot_topics: List[str] = field(default_factory=list)
    hot_tags: List[str] = field(default_factory=list)
    preferred_formats: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict:
        return asdict(self)


@dataclass
class CompetitorAccount:
    """竞品账号"""
    name: str = ""
    followers: int = 0
    avg_likes: int = 0
    content_style: str = ""

    def to_dict(self) -> Dict:
        return asdict(self)


@dataclass
class XHSResearchResult:
    """小红书调研结果"""
    search_keyword: str = ""
    search_time: str = ""
    total_notes: int = 0
    hot_notes: List[HotNote] = field(default_factory=list)
    sentiment_analysis: SentimentAnalysis = field(default_factory=SentimentAnalysis)
    pain_points: List[str] = field(default_factory=list)
    content_trends: ContentTrends = field(default_factory=ContentTrends)
    competitor_accounts: List[CompetitorAccount] = field(default_factory=list)
    insights: str = ""
    data_source: str = "模拟分析"

    def to_dict(self) -> Dict:
        return {
            "search_keyword": self.search_keyword,
            "search_time": self.search_time,
            "total_notes": self.total_notes,
            "hot_notes": [n.to_dict() for n in self.hot_notes],
            "sentiment_analysis": self.sentiment_analysis.to_dict(),
            "pain_points": self.pain_points,
            "content_trends": self.content_trends.to_dict(),
            "competitor_accounts": [a.to_dict() for a in self.competitor_accounts],
            "insights": self.insights,
            "data_source": self.data_source
        }


class XHSIntegration:
    """
    小红书集成分析器
    提供笔记搜索、趋势分析、消费者洞察功能
    """

    # 行业关键词映射
    INDUSTRY_KEYWORDS = {
        "农产品": ["农产品", "土特产", "农家", "有机", "绿色食品", "产地直供"],
        "农产品-深加工": ["深加工", "即食", "方便食品", "传统工艺", "手工制作"],
        "食品": ["美食", "零食", "健康食品", "低脂", "无添加"],
        "保健品": ["养生", "保健", "滋补", "营养", "健康"]
    }

    # 正面情感关键词
    POSITIVE_KEYWORDS = [
        "好吃", "正宗", "实惠", "方便", "新鲜", "喜欢", "推荐", "回购",
        "性价比高", "物超所值", "品质好", "包装精美", "物流快"
    ]

    # 负面情感关键词
    NEGATIVE_KEYWORDS = [
        "不好吃", "失望", "不正宗", "贵", "不新鲜", "包装差", "物流慢",
        "分量少", "口感差", "不值", "差评", "退货"
    ]

    # 热门标签模板
    HOT_TAGS_TEMPLATE = {
        "农产品": ["#农家好物", "#产地直供", "#绿色有机", "#助农产品"],
        "食品": ["#健康饮食", "#美食分享", "#低脂零食", "#养生好物"],
        "保健": ["#养生日常", "#健康生活", "#滋补养生", "#营养健康"]
    }

    def __init__(self, config: Dict = None):
        self.config = config or {}
        self.enhanced_mode = self._check_enhanced_mode()

    def _check_enhanced_mode(self) -> bool:
        """检查增强模式是否可用"""
        # 检查 xiaohongshu-skills 是否安装
        try:
            # 这里可以检查实际的增强组件
            # 目前返回 False，使用模拟模式
            return False
        except:
            return False

    def search(self, keyword: str, category: str = "", max_notes: int = 10) -> XHSResearchResult:
        """
        执行小红书搜索分析

        :param keyword: 搜索关键词
        :param category: 产品类别
        :param max_notes: 最大笔记数量
        :return: 调研结果
        """
        result = XHSResearchResult(
            search_keyword=keyword,
            search_time=datetime.now().isoformat(),
            data_source="模拟分析" if not self.enhanced_mode else "真实数据"
        )

        if self.enhanced_mode:
            # 增强模式：使用真实数据
            result = self._enhanced_search(keyword, category, max_notes)
        else:
            # 模拟模式：使用规则引擎生成分析
            result = self._simulate_search(keyword, category, max_notes)

        return result

    def _enhanced_search(self, keyword: str, category: str, max_notes: int) -> XHSResearchResult:
        """增强模式搜索（预留接口）"""
        # 这里可以接入 xiaohongshu-skills 或其他真实数据源
        # 目前返回模拟结果
        return self._simulate_search(keyword, category, max_notes)

    def _simulate_search(self, keyword: str, category: str, max_notes: int) -> XHSResearchResult:
        """模拟搜索分析"""
        result = XHSResearchResult(
            search_keyword=keyword,
            search_time=datetime.now().isoformat(),
            data_source="模拟分析"
        )

        # 模拟笔记数量（基于关键词热度）
        base_count = len(keyword) * 100 + random.randint(500, 2000)
        result.total_notes = base_count

        # 生成热门笔记
        result.hot_notes = self._generate_hot_notes(keyword, category, max_notes)

        # 情感分析
        result.sentiment_analysis = self._analyze_sentiment(keyword, category)

        # 提取痛点
        result.pain_points = self._extract_pain_points(keyword, category)

        # 内容趋势
        result.content_trends = self._analyze_trends(keyword, category)

        # 竞品账号
        result.competitor_accounts = self._find_competitors(keyword, category)

        # 生成洞察
        result.insights = self._generate_insights(result)

        return result

    def _generate_hot_notes(self, keyword: str, category: str, count: int) -> List[HotNote]:
        """生成热门笔记列表"""
        notes = []

        # 笔记标题模板
        title_templates = [
            f"{keyword}真的太赞了！推荐给大家",
            f"发现宝藏{keyword}，回购无数次",
            f"{keyword}测评|选购指南分享",
            f"自用{keyword}分享，不踩雷",
            f"关于{keyword}，你必须知道的事",
            f"{keyword}VS竞品对比实测",
            f"我的{keyword}日常|超实用",
            f"{keyword}避坑指南！"
        ]

        # 作者名模板
        author_templates = [
            "美食达人", "养生小课堂", "好物推荐官", "生活记录者",
            "吃货日记", "健康生活家", "品质控", "种草达人"
        ]

        for i in range(min(count, len(title_templates))):
            note = HotNote(
                title=title_templates[i].format(keyword=keyword),
                author=random.choice(author_templates) + chr(0x4e00 + random.randint(0, 100)),
                likes=random.randint(1000, 10000),
                collects=random.randint(200, 3000),
                comments=random.randint(50, 500),
                note_type=random.choice(["图文", "图文", "视频"]),  # 图文更常见
                tags=self._generate_tags(category)
            )
            notes.append(note)

        # 按点赞数排序
        notes.sort(key=lambda x: x.likes, reverse=True)
        return notes

    def _generate_tags(self, category: str) -> List[str]:
        """生成标签"""
        tags = []

        # 根据类别选择标签
        for key, tag_list in self.HOT_TAGS_TEMPLATE.items():
            if key in category:
                tags.extend(random.sample(tag_list, min(3, len(tag_list))))
                break

        # 添加通用标签
        general_tags = ["#好物推荐", "#种草", "#分享"]
        tags.extend(random.sample(general_tags, 2))

        return list(set(tags))[:5]

    def _analyze_sentiment(self, keyword: str, category: str) -> SentimentAnalysis:
        """情感分析"""
        # 基于类别的情感分布
        base_positive = {
            "农产品": 75,
            "农产品-深加工": 70,
            "食品": 72,
            "保健品": 68
        }

        positive_base = base_positive.get(category, 70)
        positive_ratio = positive_base + random.uniform(-5, 5)
        negative_ratio = 100 - positive_ratio - random.uniform(10, 15)

        return SentimentAnalysis(
            positive_ratio=round(positive_ratio, 1),
            negative_ratio=round(negative_ratio, 1),
            neutral_ratio=round(100 - positive_ratio - negative_ratio, 1),
            top_positive_keywords=random.sample(self.POSITIVE_KEYWORDS, 4),
            top_negative_keywords=random.sample(self.NEGATIVE_KEYWORDS, 3)
        )

    def _extract_pain_points(self, keyword: str, category: str) -> List[str]:
        """提取痛点"""
        # 通用痛点
        general_pain_points = [
            "包装不够精美",
            "物流速度有待提升",
            "价格偏高",
            "分量感觉偏少",
            "口感一般",
            "品质不稳定"
        ]

        # 类别特定痛点
        category_pain_points = {
            "农产品": ["新鲜度问题", "产地不明确"],
            "农产品-深加工": ["添加剂问题", "保质期短"],
            "食品": ["热量偏高", "口感差异"],
            "保健品": ["效果不明显", "成分不透明"]
        }

        pain_points = []
        for key, points in category_pain_points.items():
            if key in category:
                pain_points.extend(points[:1])
                break

        # 添加通用痛点
        pain_points.extend(random.sample(general_pain_points, 2))
        return pain_points[:4]

    def _analyze_trends(self, keyword: str, category: str) -> ContentTrends:
        """分析内容趋势"""
        # 热门选题
        topics = {
            "农产品": ["产地溯源", "有机健康", "农家生活"],
            "食品": ["健康饮食", "低脂低卡", "方便速食"],
            "保健": ["养生日常", "滋补调理", "健康管理"]
        }

        hot_topics = ["养生", "健康", "方便"]
        for key, topic_list in topics.items():
            if key in category:
                hot_topics = topic_list
                break

        # 内容形式偏好
        formats = ["图文65%", "视频35%"]

        return ContentTrends(
            hot_topics=hot_topics,
            hot_tags=self._generate_tags(category),
            preferred_formats=formats
        )

    def _find_competitors(self, keyword: str, category: str) -> List[CompetitorAccount]:
        """发现竞品账号"""
        competitors = []

        # 模拟竞品账号
        competitor_templates = [
            CompetitorAccount(
                name=f"{keyword}官方旗舰店",
                followers=random.randint(50000, 200000),
                avg_likes=random.randint(2000, 5000),
                content_style="产品展示+用户测评"
            ),
            CompetitorAccount(
                name=f"XX{keyword}品牌店",
                followers=random.randint(20000, 80000),
                avg_likes=random.randint(1000, 3000),
                content_style="科普内容+产品推荐"
            ),
            CompetitorAccount(
                name=f"{keyword}源产地直供",
                followers=random.randint(10000, 50000),
                avg_likes=random.randint(500, 2000),
                content_style="产地直播+溯源故事"
            )
        ]

        competitors.extend(competitor_templates[:2])
        return competitors

    def _generate_insights(self, result: XHSResearchResult) -> str:
        """生成洞察总结"""
        insights = []

        # 基于情感分析
        sentiment = result.sentiment_analysis
        if sentiment.positive_ratio > 70:
            insights.append(f"消费者对{result.search_keyword}整体评价较好")
        elif sentiment.positive_ratio < 60:
            insights.append(f"消费者对{result.search_keyword}存在一定不满")

        # 基于痛点
        if result.pain_points:
            pain_str = "、".join(result.pain_points[:2])
            insights.append(f"主要痛点集中在：{pain_str}")

        # 基于内容趋势
        if result.content_trends.hot_topics:
            topics_str = "、".join(result.content_trends.hot_topics[:2])
            insights.append(f"热门内容方向：{topics_str}")

        # 建议
        insights.append("建议关注消费者痛点，优化产品体验")

        return "。".join(insights) + "。"

    def analyze_product_reviews(self, product_name: str, category: str = "") -> Dict:
        """
        分析产品在小红书上的用户评价

        :param product_name: 产品名称
        :param category: 产品类别
        :return: 评价分析结果
        """
        result = self.search(product_name, category, max_notes=15)

        return {
            "product_name": product_name,
            "total_mentions": result.total_notes,
            "sentiment": result.sentiment_analysis.to_dict(),
            "pain_points": result.pain_points,
            "positive_aspects": result.sentiment_analysis.top_positive_keywords,
            "improvement_suggestions": self._generate_improvement_suggestions(result),
            "data_source": result.data_source
        }

    def _generate_improvement_suggestions(self, result: XHSResearchResult) -> List[str]:
        """生成改进建议"""
        suggestions = []

        for pain in result.pain_points:
            if "包装" in pain:
                suggestions.append("优化包装设计，提升视觉吸引力")
            elif "物流" in pain:
                suggestions.append("优化物流配送，提升时效性")
            elif "价格" in pain or "贵" in pain:
                suggestions.append("优化定价策略，提升性价比感知")
            elif "分量" in pain:
                suggestions.append("考虑提供多种规格选择")
            elif "口感" in pain or "品质" in pain:
                suggestions.append("加强品质管控，确保口感一致性")
            else:
                suggestions.append(f"关注并改进：{pain}")

        return suggestions[:4]

    def check_availability(self) -> Dict:
        """检查增强功能可用性"""
        return {
            "xhs_integration_available": True,
            "enhanced_mode": self.enhanced_mode,
            "data_source": "模拟分析" if not self.enhanced_mode else "真实数据",
            "features": {
                "keyword_search": True,
                "sentiment_analysis": True,
                "trend_analysis": True,
                "competitor_tracking": True
            }
        }


# 命令行接口
if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="小红书调研分析")
    parser.add_argument("--keyword", "-k", required=True, help="搜索关键词")
    parser.add_argument("--category", "-c", default="", help="产品类别")
    parser.add_argument("--output", "-o", default="output/xhs_result.json", help="输出文件路径")
    parser.add_argument("--max-notes", "-m", type=int, default=10, help="最大笔记数量")

    args = parser.parse_args()

    # 执行搜索
    xhs = XHSIntegration()
    result = xhs.search(args.keyword, args.category, args.max_notes)

    # 保存结果
    output_dir = os.path.dirname(args.output)
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)

    with open(args.output, 'w', encoding='utf-8') as f:
        json.dump(result.to_dict(), f, ensure_ascii=False, indent=2)

    print(f"关键词: {args.keyword}")
    print(f"笔记数量: {result.total_notes}")
    print(f"正面评价比例: {result.sentiment_analysis.positive_ratio}%")
    print(f"数据来源: {result.data_source}")
    print(f"结果已保存至: {args.output}")