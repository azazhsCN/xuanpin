---
allowed-tools: Task, Read, Write, Bash, Glob
argument-hint:
description: 执行完整的交互式选品分析工作流，包含人工确认检查点
---

# 完整工作流命令

执行交互式完整选品分析工作流，包含人工确认检查点。

## Context

- 产品数据目录: @data/
- 输出目录: @output/full_workflow/
- 工作流模式: 交互式

## Your Task

执行完整的交互式工作流：

### 检查点1：数据质量确认

**执行**:
- 扫描产品数据文件
- 验证数据完整性
- 计算数据质量评分

**人工确认**:
```
📋 数据质量报告:
- 文件: product.json
- 完整度: 85/100
- 缺失字段: [生产商认证, 市场趋势]

是否继续分析？[Y/n]
```

### 检查点2：风险因素审核

**执行**:
- 四层面风险分析
- 计算风险评分
- 识别主要风险

**人工确认**:
```
⚠️ 风险诊断结果:
- 风险等级: 中风险
- 风险评分: 45/100
- 主要风险: 竞争激烈, 定价偏高

是否接受分析结果？[Y/n/调整]
```

### 检查点3：策略建议确认

**执行**:
- 生成选品评级
- 提炼卖点
- 制定行动计划

**人工确认**:
```
💡 策略建议:
- 选品评级: B级
- 核心卖点: 正宗广西特产, 传统工艺
- 首要建议: 优化定价策略

是否生成最终报告？[Y/n]
```

### 最终输出

将各阶段分析结果合并为 `output/full_workflow/report_data.json`，然后使用 report-exporter 技能生成两份报告：
```
python .claude/skills/report-exporter/scripts/reporter.py -i output/full_workflow/report_data.json -o output/full_workflow/04_diagnosis_report -f markdown
python .claude/skills/report-exporter/scripts/reporter.py -i output/full_workflow/report_data.json -o output/full_workflow/04_diagnosis_report -f html
```

## Expected Output

### 文件输出
- `output/full_workflow/01_processed_data.json`
- `output/full_workflow/02_negative_analysis.json`
- `output/full_workflow/03_strategy.json`
- `output/full_workflow/04_diagnosis_report.md` - Markdown诊断报告
- `output/full_workflow/04_diagnosis_report.html` - HTML诊断报告
- `output/full_workflow/workflow_log.json`

### 控制台输出
```
=== 完整工作流执行完成 ===

📊 分析汇总:
- 产品: 覃塘莲藕粉
- 数据质量: 良好
- 风险等级: 中
- 选品评级: B级

📁 输出文件:
- diagnosis_report.md (诊断报告)
- diagnosis_report.html (HTML报告)
- strategy.json (策略数据)

✅ 工作流完成
```

## Example Usage

```bash
/full-workflow
```