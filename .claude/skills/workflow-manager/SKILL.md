---
name: workflow-manager
description: 工作流管理技能，自动发现输入目录中的产品数据，管理分析流程，输出报告到指定目录。
allowed-tools: Read, Write, Bash, Glob
---

# 工作流管理技能

自动管理输入输出目录，发现产品数据，执行分析流程。

## Instructions

### 1. 目录结构管理
管理以下目录结构：
- `input/products/` - 产品数据文件 (JSON/CSV)
- `input/images/` - 产品图片
- `input/documents/` - 产品文档
- `output/reports/` - 分析报告
- `output/data/` - 处理后数据
- `output/logs/` - 运行日志

### 2. 自动发现输入
扫描输入目录，发现所有可处理的文件：
- 产品数据文件：.json, .csv
- 图片文件：.jpg, .png, .webp
- 文档文件：.pdf, .docx, .txt

### 3. 工作流执行
根据发现的输入类型，自动选择处理方式：
- 产品数据文件 → 直接分析
- 图片 → 提取信息后分析
- 文档 → 提取信息后分析

### 4. 输出管理
- 报告命名规则：`{日期}_{产品名称}_report.{格式}`
- 自动创建输出目录
- 记录处理日志

## Usage Examples

### 查看输入目录状态
```
/input-status
```

### 开始自动分析
```
/start
```

### 分析指定产品
```
/analyze input/products/sample_product.json
```

## Output Format

### 状态报告
```markdown
# 输入目录状态报告

**检查时间**: 2026-03-24 16:50:00

## 发现的文件
| 类型 | 数量 |
|------|------|
| 产品数据 | 2 |
| 产品图片 | 0 |
| 文档文件 | 0 |
| **总计** | **2** |

## 产品数据文件
- `sample_product.json` (JSON, 3542 bytes)
- `batch_products.json` (JSON, 2592 bytes)
```

## Directory Structure

```
xuanpin/
├── input/
│   ├── products/      # 产品数据 (JSON/CSV)
│   ├── images/        # 产品图片
│   └── documents/     # 产品文档
│
└── output/
    ├── reports/       # 分析报告
    ├── data/          # 处理后数据
    └── logs/          # 运行日志
```