---
name: competitor-analysis
description: 竞品分析技能，对标竞品进行全方位对比分析，识别差异化机会。支持竞品识别、价格对比、功能特性对比、评价情感对比、市场定位分析。帮助选品决策者了解竞争格局，找到产品差异化突破点。
allowed-tools: Read, Write, Grep
---

# 竞品分析技能

专业的竞品对比分析工具，帮助识别差异化机会，制定竞争策略。

## Instructions

### 1. 竞品识别与收集

当用户提供产品数据进行竞品分析时，首先识别竞品来源：

**竞品数据来源**：
- 用户提供的竞品列表
- 产品数据中的 competitors 字段
- 同类产品市场调研

**竞品筛选标准**：
- 同品类产品优先
- 价格区间相近
- 目标人群相似
- 销量/知名度相当

### 2. 价格对比分析

**分析维度**：
- 价格区间对比
- 价格竞争力评估
- 性价比对比
- 价格策略建议

**价格定位矩阵**：

| 定位 | 价格水平 | 建议策略 |
|------|----------|----------|
| 高端定位 | 高于竞品20%以上 | 强化品质/品牌价值 |
| 中端定位 | 与竞品相当 | 突出差异化卖点 |
| 性价比定位 | 低于竞品20%以上 | 强调实惠/性价比 |

### 3. 功能特性对比

**对比方法**：
- 核心功能对比
- 规格参数对比
- 包装/设计对比
- 服务对比

**特性差异化评分**：
```
差异化得分 = 独特性 × 重要性 × 可传达性
```

### 4. 评价情感对比

**对比内容**：
- 整体满意度对比
- 好评关键词对比
- 差评痛点对比
- 改进建议对比

### 5. 差异化机会识别

基于对比分析识别：
- 产品差异化机会
- 价格差异化机会
- 服务差异化机会
- 营销差异化机会

## Usage Examples

### 基础竞品分析
```
分析这个产品的竞品情况:
{
  "product_name": "覃塘莲藕粉",
  "price": 39.90,
  "competitors": [
    {"name": "竞品A", "price": 35.00},
    {"name": "竞品B", "price": 42.00}
  ]
}
```

### 针对性价格对比
```
对比这个产品与竞品的价格和性价比
```

### 差异化分析
```
分析这个产品的差异化机会
```

## Key Features

- **多维度对比**: 价格/功能/评价/定位全方位分析
- **智能识别**: 自动识别竞品和对比维度
- **差异发现**: 发现产品独特卖点和差异化机会
- **策略建议**: 基于竞品分析的市场策略建议
- **可视化输出**: 结构化的竞品对比报告

## Output Format

```json
{
  "competitor_count": 3,
  "price_comparison": {
    "product_price": 39.90,
    "avg_competitor_price": 38.50,
    "price_position": "中端定位",
    "price_competitiveness": "价格相当",
    "price_strategy": "突出差异化卖点，避免价格战"
  },
  "feature_comparison": {
    "unique_features": ["广西地理标志产品", "传统工艺"],
    "common_features": ["即食方便", "营养丰富"],
    "missing_features": ["小包装规格"],
    "feature_advantage_score": 72
  },
  "review_comparison": {
    "satisfaction_comparison": {
      "product": 85,
      "competitors_avg": 78
    },
    "positive_keywords_comparison": {
      "product": ["正宗", "好吃", "实惠"],
      "competitors": ["便宜", "方便"]
    },
    "pain_points_gap": ["竞品存在品质不稳定问题"]
  },
  "differentiation_opportunities": [
    {
      "opportunity": "品质差异化",
      "description": "强调广西地理标志产品优势",
      "priority": "高"
    },
    {
      "opportunity": "规格差异化",
      "description": "开发便携小包装",
      "priority": "中"
    }
  ],
  "market_positioning": {
    "current_position": "品质中高端",
    "recommended_position": "地方特色精品",
    "positioning_gap": "品牌认知度需提升"
  },
  "strategy_suggestions": [
    "强化地域特色卖点，建立品质认知",
    "开发差异化规格，拓展消费场景",
    "避免正面价格竞争，打价值战"
  ]
}
```

## Dependencies

- Python 标准库
- 无外部依赖

## Best Practices

1. **竞品数量**: 建议3-5个主要竞品进行对比
2. **数据完整**: 提供完整的竞品信息可提高分析准确性
3. **定期更新**: 市场变化时需重新分析竞品
4. **多维度**: 综合多个维度进行对比分析