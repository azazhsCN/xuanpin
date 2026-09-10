# AGENTS.md — 电商选品智能体（xuanpin）

> 本文件供任何 AI 编码代理（Claude Code / Codex CLI / WorkBuddy 等）在加载本仓库时阅读，
> 以理解项目的定位、结构、运行方式与约定。所有代码注释、UI 文案、report 内容均为中文。

## 项目定位

把产品数据放进 `input/`，执行分析，输出专业选品诊断报告。分析流程为四阶段：
`数据处理 → 负面因素识别 → 消费者偏好适配 → 策略生成`，最终由 `report-exporter` 输出
Markdown / HTML / JSON 三种格式报告。

## 目录结构

```
xuanpin/
├── input/                # 用户产品数据
│   ├── products/         #   JSON/CSV 产品文件
│   ├── images/           #   产品图片
│   └── documents/        #   PDF/Word/TXT 文档
├── output/               # 分析结果（运行时生成，已被 gitignore）
│   ├── reports/
│   ├── data/
│   └── logs/
├── .claude/
│   ├── skills/           # 10 个技能（SKILL.md + scripts/*.py）
│   │   └── _shared/      #   共享库：多模态视觉模型适配器（宿主优先，可选离线引擎）
│   ├── commands/         # 12 个斜杠命令（/start 等）
│   ├── agents/           # 4 个子智能体
│   ├── hooks/            # 3 个自动化钩子
│   └── config.json       # 增强功能 + 模型适配配置
├── docs/                 # 设计文档
├── 学术课题/             # 论文/课题材料
├── sync_skills.py        # 跨框架技能同步脚本
├── AGENTS.md             # 本文件
└── COMPATIBILITY.md      # 跨框架兼容与模型接入指南
```

## 核心技能（10 个）

| 技能 | 用途 | 脚本入口 |
|------|------|----------|
| product-data-processor | 数据清洗/标准化/质量评估 | `scripts/processor.py -i <json>` |
| negative-factor-analyzer | 四层面负面因素/风险评级 | `scripts/analyzer.py -i <json>` |
| preference-alignment | 4C 消费者偏好匹配 | `scripts/preference.py -i <json>` |
| competitor-analysis | 竞品对比/差异化机会 | `scripts/competitor.py -i <json>` |
| selection-strategy | 选品评级/卖点/行动计划 | `scripts/strategy.py -p <json>` |
| report-exporter | Markdown/HTML/JSON 报告 | `scripts/reporter.py -i <json> -f <fmt>` |
| unstructured-data-extractor | 图片/文档→产品信息 | `scripts/extractor.py --image/-text/-file` |
| workflow-manager | 目录管理/文件发现/日志 | `scripts/workflow.py --status` |
| xhs-integration | 小红书调研（模拟/增强） | `scripts/xhs_analyzer.py -k <keyword>` |
| web-competitor-intelligence | 多平台竞品情报（模拟/增强） | `scripts/web_intelligence.py -k <keyword>` |

## 常用工作流

- 一键分析：`/start`
- 单品完整分析：`/analyze-product <产品.json>`
- 快速风险扫描：`/risk-check <产品.json>`
- 从图片提取并分析：`/smart-extract`
- 直接跑脚本：`python .claude/skills/<skill>/scripts/<x>.py <参数>`

## 运行约定

- **Python 3.10+**，核心技能**仅使用标准库**（零外部依赖）。分析逻辑应实现为
  `scripts/*.py` 的确定性 Python，而非依赖宿主工具的特定 LLM 工具名。
- **编码**：所有代码与产物为 UTF-8。Windows 下如需在终端打印中文/`⚠` 等字符，
  脚本应在 `__main__` 中对 stdout 做 utf-8 包装（参见 extractor.py）。
- **路径**：产品数据位于 `input/products/`；报告输出到 `output/reports/`。
  `data/` 目录目前为空，命令中引用 `data/` 的路径属于待统一的历史遗留。
- **输出目录**（`output/`、`docs/`、`学术课题/`）默认不提交仓库（见 .gitignore）。

## 模型接入（宿主优先，离线引擎可选）

在宿主 agent 中运行时，**优先使用宿主自身的多模态模型**完成识图 / OCR / 文本分析，无需配置 Key；
`/smart-extract` 等由宿主直接看图。`_shared/model_adapter.py` 是**可选的离线后备引擎**（默认关闭，
`config.json` 的 `model_adapter.enabled = false`），仅在无宿主的离线纯脚本场景按需启用，支持多 provider
（deepseek/qwen/glm/mimo/custom，OpenAI 兼容，推荐 `deepseek-flash`）。详见 `COMPATIBILITY.md` 第五节与 `.env.example`。

## 开发约定

- 代码注释用中文；UI 文案用中文；技术术语保持英文。
- 改动技能时优先保持「指令体（SKILL.md）+ 确定性脚本」形态，勿引入宿主专有工具名依赖。
- 修改后请确认 `python -c "import ast; ast.parse(open('<file>',encoding='utf-8').read())"` 语法通过。
