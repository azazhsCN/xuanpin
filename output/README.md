# 输出目录说明

本目录存放分析结果和生成的报告。

## 目录结构

```
output/
├── reports/       # 分析报告 (Markdown/HTML/JSON)
│   ├── 2026-03-24_覃塘莲藕粉_report.md
│   ├── 2026-03-24_覃塘莲藕粉_report.html
│   └── 2026-03-24_batch_summary.md
│
├── data/          # 处理后的数据
│   ├── processed_product.json
│   └── analysis_result.json
│
└── logs/          # 运行日志
    └── analysis.log
```

## 输出文件说明

### 1. 分析报告 (`reports/`)

| 格式 | 说明 | 用途 |
|------|------|------|
| `.md` | Markdown格式 | 阅读、分享、编辑 |
| `.html` | HTML格式 | 浏览器查看、打印 |
| `.json` | JSON格式 | 程序处理、API对接 |

### 2. 报告命名规则

```
{日期}_{产品名称}_report.{格式}

示例：
2026-03-24_覃塘莲藕粉_report.md
2026-03-24_覃塘莲藕粉_report.html
```

### 3. 处理后数据 (`data/`)

- `processed_product.json` - 标准化处理后的产品数据
- `analysis_result.json` - 完整分析结果

---

*输入目录：`input/`*