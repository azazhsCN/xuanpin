---
name: product-data-processor
description: 多模态产品数据处理技能，负责电商产品数据的收集、清洗、标准化和验证。支持JSON/CSV/图片等多种输入格式，自动进行文本清洗、评论聚合、情感分析和数据质量评估。适用于农产品电商选品场景的数据预处理。
allowed-tools: Read, Write, Bash, Glob
---

# 产品数据处理技能

专业的电商产品数据预处理工具，支持多模态数据输入，自动完成数据清洗、标准化和质量评估。

## Instructions

### 1. 数据加载与验证
当用户提供产品数据时：
- 自动识别数据格式（JSON/CSV/Excel）
- 验证必需字段完整性（产品名称、价格）
- 检测数据类型和编码格式
- 报告数据质量问题

### 2. 文本清洗处理
对产品描述和文本内容进行清洗：
- 移除 HTML 标签和特殊字符
- 统一空白字符处理
- 保留中文标点符号
- 生成清洗后的纯文本

### 3. 评论数据处理
对用户评论进行智能处理：
- 聚合评论内容生成摘要
- 进行情感分析（正面/负面/中性比例）
- 提取关键情感词
- 计算评论质量指标

### 4. 图片预处理
对产品图片进行预处理：
- 验证图片格式和有效性
- 检查图片尺寸和质量
- 生成图片元数据报告

### 5. 数据质量评估
评估整体数据质量：
- 计算数据完整度得分（0-100）
- 识别缺失字段
- 生成数据质量报告
- 提供数据补充建议

## Usage Examples

### 基础数据处理
```
处理这个产品数据:
{
  "product_name": "覃塘莲藕粉",
  "price": 39.90,
  "description": "<p>正宗广西特产...</p>",
  "reviews": [{"content": "很好吃", "rating": 5}]
}
```

### 批量数据处理
```
批量处理 data/products/ 目录下的所有JSON文件
```

### 数据质量检查
```
检查这个产品数据的完整性和质量
```

## Key Features

- **多格式支持**: JSON、CSV、Excel、图片等多种格式
- **智能清洗**: 自动移除HTML、特殊字符、多余空白
- **情感分析**: 基于关键词的评论情感分析
- **质量评估**: 全面的数据完整性和质量评估
- **中文优化**: 专门针对中文内容优化处理

## Input Data Format

### 标准产品数据格式
```json
{
  "product_id": "PROD_001",
  "product_name": "产品名称",
  "category": "产品类别",
  "description": "产品描述",
  "price": 99.90,
  "specifications": {
    "净含量": "500g",
    "产地": "广西"
  },
  "images": ["path/to/image1.jpg"],
  "reviews": [
    {"content": "评论内容", "rating": 5}
  ],
  "manufacturer": {
    "name": "生产商名称",
    "certifications": ["ISO9001"]
  },
  "competitors": [
    {"product_name": "竞品名", "price": 89.00}
  ]
}
```

### 必需字段
| 字段 | 类型 | 说明 |
|------|------|------|
| product_name | string | 产品名称（必需） |
| price | number | 产品价格（必需） |

### 可选字段
| 字段 | 类型 | 说明 |
|------|------|------|
| product_id | string | 产品唯一标识 |
| category | string | 产品类别 |
| description | string | 产品描述 |
| specifications | object | 规格参数 |
| images | array | 图片路径列表 |
| reviews | array | 用户评论列表 |
| manufacturer | object | 生产商信息 |
| competitors | array | 竞品列表 |

## Output Files

- `processed_data.json`: 标准化处理后的数据
- `data_quality_report.json`: 数据质量评估报告
- `review_sentiment.json`: 评论情感分析结果

## Dependencies

- Python 标准库（json, re, os, pathlib）
- 无外部依赖，纯 Python 实现

## Best Practices

1. **数据准备**: 确保产品名称和价格字段完整
2. **编码统一**: 使用 UTF-8 编码保存文件
3. **图片路径**: 使用相对路径或确保路径有效
4. **批量处理**: 大量数据建议分批处理
5. **质量检查**: 处理后检查数据质量报告