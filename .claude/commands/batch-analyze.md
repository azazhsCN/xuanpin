---
allowed-tools: Task, Read, Write, Bash, Glob
argument-hint: [产品目录]
description: 批量分析多个产品，生成汇总对比报告和优先级排序
---

# 批量分析命令

对目录下多个产品执行批量分析，生成对比报告。

## Context

- 产品目录: @data/$1
- 输出目录: @output/batch_analysis/
- 可用技能: product-data-processor, negative-factor-analyzer, selection-strategy

## Your Task

执行批量产品分析：

### 1. 扫描产品文件

扫描目录下所有产品数据文件：
- `.json` 文件
- `.csv` 文件

### 2. 逐个分析

对每个产品执行：
- 数据处理
- 风险诊断
- 策略生成

### 3. 汇总对比

生成对比维度：
- 选品评级对比
- 风险评分对比
- 综合评分对比

### 4. 优先级排序

根据综合评分排序：
- 优先推荐产品
- 谨慎考虑产品
- 不推荐产品

### 5. 批量报告

将各产品分析结果合并，使用 report-exporter 技能生成 Markdown 和 HTML 两份对比报告：
```
python .claude/skills/report-exporter/scripts/reporter.py -i output/batch_analysis/report_data.json -o output/batch_analysis/comparison_report -f markdown
python .claude/skills/report-exporter/scripts/reporter.py -i output/batch_analysis/report_data.json -o output/batch_analysis/comparison_report -f html
```

## Expected Output

### 文件输出
- `output/batch_analysis/summary.json` - 汇总数据
- `output/batch_analysis/comparison_report.md` - Markdown对比报告
- `output/batch_analysis/comparison_report.html` - HTML对比报告
- `output/batch_analysis/product_*.json` - 各产品分析结果

### 控制台输出
```
=== 批量分析结果 ===
分析产品数: 5

📊 评级分布:
- A级: 1个
- B级: 2个
- C级: 1个
- D级: 1个

🏆 推荐优先级:
1. [A级] 覃塘莲藕粉 - 评分: 82
2. [B级] 桂林米粉 - 评分: 75
3. [B级] 柳州螺蛳粉 - 评分: 68

⚠️ 谨慎考虑:
- [C级] 南宁老友粉 - 评分: 55

❌ 不推荐:
- [D级] 北海海鲜干货 - 评分: 35

📋 详细报告: output/batch_analysis/comparison_report.md / .html
```

## Example Usage

```bash
/batch-analyze data/products/
/batch-analyze data/samples/
```