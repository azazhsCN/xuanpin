---
allowed-tools: Task, Read, Write, Bash, Glob
argument-hint: [产品数据路径]
description: 快速风险诊断，仅执行负面因素识别，输出风险评级和主要风险因素
---

# 风险诊断命令

对指定产品进行快速风险诊断，识别主要负面因素。

## Context

- 产品数据位置: @data/$1
- 输出目录: @output/
- 可用技能: product-data-processor, negative-factor-analyzer

## Your Task

使用 negative-analyzer 子智能体执行快速风险诊断：

### 1. 数据加载与处理

- 加载产品数据
- 验证必需字段
- 进行基础数据清洗

### 2. 四层面风险扫描

**产品层面**:
- 同质化程度
- 品质风险
- 定价问题

**生产商层面**:
- 企业信用
- 资质认证

**市场层面**:
- 竞争强度
- 需求饱和度

**营销层面**:
- 卖点清晰度
- 人群匹配度

### 3. 风险评级

根据综合分析给出风险评级：
- 低风险 (0-30): 产品竞争力强
- 中风险 (31-60): 需要优化
- 高风险 (61-100): 不建议选品

### 4. 风险规避建议

针对识别的主要风险给出规避建议

## Expected Output

### 文件输出
- `output/risk_report.json` - 风险分析结果
- `output/risk_report.md` - Markdown风险报告
- `output/risk_report.html` - HTML风险报告

使用 report-exporter 技能生成 Markdown 和 HTML 报告：
```
python .claude/skills/report-exporter/scripts/reporter.py -i output/risk_report.json -o output/risk_report -f markdown
python .claude/skills/report-exporter/scripts/reporter.py -i output/risk_report.json -o output/risk_report -f html
```

### 控制台输出
```
=== 风险诊断结果 ===
风险等级: 中风险
风险评分: 45/100

主要风险:
1. [高影响] 市场竞争激烈
2. [中影响] 定价偏高
3. [低影响] 卖点不够清晰

规避建议:
- 制定差异化竞争策略
- 优化定价策略
- 强化卖点表达
```

## Example Usage

```bash
/risk-check data/product.json
/risk-check data/products/莲藕粉.json
```