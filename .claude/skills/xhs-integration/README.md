# 小红书集成技能

连接小红书平台，获取真实消费者洞察和市场趋势数据。

## 功能概述

- **笔记搜索**: 按关键词搜索产品相关笔记
- **热度分析**: 分析内容热度和传播效果
- **情感洞察**: 从评论中提取用户情感和痛点
- **趋势识别**: 识别热门选题和内容趋势
- **竞品追踪**: 分析竞品账号的营销策略

## 使用方法

### 命令行

```bash
python scripts/xhs_analyzer.py --keyword "莲藕粉" --category "农产品" --output result.json
```

### Python API

```python
from scripts.xhs_analyzer import XHSIntegration

xhs = XHSIntegration()
result = xhs.search("莲藕粉", "农产品", max_notes=10)

print(f"笔记数量: {result.total_notes}")
print(f"正面评价: {result.sentiment_analysis.positive_ratio}%")
```

## 输出结构

```json
{
  "search_keyword": "莲藕粉",
  "total_notes": 1250,
  "hot_notes": [...],
  "sentiment_analysis": {
    "positive_ratio": 72.5,
    "negative_ratio": 15.3,
    "top_positive_keywords": ["正宗", "好吃", "实惠"]
  },
  "pain_points": ["包装不够精美", "物流速度慢"],
  "content_trends": {
    "hot_topics": ["养生", "健康", "方便"],
    "hot_tags": ["#健康饮食", "#广西特产"]
  },
  "insights": "消费者对莲藕粉整体评价较好..."
}
```

## 增强模式

本技能支持增强模式检测：
- 检测 xiaohongshu-skills 是否已安装
- 未安装时使用模拟分析模式
- 已安装时使用真实数据

## 依赖

- Python 标准库（核心功能）
- xiaohongshu-skills（可选，用于真实数据获取）