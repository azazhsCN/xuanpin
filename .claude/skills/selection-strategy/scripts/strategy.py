"""
选品策略生成器
基于负面因素分析和消费者偏好分析生成选品决策建议
"""
import json
import os
from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, Any, List, Optional


@dataclass
class OptimizationSuggestion:
    """优化建议"""
    priority: str  # 高/中/低
    issue: str
    suggestion: str
    expected_impact: str

    def to_dict(self) -> Dict:
        return {
            "priority": self.priority,
            "issue": self.issue,
            "suggestion": self.suggestion,
            "expected_impact": self.expected_impact
        }


@dataclass
class SellingPoints:
    """卖点集合"""
    core: List[str] = field(default_factory=list)
    supporting: List[str] = field(default_factory=list)
    unique: str = ""

    def to_dict(self) -> Dict:
        return {
            "core": self.core,
            "supporting": self.supporting,
            "unique": self.unique
        }


@dataclass
class MarketingChannel:
    """营销渠道建议"""
    channel: str
    priority: int
    reason: str
    budget: str

    def to_dict(self) -> Dict:
        return {
            "channel": self.channel,
            "priority": self.priority,
            "reason": self.reason,
            "budget": self.budget
        }


@dataclass
class ActionPlan:
    """行动计划"""
    immediate: List[str] = field(default_factory=list)
    short_term: List[str] = field(default_factory=list)
    long_term: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict:
        return {
            "immediate": self.immediate,
            "short_term": self.short_term,
            "long_term": self.long_term
        }


@dataclass
class StrategyResult:
    """策略生成结果"""
    selection_rating: str = "C"
    rating_score: int = 50
    confidence_level: str = "中"
    optimization_suggestions: List[OptimizationSuggestion] = field(default_factory=list)
    differentiation_strategy: Dict[str, str] = field(default_factory=dict)
    target_consumer: Dict[str, Any] = field(default_factory=dict)
    selling_points: SellingPoints = field(default_factory=SellingPoints)
    marketing_channels: List[MarketingChannel] = field(default_factory=list)
    risk_mitigation: List[Dict] = field(default_factory=list)
    forecast: Dict[str, str] = field(default_factory=dict)
    action_plan: ActionPlan = field(default_factory=ActionPlan)
    generation_time: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self) -> Dict:
        return {
            "selection_rating": self.selection_rating,
            "rating_score": self.rating_score,
            "confidence_level": self.confidence_level,
            "optimization_suggestions": [s.to_dict() for s in self.optimization_suggestions],
            "differentiation_strategy": self.differentiation_strategy,
            "target_consumer": self.target_consumer,
            "selling_points": self.selling_points.to_dict(),
            "marketing_channels": [c.to_dict() for c in self.marketing_channels],
            "risk_mitigation": self.risk_mitigation,
            "forecast": self.forecast,
            "action_plan": self.action_plan.to_dict(),
            "generation_time": self.generation_time
        }


class SelectionStrategyGenerator:
    """
    选品策略生成器

    输出内容：
    - 选品评级（A/B/C/D）
    - 优化建议
    - 差异化策略
    - 卖点提炼
    - 营销渠道建议
    - 行动计划
    """

    def __init__(self, config: Dict = None):
        self.config = config or {}

    def generate(
        self,
        product_data: Dict,
        negative_analysis: Dict,
        preference_analysis: Dict = None
    ) -> StrategyResult:
        """
        生成选品策略

        :param product_data: 产品数据
        :param negative_analysis: 负面因素分析结果
        :param preference_analysis: 消费者偏好分析结果（可选）
        :return: 策略生成结果
        """
        result = StrategyResult()

        # 提取产品信息
        product = product_data.get("product", product_data)

        # 计算综合评分
        risk_score = negative_analysis.get("risk_score", 50)
        preference_score = 60  # 默认值

        if preference_analysis:
            preference_score = preference_analysis.get("overall_match_score", 60)

        # 综合评分 = 风险反向分 × 0.4 + 偏好匹配分 × 0.6
        risk_inverse = 100 - risk_score
        result.rating_score = int(risk_inverse * 0.4 + preference_score * 0.6)

        # 确定评级
        result.selection_rating = self._determine_rating(result.rating_score)
        result.confidence_level = self._determine_confidence(product_data, negative_analysis)

        # 生成优化建议
        result.optimization_suggestions = self._generate_optimization_suggestions(
            product, negative_analysis, preference_analysis
        )

        # 生成差异化策略
        result.differentiation_strategy = self._generate_differentiation_strategy(product, negative_analysis)

        # 提炼卖点
        result.selling_points = self._extract_selling_points(product)

        # 生成营销渠道建议
        result.marketing_channels = self._recommend_marketing_channels(product)

        # 生成风险规避措施
        result.risk_mitigation = self._generate_risk_mitigation(negative_analysis)

        # 生成行动计划
        result.action_plan = self._generate_action_plan(product, negative_analysis, result.selection_rating)

        # 生成预测
        result.forecast = self._generate_forecast(result.selection_rating, result.rating_score)

        # 目标消费者
        result.target_consumer = self._define_target_consumer(product, preference_analysis)

        return result

    def _determine_rating(self, score: int) -> str:
        """确定选品评级"""
        if score >= 80:
            return "A"
        elif score >= 60:
            return "B"
        elif score >= 40:
            return "C"
        else:
            return "D"

    def _determine_confidence(self, product_data: Dict, negative_analysis: Dict) -> str:
        """确定置信度"""
        # 基于数据完整性评估置信度
        product = product_data.get("product", product_data)
        data_quality = product_data.get("metadata", {}).get("data_quality", {})

        quality_score = data_quality.get("score", 50)

        if quality_score >= 80:
            return "高"
        elif quality_score >= 60:
            return "中"
        else:
            return "低"

    def _generate_optimization_suggestions(
        self,
        product: Dict,
        negative_analysis: Dict,
        preference_analysis: Dict
    ) -> List[OptimizationSuggestion]:
        """生成优化建议"""
        suggestions = []

        # 基于负面因素生成建议
        top_risks = negative_analysis.get("top_3_risks", [])
        for risk in top_risks:
            risk_name = risk.get("risk", "")
            impact = risk.get("impact", "中")

            suggestion = self._get_suggestion_for_risk(risk_name)
            if suggestion:
                suggestions.append(OptimizationSuggestion(
                    priority="高" if impact == "高" else "中",
                    issue=risk_name,
                    suggestion=suggestion["suggestion"],
                    expected_impact=suggestion["impact"]
                ))

        # 基于数据质量生成建议
        negative_factors = negative_analysis.get("negative_factors", {})

        # 产品层面
        product_factors = negative_factors.get("product", {})
        if product_factors.get("pricing_issue_score", 0) >= 4:
            suggestions.append(OptimizationSuggestion(
                priority="高",
                issue="定价竞争力不足",
                suggestion="参考竞品定价策略，优化价格区间",
                expected_impact="提升价格竞争力，增加转化率"
            ))

        # 市场层面
        market_factors = negative_factors.get("market", {})
        if market_factors.get("competition_score", 0) >= 4:
            suggestions.append(OptimizationSuggestion(
                priority="中",
                issue="市场竞争激烈",
                suggestion="制定差异化竞争策略，避开正面竞争",
                expected_impact="建立独特市场定位"
            ))

        # 去重并限制数量
        seen_issues = set()
        unique_suggestions = []
        for s in suggestions:
            if s.issue not in seen_issues:
                seen_issues.add(s.issue)
                unique_suggestions.append(s)

        return unique_suggestions[:5]

    def _get_suggestion_for_risk(self, risk_name: str) -> Optional[Dict]:
        """根据风险名称获取建议"""
        risk_suggestions = {
            "产品同质化严重": {
                "suggestion": "挖掘产品独特卖点，突出差异化优势，强调产地特色和品质差异",
                "impact": "建立产品差异化认知，提升竞争力"
            },
            "产品品质存在风险": {
                "suggestion": "加强品质管控，完善质检流程，建立品质追溯体系",
                "impact": "提升用户满意度，降低退货率"
            },
            "定价偏高，竞争力不足": {
                "suggestion": "优化定价策略，提供性价比更高的产品组合，突出品质优势",
                "impact": "提升价格竞争力，增加销量"
            },
            "企业信用存在风险": {
                "suggestion": "核查企业资质，完善认证体系，增强品牌信任度",
                "impact": "降低合作风险，提升消费者信任"
            },
            "资质认证缺失": {
                "suggestion": "申请相关资质认证，完善产品合规文件",
                "impact": "提升产品可信度，满足平台要求"
            },
            "市场竞争激烈": {
                "suggestion": "寻找细分市场机会，制定差异化竞争策略",
                "impact": "避开红海竞争，找到蓝海市场"
            },
            "市场需求趋于饱和": {
                "suggestion": "创新产品形态，开发新消费场景，拓展目标人群",
                "impact": "开拓新的市场空间"
            },
            "市场趋势下行": {
                "suggestion": "调整选品策略，关注新兴品类，降低库存风险",
                "impact": "规避市场风险"
            },
            "产品卖点不清晰": {
                "suggestion": "提炼核心卖点，优化产品描述，强化卖点表达",
                "impact": "提升产品吸引力，提高转化率"
            },
            "目标人群匹配度低": {
                "suggestion": "精准定位目标人群，优化营销内容和渠道",
                "impact": "提高营销效率，降低获客成本"
            }
        }
        return risk_suggestions.get(risk_name)

    def _generate_differentiation_strategy(self, product: Dict, negative_analysis: Dict) -> Dict[str, str]:
        """生成差异化策略"""
        category = product.get("category", "产品")
        name = product.get("product_name", "")
        manufacturer = product.get("manufacturer", {})
        location = manufacturer.get("location", "") or ""

        # 产品差异化
        product_diff = f"突出{category}特色"
        if "广西" in location or "贵港" in location:
            product_diff = "强调广西地域特色和正宗产地优势"
        if "覃塘" in name or "覃塘" in location:
            product_diff = "突出覃塘地理标志特色，强调正宗原产地"

        # 价格差异化
        competitors = product.get("competitors", [])
        try:
            price = float(product.get("price", 0) or 0)
        except (ValueError, TypeError):
            price = 0.0

        if competitors and price > 0:
            comp_prices = []
            for c in competitors:
                try:
                    cp = float(c.get("price", 0) or 0)
                    if cp > 0:
                        comp_prices.append(cp)
                except (ValueError, TypeError):
                    continue
            if comp_prices:
                avg_price = sum(comp_prices) / len(comp_prices)
                if price > avg_price:
                    price_diff = "中高端定位，以品质支撑价格"
                else:
                    price_diff = "性价比定位，品质对标竞品"
            else:
                price_diff = "合理定价，性价比优先"
        else:
            price_diff = "参考市场定价，保持竞争力"

        # 营销差异化
        marketing_diff = "突出产品核心卖点"
        certifications = manufacturer.get("certifications", [])
        if certifications:
            marketing_diff = f"强调{'+'.join(certifications[:2])}认证，建立信任背书"

        return {
            "product": product_diff,
            "price": price_diff,
            "marketing": marketing_diff
        }

    def _extract_selling_points(self, product: Dict) -> SellingPoints:
        """提炼卖点"""
        name = product.get("product_name", "")
        category = product.get("category", "")
        description = product.get("description", "")
        manufacturer = product.get("manufacturer", {})
        specifications = product.get("specifications", {})

        core = []
        supporting = []
        unique = ""

        # 核心卖点提取
        if "覃塘" in name:
            core.append("正宗覃塘莲藕粉")
        if "广西" in str(manufacturer):
            core.append("广西原产地直供")

        if not core:
            core.append(f"优质{category or '产品'}")

        # 从规格中提取卖点
        if specifications:
            origin = specifications.get("产地", "")
            if origin:
                supporting.append(f"产地: {origin}")
            weight = specifications.get("净含量", "")
            if weight:
                supporting.append(f"规格: {weight}")

        # 默认辅助卖点
        if not supporting:
            supporting = ["品质保证", "价格实惠"]

        # 添加认证卖点
        certifications = manufacturer.get("certifications", [])
        if certifications:
            supporting.extend(certifications[:2])

        # 差异化卖点
        if "覃塘" in name or "覃塘" in str(manufacturer.get("location", "")):
            unique = "覃塘莲藕地理标志产品，产地直供"
        elif certifications:
            unique = f"获得{'+'.join(certifications[:2])}认证"
        else:
            unique = "传统工艺，品质保证"

        return SellingPoints(
            core=core[:2],
            supporting=supporting[:4],
            unique=unique
        )

    def _recommend_marketing_channels(self, product: Dict) -> List[MarketingChannel]:
        """推荐营销渠道"""
        channels = []

        # 默认电商渠道
        channels.append(MarketingChannel(
            channel="淘宝/天猫",
            priority=1,
            reason="主流电商平台，用户覆盖广",
            budget="40%"
        ))

        channels.append(MarketingChannel(
            channel="京东",
            priority=2,
            reason="品质用户群体，适合农特产品",
            budget="25%"
        ))

        channels.append(MarketingChannel(
            channel="抖音/快手",
            priority=3,
            reason="短视频内容营销，适合展示产品特色",
            budget="20%"
        ))

        channels.append(MarketingChannel(
            channel="小红书",
            priority=4,
            reason="种草平台，适合口碑传播",
            budget="15%"
        ))

        return channels

    def _generate_risk_mitigation(self, negative_analysis: Dict) -> List[Dict]:
        """生成风险规避措施"""
        mitigations = []
        top_risks = negative_analysis.get("top_3_risks", [])

        for risk in top_risks:
            risk_name = risk.get("risk", "")
            suggestion = self._get_suggestion_for_risk(risk_name)

            mitigations.append({
                "risk": risk_name,
                "measure": suggestion["suggestion"] if suggestion else "持续关注",
                "responsible": "运营团队"
            })

        return mitigations

    def _generate_action_plan(
        self,
        product: Dict,
        negative_analysis: Dict,
        rating: str
    ) -> ActionPlan:
        """生成行动计划"""
        immediate = []
        short_term = []
        long_term = []

        # 立即执行
        immediate.append("完善产品详情页信息")
        immediate.append("优化产品主图和详情图")

        data_quality = product.get("metadata", {}).get("data_quality", {})
        missing = data_quality.get("missing_fields", [])
        if missing:
            immediate.append(f"补充缺失信息: {', '.join(missing[:3])}")

        # 短期计划
        short_term.append("优化定价策略")
        short_term.append("积累用户好评")
        short_term.append("开展内容营销")

        top_risks = negative_analysis.get("top_3_risks", [])
        for risk in top_risks[:2]:
            risk_name = risk.get("risk", "")
            if "品质" in risk_name:
                short_term.append("加强品质管控")
            elif "卖点" in risk_name:
                short_term.append("优化卖点表达")
            elif "定价" in risk_name:
                short_term.append("调整价格策略")

        # 长期规划
        long_term.append("建立品牌认知")
        long_term.append("拓展销售渠道")
        long_term.append("开发产品系列")

        if rating == "A":
            long_term.append("扩大营销投入")
        elif rating in ["B", "C"]:
            long_term.append("优化运营策略")

        return ActionPlan(
            immediate=immediate[:5],
            short_term=short_term[:5],
            long_term=long_term[:5]
        )

    def _generate_forecast(self, rating: str, score: int) -> Dict[str, str]:
        """生成预测"""
        forecasts = {
            "A": {
                "sales_potential": "高潜力，预期月销1000+件",
                "marketing_cost": "可加大投入，建议ROI目标1:4",
                "roi_estimate": "预计2-4个月回本"
            },
            "B": {
                "sales_potential": "中等潜力，预期月销500-1000件",
                "marketing_cost": "中等投入，建议ROI目标1:3",
                "roi_estimate": "预计3-6个月回本"
            },
            "C": {
                "sales_potential": "较低潜力，预期月销200-500件",
                "marketing_cost": "谨慎投入，建议ROI目标1:2",
                "roi_estimate": "预计6-12个月回本"
            },
            "D": {
                "sales_potential": "低潜力，预期月销200件以下",
                "marketing_cost": "不建议大规模投入",
                "roi_estimate": "回本周期较长，风险较高"
            }
        }
        return forecasts.get(rating, forecasts["C"])

    def _define_target_consumer(self, product: Dict, preference_analysis: Dict) -> Dict[str, Any]:
        """定义目标消费者"""
        category = product.get("category", "")

        # 默认目标消费者
        primary = {
            "profile": "25-45岁，关注健康饮食的中产家庭",
            "pain_points": ["追求健康食品", "关注产地和品质", "性价比要求"],
            "purchase_triggers": ["品质保证", "产地正宗", "价格合理"]
        }

        secondary = {
            "profile": "关注地方特产的消费者",
            "pain_points": ["寻找正宗特产", "送礼需求"],
            "purchase_triggers": ["地域特色", "包装精美"]
        }

        # 根据产品类别调整
        if "农产品" in category or "特产" in category:
            primary["profile"] = "25-50岁，关注原生态食品的健康消费者"
            primary["purchase_triggers"] = ["原产地直供", "绿色健康", "传统工艺"]

        return {
            "primary": primary,
            "secondary": secondary
        }

    def save_result(self, result: StrategyResult, output_path: str):
        """保存策略结果"""
        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(result.to_dict(), f, ensure_ascii=False, indent=2)

    def generate_report(self, result: StrategyResult, product_name: str) -> str:
        """生成 Markdown 报告"""
        report = f"""# 电商选品策略报告

**产品名称**: {product_name}
**生成时间**: {result.generation_time}

---

## 一、选品评级

| 评级 | 评分 | 置信度 |
|------|------|--------|
| **{result.selection_rating}级** | {result.rating_score}分 | {result.confidence_level} |

---

## 二、优化建议

"""
        for i, s in enumerate(result.optimization_suggestions, 1):
            report += f"### {i}. {s.issue}\n"
            report += f"- **优先级**: {s.priority}\n"
            report += f"- **建议**: {s.suggestion}\n"
            report += f"- **预期影响**: {s.expected_impact}\n\n"

        report += f"""---

## 三、差异化策略

### 产品差异化
{result.differentiation_strategy.get('product', '-')}

### 价格差异化
{result.differentiation_strategy.get('price', '-')}

### 营销差异化
{result.differentiation_strategy.get('marketing', '-')}

---

## 四、卖点提炼

### 核心卖点
"""
        for sp in result.selling_points.core:
            report += f"- {sp}\n"

        report += "\n### 辅助卖点\n"
        for sp in result.selling_points.supporting:
            report += f"- {sp}\n"

        report += f"""
### 差异化卖点
{result.selling_points.unique or '待提炼'}

---

## 五、营销渠道建议

| 渠道 | 优先级 | 说明 | 预算建议 |
|------|--------|------|----------|
"""
        for c in sorted(result.marketing_channels, key=lambda x: x.priority):
            report += f"| {c.channel} | {c.priority} | {c.reason} | {c.budget} |\n"

        report += """
---

## 六、行动计划

### 立即执行
"""
        for action in result.action_plan.immediate:
            report += f"- {action}\n"

        report += "\n### 短期计划（1-3个月）\n"
        for action in result.action_plan.short_term:
            report += f"- {action}\n"

        report += "\n### 长期规划（3个月以上）\n"
        for action in result.action_plan.long_term:
            report += f"- {action}\n"

        report += f"""
---

## 七、预期效果

| 指标 | 预估 |
|------|------|
| 销售潜力 | {result.forecast.get('sales_potential', '-')} |
| 营销成本 | {result.forecast.get('marketing_cost', '-')} |
| ROI预估 | {result.forecast.get('roi_estimate', '-')} |

---

*报告由电商选品智能体自动生成*
"""
        return report


# 命令行接口
if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="选品策略生成器")
    parser.add_argument("--product", "-p", required=True, help="产品数据文件")
    parser.add_argument("--negative", "-n", help="负面分析结果文件")
    parser.add_argument("--preference", "-pr", help="偏好分析结果文件")
    parser.add_argument("--output", "-o", default="output/strategy.json", help="输出文件")

    args = parser.parse_args()

    # 加载数据
    with open(args.product, 'r', encoding='utf-8') as f:
        product_data = json.load(f)

    negative_analysis = {}
    if args.negative:
        with open(args.negative, 'r', encoding='utf-8') as f:
            negative_analysis = json.load(f)

    preference_analysis = {}
    if args.preference:
        with open(args.preference, 'r', encoding='utf-8') as f:
            preference_analysis = json.load(f)

    # 生成策略
    generator = SelectionStrategyGenerator()
    result = generator.generate(product_data, negative_analysis, preference_analysis)

    # 保存结果
    generator.save_result(result, args.output)

    print(f"策略生成完成:")
    print(f"  选品评级: {result.selection_rating}级")
    print(f"  评分: {result.rating_score}分")
    print(f"  置信度: {result.confidence_level}")