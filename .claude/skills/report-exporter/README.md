# 报告导出技能

生成多格式的选品诊断报告。

## 功能概述

- **Markdown格式**: 适合阅读和版本控制
- **JSON格式**: 结构化数据，便于程序处理
- **HTML格式**: 可视化展示，可在浏览器直接查看

## 使用方法

### 命令行

```bash
# 生成Markdown报告
python scripts/reporter.py --input analysis.json --output report.md --format markdown

# 生成JSON报告
python scripts/reporter.py --input analysis.json --output report.json --format json

# 生成HTML报告
python scripts/reporter.py --input analysis.json --output report.html --format html
```

### Python API

```python
from scripts.reporter import ReportExporter, ReportData

exporter = ReportExporter()

# 从分析结果创建报告数据
report_data = exporter.create_report_data(analysis_results)

# 导出报告
output_path = exporter.export(report_data, "report.md", "markdown")
```

## 输入数据结构

```json
{
  "product_id": "PROD_001",
  "product_name": "产品名称",
  "category": "产品类别",
  "price": 39.90,
  "data_quality": {"score": 75, "level": "良好"},
  "risk_analysis": {...},
  "preference_analysis": {...},
  "strategy": {...},
  "competitor_analysis": {...}
}
```

## 输出格式

### Markdown报告结构

```
# 产品选品诊断报告
├── 一、基本信息
├── 二、风险诊断
├── 三、偏好分析
├── 四、策略建议
├── 五、竞品分析
└── 附录
```

### HTML报告特性

- 响应式设计
- 评分颜色标识
- 表格化展示
- 打印友好

## 依赖

仅使用 Python 标准库，无需额外安装。