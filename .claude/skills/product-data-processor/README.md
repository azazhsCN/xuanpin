# Product Data Processor

产品数据处理技能 - 电商选品数据预处理工具

## 功能概述

本技能提供专业的电商产品数据预处理能力，包括：

- 📥 **数据加载**: 支持 JSON/CSV/Excel 多格式输入
- 🧹 **文本清洗**: 移除HTML标签、特殊字符、统一格式
- 💬 **评论处理**: 聚合评论、情感分析、关键词提取
- 🖼️ **图片预处理**: 格式验证、尺寸检查、元数据提取
- 📊 **质量评估**: 数据完整度评分、缺失项识别

## 快速开始

### 基本用法

```python
# 处理单个产品数据
from scripts.processor import ProductDataProcessor

processor = ProductDataProcessor()
result = processor.process({
    "product_name": "覃塘莲藕粉",
    "price": 39.90,
    "description": "广西特产...",
    "reviews": [{"content": "很好吃", "rating": 5}]
})

print(f"数据质量得分: {result['metadata']['data_quality']['score']}")
```

### 命令行使用

```bash
# 处理单个文件
python scripts/processor.py --input data/product.json --output output/

# 批量处理
python scripts/processor.py --input data/ --batch --output output/
```

## 数据格式

### 输入格式

支持以下输入格式：
- JSON 文件 (`.json`)
- CSV 文件 (`.csv`)
- Excel 文件 (`.xlsx`, `.xls`)

### 输出格式

- `processed_data.json`: 标准化处理后的数据
- `data_quality_report.json`: 数据质量评估报告
- `review_sentiment.json`: 评论情感分析结果

## 示例

查看 `examples/` 目录获取更多使用示例：

- `basic_product.json`: 基础产品数据示例
- `full_product.json`: 完整产品数据示例
- `batch_products.json`: 批量产品数据示例

## 数据质量评分标准

| 得分范围 | 等级 | 说明 |
|----------|------|------|
| 80-100 | 优秀 | 数据完整，质量高 |
| 60-79 | 良好 | 数据基本完整，有少量缺失 |
| 40-59 | 一般 | 数据有较多缺失，需补充 |
| 0-39 | 较差 | 数据严重缺失，不建议分析 |

## 注意事项

1. 产品名称和价格为必需字段
2. 建议使用 UTF-8 编码
3. 图片路径需确保有效
4. 批量处理时注意内存使用