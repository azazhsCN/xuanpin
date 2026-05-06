# 互联网竞品情报技能

搜索电商平台竞品信息、市场定价、行业趋势。

## 功能概述

- **多平台搜索**: 淘宝、京东、拼多多多平台聚合
- **价格监控**: 实时价格追踪和区间分析
- **趋势分析**: 行业趋势和消费趋势识别
- **评价分析**: 跨平台评价情感分析
- **情报洞察**: 自动生成竞争情报分析

## 使用方法

### 命令行

```bash
# 多平台搜索
python scripts/web_intelligence.py --keyword "莲藕粉" --platform all --output result.json

# 单平台搜索
python scripts/web_intelligence.py --keyword "莲藕粉" --platform taobao --output result.json
```

### Python API

```python
from scripts.web_intelligence import WebCompetitorIntelligence

intel = WebCompetitorIntelligence()

# 多平台搜索
result = intel.search("莲藕粉", ["淘宝", "京东", "拼多多"])
print(f"价格区间: {result.price_analysis.min_price}-{result.price_analysis.max_price}元")

# 单平台搜索
taobao_result = intel.search_platform("莲藕粉", "淘宝")

# 多平台对比
comparison = intel.compare_platforms("莲藕粉")
```

## 输出结构

```json
{
  "search_keyword": "莲藕粉",
  "products": [...],
  "price_analysis": {
    "min_price": 25.00,
    "max_price": 68.00,
    "avg_price": 42.50
  },
  "review_analysis": {
    "positive_keywords": ["正宗", "好吃", "实惠"],
    "negative_keywords": ["分量少", "物流慢"]
  },
  "market_trends": {
    "hot_products": ["即食型", "小包装", "礼盒装"],
    "new_trends": ["有机认证", "无添加"]
  },
  "insights": {
    "competition_level": "中等竞争",
    "pricing_suggestion": "建议定价35-45元区间"
  }
}
```

## 依赖

- Python 标准库
- WebSearch 工具（用于网络搜索）
- WebFetch 工具（用于网页抓取）