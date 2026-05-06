# 消费者偏好适配技能

基于4C营销理论的消费者偏好分析工具。

## 功能概述

- **Consumer (消费者分析)**: 目标人群画像、购买动机、消费习惯
- **Cost (成本分析)**: 价格敏感度、性价比感知、隐性成本
- **Convenience (便利性分析)**: 渠道便捷性、物流体验、售后服务
- **Communication (沟通分析)**: 品牌认知、口碑传播、营销触达

## 使用方法

### 命令行

```bash
python scripts/preference.py --input product.json --output result.json
```

### Python API

```python
from scripts.preference import PreferenceAnalyzer

analyzer = PreferenceAnalyzer()
result = analyzer.analyze(product_data)

print(f"匹配度: {result.overall_match_score}")
print(f"评级: {result.match_level}")
```

## 输出说明

| 字段 | 说明 |
|------|------|
| overall_match_score | 总体匹配度分数 (0-100) |
| match_level | 匹配等级 (高度匹配/较好匹配/一般匹配/低匹配) |
| four_c_analysis | 4C各维度详细分析 |
| preference_gap | 偏好差距识别 |
| consumer_profile | 消费者画像 |
| optimization_suggestions | 优化建议 |

## 依赖

仅使用 Python 标准库，无需额外安装。