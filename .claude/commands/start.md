# 一键启动选品分析

自动发现 `input/` 目录中的产品数据，执行完整分析流程，输出报告到 `output/reports/`。

## 执行流程

### 步骤1：扫描输入目录

检查 `input/` 目录中的文件：
- `input/products/` - 产品数据文件 (.json, .csv)
- `input/images/` - 产品图片
- `input/documents/` - 产品文档

### 步骤2：自动分析

根据发现的文件类型执行不同处理：

**发现产品数据文件**：
1. 加载 JSON/CSV 数据
2. 执行四阶段分析（数据处理 → 风险诊断 → 偏好适配 → 策略生成）
3. 生成分析报告

**发现图片/文档**：
1. 提取产品信息
2. 构建标准化数据
3. 执行完整分析
4. 生成分析报告

### 步骤3：输出报告

将报告保存到 `output/reports/`：
- `{日期}_{产品名}_report.md` - Markdown格式报告
- `{日期}_{产品名}_report.html` - HTML格式报告
- `{日期}_{产品名}_data.json` - 分析数据

对每个产品分析完成后，合并分析结果为 `{日期}_{产品名}_data.json`，然后使用 report-exporter 生成 Markdown 和 HTML 报告：
```
python .claude/skills/report-exporter/scripts/reporter.py -i output/reports/{日期}_{产品名}_data.json -o output/reports/{日期}_{产品名}_report -f markdown
python .claude/skills/report-exporter/scripts/reporter.py -i output/reports/{日期}_{产品名}_data.json -o output/reports/{日期}_{产品名}_report -f html
```

### 步骤4：生成摘要

如果分析多个产品，生成批量分析摘要报告。

## 使用方式

```bash
# 一键分析（推荐）
/start
```

## 输出示例

```
============================================================
       电商选品智能体 - 自动分析模式
============================================================

[1/3] 扫描输入目录...
  ✓ 发现 2 个产品数据文件
  ✓ 发现 0 个图片文件
  ✓ 发现 0 个文档文件

[2/3] 开始分析...

  处理: sample_product.json
    → 产品名称: 覃塘莲藕粉
    → 选品评级: B级
    → 风险等级: 低
    → 报告: output/reports/2026-03-24_覃塘莲藕粉_report.md

  处理: sample_products_batch.json
    → 发现 5 个产品
    → 批量分析完成
    → 汇总报告: output/reports/2026-03-24_batch_summary.md

[3/3] 分析完成!

============================================================
  总计处理: 6 个产品
  报告位置: output/reports/
============================================================
```

## 目录说明

```
input/
├── products/        ← 放入产品数据文件
│   ├── product1.json
│   └── batch.json
│
├── images/          ← 放入产品图片
│   └── product.jpg
│
└── documents/       ← 放入产品文档
    └── intro.pdf

output/
└── reports/         ← 报告自动输出到这里
    ├── 2026-03-24_产品名_report.md
    └── 2026-03-24_产品名_report.html
```

## 注意事项

1. **文件格式**：产品数据支持 JSON 和 CSV 格式
2. **批量分析**：将多个产品放入一个 JSON 数组或 CSV 文件
3. **图片分析**：支持 JPG/PNG/WebP 格式的产品图片
4. **输出覆盖**：同名产品的报告会被新报告覆盖