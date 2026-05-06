# Selection Strategy

选品策略生成技能 - 电商选品决策支持工具

## 功能概述

本技能提供专业的电商选品决策支持能力：

- 📊 **综合评级**: A/B/C/D 四级选品评级
- 💡 **优化建议**: 针对性、可执行的优化方向
- 🎯 **卖点提炼**: 核心/辅助/差异化卖点
- 📢 **渠道推荐**: 营销渠道优先级建议
- 📅 **行动计划**: 分阶段执行方案

## 快速开始

### 基本用法

```python
from scripts.strategy import SelectionStrategyGenerator

generator = SelectionStrategyGenerator()

# 生成选品策略
strategy = generator.generate(
    product_data={...},
    negative_analysis={...},
    preference_analysis={...}
)

print(f"选品评级: {strategy['selection_rating']}")
print(f"评分: {strategy['rating_score']}")
```

### 命令行使用

```bash
# 生成策略
python scripts/strategy.py \
  --product output/processed_data.json \
  --negative output/negative_analysis.json \
  --output output/strategy.json
```

## 选品评级标准

| 评级 | 分数 | 推荐 | 说明 |
|------|------|------|------|
| A级 | 80-100 | 强烈推荐 | 风险低，潜力大，可重点投入 |
| B级 | 60-79 | 推荐 | 风险可控，有潜力，正常运营 |
| C级 | 40-59 | 谨慎 | 存在风险，需优化后再决策 |
| D级 | 0-39 | 不推荐 | 风险高或潜力不足，建议放弃 |

## 评分计算模型

```
综合评分 = 风险反向分 × 0.4 + 偏好匹配分 × 0.6

风险反向分 = 100 - 风险评分
偏好匹配分 = 消费者偏好匹配度得分
```

## 输出示例

```json
{
  "selection_rating": "B",
  "rating_score": 68,
  "confidence_level": "中",
  "optimization_suggestions": [
    {
      "priority": "高",
      "issue": "定价偏高",
      "suggestion": "参考竞品定价，优化价格策略",
      "expected_impact": "提升价格竞争力，增加销量"
    },
    {
      "priority": "中",
      "issue": "卖点不够突出",
      "suggestion": "强化产地和工艺卖点",
      "expected_impact": "提升产品吸引力"
    }
  ],
  "differentiation_strategy": {
    "product": "突出覃塘区地理标志特色，强调正宗原产地",
    "price": "中高端定位，品质对标，价格略低于头部竞品",
    "marketing": "产地直供，传统工艺，健康养生"
  },
  "selling_points": {
    "core": ["正宗广西覃塘特产", "传统工艺精制"],
    "supporting": ["品质保证", "价格实惠", "包装精美"],
    "unique": "覃塘莲藕地理标志产品，产地直供"
  },
  "marketing_channels": [
    {"channel": "淘宝/天猫", "priority": 1, "reason": "主销售渠道", "budget": "40%"},
    {"channel": "京东", "priority": 2, "reason": "品质用户群", "budget": "25%"},
    {"channel": "抖音/快手", "priority": 3, "reason": "内容种草", "budget": "20%"},
    {"channel": "小红书", "priority": 4, "reason": "口碑传播", "budget": "15%"}
  ],
  "action_plan": {
    "immediate": [
      "完善产品详情页信息",
      "优化主图和详情图",
      "完善资质认证展示"
    ],
    "short_term": [
      "优化定价策略",
      "积累用户好评",
      "开展内容营销"
    ],
    "long_term": [
      "建立品牌认知",
      "拓展销售渠道",
      "开发产品系列"
    ]
  },
  "forecast": {
    "sales_potential": "中等潜力，预期月销500-1000件",
    "marketing_cost": "中等投入，建议ROI目标1:3",
    "roi_estimate": "预计3-6个月回本"
  }
}
```

## 注意事项

1. 需要产品数据、负面分析、偏好分析三方面输入
2. 评级仅供参考，最终决策需结合实际情况
3. 策略建议需根据执行效果动态调整
4. 市场变化时应重新评估