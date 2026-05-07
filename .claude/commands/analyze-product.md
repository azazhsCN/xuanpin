---
allowed-tools: Task, Read, Write, Bash, Glob
argument-hint: [产品数据路径]
description: 执行完整的产品选品分析，包括数据处理、风险诊断、策略生成和报告输出
---

# 单品分析命令

对指定产品执行完整的四阶段选品分析工作流。

## Context

- 产品数据位置: @data/$1
- 输出目录: @output/
- 当前工作目录: !`pwd`
- 可用技能: product-data-processor, negative-factor-analyzer, selection-strategy

## Your Task

使用 data-processor 子智能体执行完整的选品分析流程：

### 阶段一：数据处理

1. 加载产品数据文件
2. 验证数据完整性
3. 执行文本清洗
4. 处理评论数据
5. 评估数据质量
6. 输出处理后的数据到 `output/processed_data.json`

### 阶段二：负面因素识别

1. 分析产品层面风险
2. 分析生产商层面风险
3. 分析市场层面风险
4. 分析营销层面风险
5. 计算综合风险评分
6. 识别主要风险因素
7. 输出分析结果到 `output/negative_analysis.json`

### 阶段三：策略生成

1. 综合评估选品评级
2. 生成优化建议
3. 提炼产品卖点
4. 推荐营销渠道
5. 制定行动计划
6. 输出策略结果到 `output/strategy.json`

### 阶段四：报告生成

1. 整合所有分析结果（processed_data.json + negative_analysis.json + strategy.json）
2. 使用 report-exporter 技能生成 Markdown 和 HTML 两份报告：
   ```
   python .claude/skills/report-exporter/scripts/reporter.py -i output/diagnosis_combined.json -o output/diagnosis_report -f markdown
   python .claude/skills/report-exporter/scripts/reporter.py -i output/diagnosis_combined.json -o output/diagnosis_report -f html
   ```
3. 输出报告到 `output/diagnosis_report.md` 和 `output/diagnosis_report.html`

## Expected Output

### 文件输出
- `output/processed_data.json` - 处理后的数据
- `output/negative_analysis.json` - 风险分析结果
- `output/strategy.json` - 策略建议
- `output/diagnosis_report.md` - Markdown诊断报告
- `output/diagnosis_report.html` - HTML诊断报告

### 控制台输出
```
=== 选品分析结果 ===
产品名称: xxx
选品评级: B级
风险评分: 45/100
综合评分: 68/100

主要风险:
1. 竞争激烈 (高影响)
2. 定价偏高 (中影响)

核心建议:
1. 优化定价策略
2. 突出差异化卖点
3. 开展内容营销
```

## Quality Assurance

- 验证数据质量评分
- 检查分析结果完整性
- 确认报告格式正确

## Example Usage

```bash
/analyze-product data/product.json
/analyze-product data/products/覃塘莲藕粉.json
```