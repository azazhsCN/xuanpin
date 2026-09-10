# 电商选品智能体

一句话：把产品数据放进 `input/` 目录，说一句「开始分析」，系统自动完成负面因素识别、偏好匹配、策略生成，输出专业诊断报告。

---

## 快速开始

**两步完成分析：**

```bash
# 1. 放入产品数据
cp your_product.json input/products/

# 2. 启动分析
/start
```

分析完成后，报告输出到 `output/reports/`，支持 Markdown / JSON / HTML 三种格式。

---

## 能做什么

| 场景 | 命令 | 说明 |
|------|------|------|
| 一键分析 | `/start` | 自动扫描 `input/`，执行完整分析并输出报告 |
| 快速诊断 | `/risk-check 产品文件` | 只做风险识别，2 分钟内出结果 |
| 批量选品 | `/batch-analyze 批量文件` | 多个产品横向对比，优选出潜力款 |
| 非结构化输入 | `/smart-extract` | 上传产品图片/PDF/Word，自动提取信息并分析 |

---

## 分析流程

```
input/products/                     output/reports/
     │                                    ▲
     ▼                                    │
┌──────────┐   ┌──────────┐   ┌──────────┐   ┌──────────┐
│ 数据输入  │ → │ 负面识别  │ → │ 偏好适配  │ → │ 策略生成  │
│          │   │          │   │          │   │          │
│ 数据清洗  │   │ 风险评级  │   │ 匹配度评分 │   │ 选品评级  │
│ 质量评估  │   │ 主要风险  │   │ 消费者画像 │   │ 卖点提炼  │
│ 标准化    │   │ 规避建议  │   │ 偏好差距  │   │ 行动计划  │
└──────────┘   └──────────┘   └──────────┘   └──────────┘
```

最终输出选品评级：

| 评级 | 分数 | 含义 |
|------|------|------|
| **A** | 80–100 | 高潜力，推荐上架 |
| **B** | 60–79 | 中等潜力，优化后可上架 |
| **C** | 40–59 | 较低潜力，需谨慎评估 |
| **D** | 0–39 | 不推荐，建议放弃 |

---

## 产品数据格式

只需提供 **产品名称** 和 **价格** 两个字段即可开始分析。字段越全，分析越精准。

```json
{
  "product_name": "覃塘莲藕粉",
  "price": 39.90,
  "category": "农产品-深加工",
  "description": "广西贵港覃塘区特产莲藕粉...",
  "reviews": [
    {"content": "口感很好", "rating": 5},
    {"content": "包装精美，发货快", "rating": 5}
  ],
  "manufacturer": {
    "name": "生产企业名称",
    "credit_level": "A级"
  },
  "competitors": [
    {"product_name": "洪湖莲藕粉", "price": 35.00}
  ]
}
```

支持的输入方式：
- `input/products/` — 结构化 JSON/CSV 数据
- `input/images/` — 产品图片（自动提取信息）
- `input/documents/` — PDF/Word 文档（自动解析）

---

## 技能模块（10 个）

### 核心技能（6 个，零外部依赖，开箱即用）

| 技能 | 做什么 | 触发时机 |
|------|--------|----------|
| `product-data-processor` | 数据清洗、标准化、质量评估 | 自动（数据输入阶段） |
| `negative-factor-analyzer` | 产品/生产商/市场/营销四层面风险分析 | 自动（风险诊断阶段） |
| `preference-alignment` | 基于 4C 理论的消费者偏好匹配 | 自动（偏好分析阶段） |
| `competitor-analysis` | 价格/特性/评价多维度竞品对比 | 有竞品数据时自动触发 |
| `selection-strategy` | A/B/C/D 四级评级、卖点提炼、行动计划 | 自动（策略生成阶段） |
| `report-exporter` | Markdown / JSON / HTML 报告导出 | 自动（报告输出阶段） |

### 辅助技能（2 个，零外部依赖）

| 技能 | 做什么 | 触发方式 |
|------|--------|----------|
| `unstructured-data-extractor` | 从图片/PDF/Word 提取产品信息 | `/smart-extract` 手动触发 |
| `workflow-manager` | 自动发现输入、管理分析流程、输出报告 | `/start` 自动调用 |

### 增强技能（2 个，需外部依赖才能获取真实数据）

当前为模拟分析模式，提供完整的数据结构和规则引擎。接入外部数据源后可获取真实市场情报。

| 技能 | 做什么 | 外部依赖 |
|------|--------|----------|
| `xhs-integration` | 小红书笔记搜索、热度分析、评论洞察 | [xiaohongshu-skills](https://github.com/autoclaw-cc/xiaohongshu-skills) |
| `web-competitor-intelligence` | 淘宝/京东/拼多多多平台竞品搜索 | 框架内置 WebSearch / WebFetch 工具 |

---

## 输出目录结构

执行 `/start` 后，`output/` 目录结构：

```
output/
├── reports/                               # 分析报告
│   ├── 2026-03-24_覃塘莲藕粉_report.md     # Markdown 格式
│   ├── 2026-03-24_覃塘莲藕粉_report.html   # HTML（可直接浏览器打开）
│   └── 2026-03-24_覃塘莲藕粉_report.json   # JSON（供程序处理）
│
├── data/                                   # 处理后的标准化数据
│   └── processed_product.json
│
└── logs/                                   # 运行日志
    └── analysis.log
```

---

## 使用示例

### 场景一：已有 JSON 数据

```bash
# 放入数据
cp 覃塘莲藕粉.json input/products/

# 一键分析
/start

# 查看报告
cat output/reports/2026-03-24_覃塘莲藕粉_report.md
```

### 场景二：只有产品图片

```bash
# 放入图片
cp 产品海报.jpg input/images/

# 智能提取并分析
/smart-extract

# 系统自动从图片提取产品信息，执行完整分析
```

### 场景三：批量选品

```bash
# 准备批量数据（JSON 数组）
# batch.json: [{"product_name":"产品A","price":39.9}, {"product_name":"产品B","price":49.9}]
cp batch.json input/products/

# 批量分析
/batch-analyze input/products/batch.json

# 输出横向对比报告，自动排序优先级
```

### 场景四：快速风险扫描

```bash
# 只做风险诊断，跳过后续步骤
/risk-check input/products/覃塘莲藕粉.json

# 2 分钟内输出：风险等级、主要风险、规避建议
```

---

## 项目结构

```
xuanpin/
├── input/                             # 你的数据放这里
│   ├── products/                      # 产品 JSON/CSV 文件
│   ├── images/                        # 产品图片
│   └── documents/                     # 产品 PDF/Word 文档
│
├── output/                            # 分析结果
│   ├── reports/                       # 报告（.md / .html / .json）
│   ├── data/                          # 处理后的数据
│   └── logs/                          # 运行日志
│
└── .claude/                           # 技能与配置
    ├── skills/                        # 10 个技能模块
    ├── agents/                        # 4 个子智能体
    ├── commands/                      # 12 个斜杠命令
    └── hooks/                         # 3 个自动化钩子
```

---

## 跨框架兼容

技能采用 **agentskills.io 开放标准**（YAML frontmatter `name`+`description` + Markdown 指令体），
核心脚本为零依赖纯 Python，可被多个 AI 编码宿主加载与执行：

| 环境 | 使用方式 |
|------|----------|
| **Claude Code** | 原生支持，直接使用 `/start`、`/risk-check` 等命令 |
| **Codex CLI** | 运行 `python sync_skills.py` 把技能同步到 `.agents/skills/` |
| **WorkBuddy** | 运行 `python sync_skills.py` 把技能同步到 `.workbuddy/skills/` |
| **CodeX (OpenAI)** | 亦可将 `SKILL.md` 作为自定义指令注入 |
| **OpenCode** | 配置为自定义规则目录 |
| **Cursor / Windsurf** | 将 `SKILL.md` 添加到项目规则文件 |

技能 Python 脚本可直接独立运行：

```bash
python .claude/skills/product-data-processor/scripts/processor.py input/products/sample.json
```

更完整的跨框架说明（发现目录、工具名映射、限制）见 **[COMPATIBILITY.md](COMPATIBILITY.md)**。

## 模型接入（宿主模型优先，离线引擎可选）

在 AI 编码宿主（Claude Code / DeepSeek / Codex / WorkBuddy 等）中运行时，**直接用宿主自身的
多模态模型**完成产品图片理解 / OCR / 产品信息提取 / 文本分析——**无需配置任何模型 Key**。
例如 `/smart-extract` 由宿主用 Read 看图，`unstructured-data-extractor` 由宿主模型识图。

`_shared/model_adapter.py` 仅作为**可选的离线后备引擎**，默认关闭（`config.json` 的
`model_adapter.enabled = false`）。仅当在**无宿主的纯脚本 / 离线环境**需要独立视觉分析时，才
配置模型 Key 启用；支持多 provider（deepseek/qwen/glm/mimo/custom，OpenAI 兼容；推荐 `deepseek-flash`），
见 `.env.example` 与 [COMPATIBILITY.md](COMPATIBILITY.md) 第五节。

```bash
# 宿主环境：无需配置，直接让宿主识图
# 离线后备（可选）：仅在需要离线引擎时
cp .env.example .env          # 填入对应 provider 的 Key
python .claude/skills/unstructured-data-extractor/scripts/extractor.py   --image input/images/海报.jpg -o output/extracted.json
```

详见 [COMPATIBILITY.md](COMPATIBILITY.md) 第五节与 [AGENTS.md](AGENTS.md)。

---
## 项目资助

本软件代码及相关研究工作受到以下项目资助：

多模态人工智能赋能电商选品负面因素识别优化研究（项目编号：2025XJKY016）

---

## 许可证

MIT
