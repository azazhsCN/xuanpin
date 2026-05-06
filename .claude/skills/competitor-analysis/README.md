# 竞品分析技能

对标竞品进行全方位对比分析，识别差异化机会。

## 功能概述

- **价格对比**: 价格定位、竞争力评估、价格策略建议
- **功能特性对比**: 独特卖点、共同特性、缺失特性分析
- **评价对比**: 满意度对比、关键词分析、痛点识别
- **差异化机会**: 基于对比分析的差异化策略建议
- **市场定位**: 当前定位分析和推荐定位

## 使用方法

### 命令行

```bash
python scripts/competitor.py --input product.json --output result.json
```

### Python API

```python
from scripts.competitor import CompetitorAnalyzer

analyzer = CompetitorAnalyzer()
result = analyzer.analyze(product_data)

print(f"竞品数量: {result.competitor_count}")
print(f"价格定位: {result.price_comparison.price_position}")
```

## 输入数据要求

产品数据需包含 `competitors` 字段：

```json
{
  "product_name": "产品名称",
  "price": 39.90,
  "competitors": [
    {"name": "竞品A", "price": 35.00},
    {"name": "竞品B", "price": 42.00}
  ]
}
```

## 输出说明

| 字段 | 说明 |
|------|------|
| competitor_count | 竞品数量 |
| price_comparison | 价格对比分析 |
| feature_comparison | 功能特性对比 |
| review_comparison | 评价对比分析 |
| differentiation_opportunities | 差异化机会 |
| market_positioning | 市场定位分析 |
| strategy_suggestions | 策略建议 |

## 依赖

仅使用 Python 标准库，无需额外安装。