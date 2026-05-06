# 输入目录说明

本目录用于存放需要分析的产品数据，支持以下格式：

## 目录结构

```
input/
├── products/      # 产品数据文件 (JSON/CSV)
│   ├── product1.json
│   ├── product2.json
│   └── batch_products.json
│
├── images/        # 产品图片
│   ├── product_photo.jpg
│   ├── package_image.png
│   └── poster.jpg
│
└── documents/     # 产品文档
    ├── product_intro.pdf
    ├── specification.docx
    └── manual.txt
```

## 支持的输入类型

### 1. 产品数据文件 (`products/`)
| 格式 | 说明 | 示例 |
|------|------|------|
| JSON | 结构化产品数据 | `{"product_name": "xxx", "price": 39.9}` |
| CSV | 批量产品数据 | 多行产品记录 |

### 2. 产品图片 (`images/`)
| 类型 | 说明 |
|------|------|
| JPG/PNG/WebP | 产品宣传图、包装图、海报 |

### 3. 产品文档 (`documents/`)
| 格式 | 说明 |
|------|------|
| PDF | 产品说明书、检测报告 |
| DOCX | 产品介绍文档 |
| TXT | 文本格式的产品描述 |

## 快速开始

1. **将产品数据放入对应目录**
   ```
   input/
   ├── products/覃塘莲藕粉.json
   └── images/莲藕粉宣传图.jpg
   ```

2. **运行分析命令**
   ```
   /start
   ```
   系统会自动发现输入目录中的数据，进行分析，并将报告输出到 `output/reports/`

## 数据格式示例

### 最简格式
```json
{
  "product_name": "覃塘莲藕粉",
  "price": 39.90
}
```

### 完整格式
```json
{
  "product_id": "PROD_001",
  "product_name": "覃塘莲藕粉",
  "category": "农产品-深加工",
  "description": "广西贵港覃塘区特产莲藕粉...",
  "price": 39.90,
  "specifications": {
    "净含量": "500g",
    "产地": "广西贵港覃塘区"
  },
  "reviews": [
    {"content": "很好吃", "rating": 5}
  ],
  "manufacturer": {
    "name": "覃塘区宏发农产品加工厂"
  },
  "competitors": [
    {"product_name": "洪湖莲藕粉", "price": 35.00}
  ]
}
```

## 批量分析

将多个产品放入一个JSON数组或CSV文件：
```json
[
  {"product_name": "产品1", "price": 39.9},
  {"product_name": "产品2", "price": 49.9}
]
```

---

*输出目录：`output/reports/`*