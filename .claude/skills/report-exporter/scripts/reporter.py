"""
报告导出模块
生成多格式的选品诊断报告
"""
import json
import os
from datetime import datetime
from dataclasses import dataclass, field, asdict
from typing import Dict, List, Any, Optional


@dataclass
class ReportData:
    """报告数据结构"""
    product_id: str = ""
    product_name: str = ""
    category: str = ""
    price: float = 0.0
    data_quality: Dict = field(default_factory=dict)
    risk_analysis: Dict = field(default_factory=dict)
    preference_analysis: Dict = field(default_factory=dict)
    strategy: Dict = field(default_factory=dict)
    competitor_analysis: Dict = field(default_factory=dict)
    generated_time: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self) -> Dict:
        return asdict(self)


class ReportExporter:
    """
    报告导出器
    生成多格式的诊断报告
    """

    # HTML样式模板
    HTML_STYLE = """
    <style>
        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 900px;
            margin: 0 auto;
            padding: 20px;
            background: #f5f5f5;
        }
        .container {
            background: white;
            padding: 40px;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        h1 {
            color: #1a73e8;
            border-bottom: 3px solid #1a73e8;
            padding-bottom: 10px;
        }
        h2 {
            color: #333;
            border-left: 4px solid #1a73e8;
            padding-left: 10px;
            margin-top: 30px;
        }
        h3 {
            color: #555;
        }
        table {
            width: 100%;
            border-collapse: collapse;
            margin: 15px 0;
        }
        th, td {
            border: 1px solid #ddd;
            padding: 12px;
            text-align: left;
        }
        th {
            background: #f8f9fa;
            font-weight: 600;
        }
        tr:hover {
            background: #f5f5f5;
        }
        .score-box {
            display: inline-block;
            padding: 10px 20px;
            border-radius: 5px;
            font-weight: bold;
            margin: 10px 0;
        }
        .score-high { background: #d4edda; color: #155724; }
        .score-medium { background: #fff3cd; color: #856404; }
        .score-low { background: #f8d7da; color: #721c24; }
        .rating-a { background: #28a745; color: white; }
        .rating-b { background: #17a2b8; color: white; }
        .rating-c { background: #ffc107; color: #333; }
        .rating-d { background: #dc3545; color: white; }
        .meta {
            color: #666;
            font-size: 14px;
            margin-bottom: 20px;
        }
        .section {
            margin: 25px 0;
            padding: 15px;
            background: #f8f9fa;
            border-radius: 5px;
        }
        .footer {
            margin-top: 40px;
            padding-top: 20px;
            border-top: 1px solid #ddd;
            color: #666;
            font-size: 12px;
        }
        .risk-factor {
            padding: 10px;
            margin: 5px 0;
            border-radius: 5px;
            background: #fff;
            border-left: 4px solid #dc3545;
        }
        .suggestion {
            padding: 10px;
            margin: 5px 0;
            border-radius: 5px;
            background: #fff;
            border-left: 4px solid #28a745;
        }
    </style>
    """

    def __init__(self, config: Dict = None):
        self.config = config or {}

    def export_markdown(self, data: ReportData) -> str:
        """生成Markdown格式报告"""
        report = []

        # 标题
        report.append(f"# 产品选品诊断报告\n")
        report.append(f"\n> 生成时间：{self._format_time(data.generated_time)}")
        report.append(f"> 产品编号：{data.product_id}\n")

        # 一、基本信息
        report.append("## 一、基本信息\n")
        report.append("| 项目 | 内容 |")
        report.append("|------|------|")
        report.append(f"| 产品名称 | {data.product_name} |")
        report.append(f"| 产品类别 | {data.category or '未分类'} |")
        report.append(f"| 价格 | ¥{data.price:.2f} |")

        if data.data_quality:
            score = data.data_quality.get("score", 0)
            level = data.data_quality.get("level", "未评估")
            report.append(f"| 数据质量 | {level} ({score}分) |")

        report.append("")

        # 二、风险诊断
        if data.risk_analysis:
            report.append("## 二、风险诊断\n")
            risk = data.risk_analysis

            risk_level = risk.get("overall_risk_level", "未评估")
            risk_score = risk.get("risk_score", 0)

            report.append("### 2.1 风险评级\n")
            report.append(f"- **风险等级**：{risk_level}")
            report.append(f"- **风险评分**：{risk_score}分\n")

            # 主要风险
            top_risks = risk.get("top_3_risks", [])
            if top_risks:
                report.append("### 2.2 主要风险因素\n")
                for i, r in enumerate(top_risks, 1):
                    risk_name = r.get("risk", "未知风险")
                    impact = r.get("impact", "未知")
                    report.append(f"{i}. **{risk_name}** - 影响程度：{impact}")
                report.append("")

            # 规避建议
            recommendation = risk.get("recommendation", "")
            if recommendation:
                report.append("### 2.3 风险规避建议\n")
                report.append(recommendation)
                report.append("")

        # 三、偏好分析
        if data.preference_analysis:
            report.append("## 三、偏好分析\n")
            pref = data.preference_analysis

            match_score = pref.get("overall_match_score", 0)
            match_level = pref.get("match_level", "未评估")

            report.append("### 3.1 匹配度评估\n")
            report.append(f"- **总匹配分**：{match_score}分")
            report.append(f"- **匹配等级**：{match_level}\n")

            # 4C分析
            four_c = pref.get("four_c_analysis", {})
            if four_c:
                report.append("### 3.2 4C分析结果\n")
                report.append("| 维度 | 评分 | 核心洞察 |")
                report.append("|------|------|----------|")

                for dim in ["consumer", "cost", "convenience", "communication"]:
                    dim_data = four_c.get(dim, {})
                    score = dim_data.get("score", 0)
                    insight = dim_data.get("insights", "")[:30]
                    dim_name = {
                        "consumer": "消费者",
                        "cost": "成本",
                        "convenience": "便利性",
                        "communication": "沟通"
                    }.get(dim, dim)
                    report.append(f"| {dim_name} | {score}分 | {insight} |")
                report.append("")

            # 消费者画像
            profile = pref.get("consumer_profile", {})
            if profile:
                report.append("### 3.3 消费者画像\n")
                if profile.get("demographics"):
                    report.append(f"- **人口统计**：{profile['demographics']}")
                if profile.get("behaviors"):
                    report.append(f"- **消费行为**：{profile['behaviors']}")
                if profile.get("psychographics"):
                    report.append(f"- **心理特征**：{profile['psychographics']}")
                report.append("")

        # 四、策略建议
        if data.strategy:
            report.append("## 四、策略建议\n")
            strategy = data.strategy

            rating = strategy.get("selection_rating", "未评级")
            rating_score = strategy.get("rating_score", 0)

            report.append("### 4.1 选品评级\n")
            report.append(f"- **评级**：{rating}级")
            report.append(f"- **评分**：{rating_score}分\n")

            # 优化建议
            suggestions = strategy.get("optimization_suggestions", [])
            if suggestions:
                report.append("### 4.2 核心优化建议\n")
                for i, s in enumerate(suggestions[:5], 1):
                    report.append(f"{i}. {s}")
                report.append("")

            # 卖点
            selling_points = strategy.get("selling_points", {})
            if selling_points:
                report.append("### 4.3 差异化卖点\n")
                core = selling_points.get("core_points", [])
                if core:
                    report.append("**核心卖点**：")
                    report.append(", ".join(core[:3]))
                report.append("")

            # 行动计划
            action_plan = strategy.get("action_plan", {})
            if action_plan:
                report.append("### 4.4 行动计划\n")
                immediate = action_plan.get("immediate", [])
                if immediate:
                    report.append("**立即执行**：")
                    for a in immediate[:3]:
                        report.append(f"  - {a}")
                report.append("")

        # 五、竞品分析（如有）
        if data.competitor_analysis and data.competitor_analysis.get("competitor_count", 0) > 0:
            report.append("## 五、竞品分析\n")
            comp = data.competitor_analysis

            report.append(f"**竞品数量**：{comp.get('competitor_count', 0)}个\n")

            price_comp = comp.get("price_comparison", {})
            if price_comp:
                report.append("### 5.1 价格对比\n")
                report.append(f"- **价格定位**：{price_comp.get('price_position', '未分析')}")
                report.append(f"- **竞争力评估**：{price_comp.get('price_competitiveness', '未分析')}")
                report.append("")

            opportunities = comp.get("differentiation_opportunities", [])
            if opportunities:
                report.append("### 5.2 差异化机会\n")
                for o in opportunities[:3]:
                    report.append(f"- **{o.get('opportunity', '')}**：{o.get('description', '')}（优先级：{o.get('priority', '中')}）")
                report.append("")

        # 附录
        report.append("---\n")
        report.append("## 附录\n")
        report.append("- **分析方法**：基于规则引擎的智能分析")
        report.append("- **免责声明**：本报告仅供参考，实际决策请结合市场调研")

        return "\n".join(report)

    def export_json(self, data: ReportData) -> str:
        """生成JSON格式报告"""
        return json.dumps(data.to_dict(), ensure_ascii=False, indent=2)

    def export_html(self, data: ReportData) -> str:
        """生成HTML格式报告"""
        html = []

        html.append("<!DOCTYPE html>")
        html.append("<html lang='zh-CN'>")
        html.append("<head>")
        html.append("<meta charset='UTF-8'>")
        html.append("<meta name='viewport' content='width=device-width, initial-scale=1.0'>")
        html.append(f"<title>选品诊断报告 - {data.product_name}</title>")
        html.append(self.HTML_STYLE)
        html.append("</head>")
        html.append("<body>")
        html.append("<div class='container'>")

        # 标题
        html.append(f"<h1>产品选品诊断报告</h1>")
        html.append(f"<div class='meta'>生成时间：{self._format_time(data.generated_time)} | 产品编号：{data.product_id}</div>")

        # 基本信息
        html.append("<h2>一、基本信息</h2>")
        html.append("<table>")
        html.append("<tr><th>项目</th><th>内容</th></tr>")
        html.append(f"<tr><td>产品名称</td><td><strong>{data.product_name}</strong></td></tr>")
        html.append(f"<tr><td>产品类别</td><td>{data.category or '未分类'}</td></tr>")
        html.append(f"<tr><td>价格</td><td>¥{data.price:.2f}</td></tr>")

        if data.data_quality:
            score = data.data_quality.get("score", 0)
            level = data.data_quality.get("level", "未评估")
            score_class = "score-high" if score >= 70 else "score-medium" if score >= 50 else "score-low"
            html.append(f"<tr><td>数据质量</td><td><span class='score-box {score_class}'>{level} ({score}分)</span></td></tr>")

        html.append("</table>")

        # 风险诊断
        if data.risk_analysis:
            risk = data.risk_analysis
            risk_level = risk.get("overall_risk_level", "未评估")
            risk_score = risk.get("risk_score", 0)

            html.append("<h2>二、风险诊断</h2>")

            risk_class = "score-low" if risk_score <= 30 else "score-medium" if risk_score <= 60 else "score-high"
            html.append(f"<div class='section'>")
            html.append(f"<h3>风险评级</h3>")
            html.append(f"<p><span class='score-box {risk_class}'>{risk_level}</span> {risk_score}分</p>")

            top_risks = risk.get("top_3_risks", [])
            if top_risks:
                html.append("<h3>主要风险因素</h3>")
                for r in top_risks:
                    html.append(f"<div class='risk-factor'>")
                    html.append(f"<strong>{r.get('risk', '未知风险')}</strong>")
                    html.append(f" - 影响程度：{r.get('impact', '未知')}")
                    html.append("</div>")

            recommendation = risk.get("recommendation", "")
            if recommendation:
                html.append(f"<h3>规避建议</h3>")
                html.append(f"<p>{recommendation}</p>")

            html.append("</div>")

        # 偏好分析
        if data.preference_analysis:
            pref = data.preference_analysis
            match_score = pref.get("overall_match_score", 0)
            match_level = pref.get("match_level", "未评估")

            html.append("<h2>三、偏好分析</h2>")
            html.append("<div class='section'>")

            match_class = "score-high" if match_score >= 70 else "score-medium" if match_score >= 50 else "score-low"
            html.append(f"<h3>匹配度评估</h3>")
            html.append(f"<p><span class='score-box {match_class}'>{match_level}</span> {match_score}分</p>")

            four_c = pref.get("four_c_analysis", {})
            if four_c:
                html.append("<h3>4C分析结果</h3>")
                html.append("<table>")
                html.append("<tr><th>维度</th><th>评分</th><th>核心洞察</th></tr>")

                dim_names = {
                    "consumer": "消费者",
                    "cost": "成本",
                    "convenience": "便利性",
                    "communication": "沟通"
                }

                for dim, name in dim_names.items():
                    dim_data = four_c.get(dim, {})
                    score = dim_data.get("score", 0)
                    insight = dim_data.get("insights", "")[:40]
                    html.append(f"<tr><td>{name}</td><td>{score}分</td><td>{insight}</td></tr>")

                html.append("</table>")

            html.append("</div>")

        # 策略建议
        if data.strategy:
            strategy = data.strategy
            rating = strategy.get("selection_rating", "未评级")
            rating_score = strategy.get("rating_score", 0)

            html.append("<h2>四、策略建议</h2>")
            html.append("<div class='section'>")

            rating_class = f"rating-{rating.lower()}" if rating in ["A", "B", "C", "D"] else ""
            html.append(f"<h3>选品评级</h3>")
            html.append(f"<p><span class='score-box {rating_class}'>{rating}级</span> {rating_score}分</p>")

            suggestions = strategy.get("optimization_suggestions", [])
            if suggestions:
                html.append("<h3>核心优化建议</h3>")
                for s in suggestions[:5]:
                    html.append(f"<div class='suggestion'>{s}</div>")

            html.append("</div>")

        # 页脚
        html.append("<div class='footer'>")
        html.append("<p>分析方法：基于规则引擎的智能分析 | 免责声明：本报告仅供参考</p>")
        html.append("</div>")

        html.append("</div>")
        html.append("</body>")
        html.append("</html>")

        return "\n".join(html)

    def export(self, data: ReportData, output_path: str, format: str = "markdown") -> str:
        """
        导出报告

        :param data: 报告数据
        :param output_path: 输出路径
        :param format: 输出格式 (markdown/json/html)
        :return: 实际保存路径
        """
        # 确保输出目录存在
        output_dir = os.path.dirname(output_path)
        if output_dir:
            os.makedirs(output_dir, exist_ok=True)

        # 根据格式生成内容
        if format.lower() in ["json", ".json"]:
            content = self.export_json(data)
            if not output_path.endswith(".json"):
                output_path += ".json"
        elif format.lower() in ["html", ".html"]:
            content = self.export_html(data)
            if not output_path.endswith(".html"):
                output_path += ".html"
        else:
            content = self.export_markdown(data)
            if not output_path.endswith(".md"):
                output_path += ".md"

        # 保存文件
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(content)

        return output_path

    def _format_time(self, time_str: str) -> str:
        """格式化时间"""
        try:
            dt = datetime.fromisoformat(time_str.replace('Z', '+00:00'))
            return dt.strftime("%Y-%m-%d %H:%M:%S")
        except:
            return time_str

    def create_report_data(self, analysis_results: Dict) -> ReportData:
        """
        从分析结果创建报告数据

        :param analysis_results: 包含各类分析结果的字典
        :return: 报告数据对象
        """
        # 提取产品信息
        product = analysis_results.get("product", analysis_results)

        return ReportData(
            product_id=product.get("product_id", ""),
            product_name=product.get("product_name", ""),
            category=product.get("category", ""),
            price=self._safe_float(product.get("price", 0)),
            data_quality=analysis_results.get("data_quality", {}),
            risk_analysis=analysis_results.get("risk_analysis", {}),
            preference_analysis=analysis_results.get("preference_analysis", {}),
            strategy=analysis_results.get("strategy", {}),
            competitor_analysis=analysis_results.get("competitor_analysis", {})
        )

    def _safe_float(self, value) -> float:
        """安全转换为浮点数"""
        try:
            return float(value) if value is not None else 0.0
        except (ValueError, TypeError):
            return 0.0


# 命令行接口
if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="报告导出")
    parser.add_argument("--input", "-i", required=True, help="输入文件路径(JSON)")
    parser.add_argument("--output", "-o", default="output/report.md", help="输出文件路径")
    parser.add_argument("--format", "-f", default="markdown", choices=["markdown", "json", "html"], help="输出格式")

    args = parser.parse_args()

    # 加载数据
    with open(args.input, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # 创建报告数据
    exporter = ReportExporter()
    report_data = exporter.create_report_data(data)

    # 导出报告
    output_path = exporter.export(report_data, args.output, args.format)

    print(f"报告已生成: {output_path}")