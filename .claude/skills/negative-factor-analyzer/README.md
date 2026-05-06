# Negative Factor Analyzer

负面因素识别技能 - 电商选品风险诊断工具

## 功能概述

本技能提供专业的电商选品风险分析能力，从四个维度识别产品潜在风险：

- 🔍 **产品层面**: 同质化、品质、包装、定价风险
- 🏭 **生产商层面**: 信用、产能、资质风险
- 📊 **市场层面**: 饱和度、竞争、趋势风险
- 📢 **营销层面**: 卖点、人群、渠道风险

## 快速开始

### 基本用法

```python
from scripts.analyzer import NegativeFactorAnalyzer

analyzer = NegativeFactorAnalyzer()

# 分析产品风险
result = analyzer.analyze({
    "product_name": "覃塘莲藕粉",
    "price": 39.90,
    "reviews": [...],
    "competitors": [...]
})

print(f"风险等级: {result['overall_risk_level']}")
print(f"风险评分: {result['risk_score']}")
```

### 命令行使用

```bash
# 分析单个产品
python scripts/analyzer.py --input output/processed_data.json

# 批量分析
python scripts/analyzer.py --input output/ --batch
```

## 风险评级标准

| 等级 | 分数 | 含义 | 建议 |
|------|------|------|------|
| 低风险 | 0-30 | 产品竞争力强 | 可优先选品 |
| 中风险 | 31-60 | 需要优化 | 谨慎选品 |
| 高风险 | 61-100 | 滞销风险大 | 不建议选品 |

## 分析维度详解

### 1. 产品层面风险

| 风险类型 | 评估依据 | 权重 |
|----------|----------|------|
| 同质化 | 竞品对比相似度 | 25% |
| 品质 | 负面评论比例 | 30% |
| 包装 | 图片分析/评论反馈 | 15% |
| 定价 | 价格竞争力分析 | 30% |

### 2. 生产商层面风险

| 风险类型 | 评估依据 | 权重 |
|----------|----------|------|
| 企业信用 | 信用等级/资质 | 40% |
| 生产能力 | 产能数据/认证 | 30% |
| 资质认证 | 认证完整性 | 30% |

### 3. 市场层面风险

| 风险类型 | 评估依据 | 权重 |
|----------|----------|------|
| 需求饱和 | 市场数据 | 35% |
| 竞争激烈 | 竞品数量/强度 | 35% |
| 市场趋势 | 增长率/趋势 | 30% |

### 4. 营销层面风险

| 风险类型 | 评估依据 | 权重 |
|----------|----------|------|
| 卖点清晰度 | 描述分析 | 40% |
| 人群匹配 | 目标用户分析 | 30% |
| 渠道适配 | 销售渠道分析 | 30% |

## 输出示例

```json
{
  "overall_risk_level": "中",
  "risk_score": 45,
  "negative_factors": {
    "product": {
      "homogeneity_score": 3,
      "quality_risk": "低",
      "packaging_issues": ["包装设计较普通"],
      "pricing_issue_score": 2
    },
    "market": {
      "saturation_score": 3,
      "competition_score": 4,
      "trend": "平稳"
    }
  },
  "top_3_risks": [
    {"risk": "竞争激烈", "impact": "高", "probability": "高"},
    {"risk": "定价偏高", "impact": "中", "probability": "中"}
  ],
  "recommendation": "建议优化定价策略，突出差异化卖点"
}
```

## 注意事项

1. 评论数据越多，情感分析越准确
2. 竞品数据有助于提高同质化评估准确度
3. 生产商信息影响风险评估可信度
4. 市场趋势数据需定期更新