# 电商选品智能体 Skills 开发大纲

> 版本：v1.0
> 更新日期：2026-03-23
> 状态：待开发

---

## 一、项目概述

### 1.1 项目目标

将电商选品智能体改造为可在 Claude Code、OpenClaw 等工具中运行的 **Skills + Agents 架构**，实现：

- 即插即用的选品分析能力
- 多模态数据支持（文本、图片、评论）
- 四阶段工作流的模块化实现
- **可选增强**：小红书内容搜索 + 互联网竞品调研

### 1.2 核心价值

| 功能 | 说明 |
|------|------|
| 负面因素识别 | 识别产品风险和滞销因素（产品/生产商/市场/营销四个层面） |
| 消费者偏好适配 | 基于 4C 理论分析消费者偏好匹配度 |
| 策略生成 | 自动生成选品决策建议和优化方案 |
| 诊断报告 | 生成完整的产品诊断报告 |

### 1.3 原始需求文档

- `附件 2 广西物流职业技术学院校级课题设计论证活页 - 何胜.md`
- `电商选品智能体实施方案.md`

---

## 二、参考项目

### 2.1 Data_Analysis 智能体

**位置**：`./Data_Analysis/`

**学习要点**：
- Skills 的目录结构和 SKILL.md 格式
- Agents 子智能体的定义方式
- Commands 斜杠命令的实现
- Hooks 自动化钩子的使用
- settings.json 配置模式

**关键文件**：
```
Data_Analysis/
├── .claude/
│   ├── settings.json              # 全局配置
│   ├── agents/                    # 子智能体定义
│   │   └── data-explorer.md       # 示例 Agent
│   ├── commands/                  # 斜杠命令
│   │   └── analyze.md             # 示例 Command
│   ├── skills/                    # 技能模块
│   │   └── ab-testing-analyzer/   # 示例 Skill
│   │       └── SKILL.md
│   └── hooks/                     # 自动化钩子
│       └── context-loader.py
└── CLAUDE.md                      # 项目说明
```

### 2.2 小红书 Skills（可选增强）

**仓库地址**：https://github.com/autoclaw-cc/xiaohongshu-skills

**核心能力**：
- `xhs-explore`：关键词搜索、笔记详情、用户主页
- `xhs-interact`：评论、点赞、收藏
- `xhs-content-ops`：竞品分析、热点追踪

---

## 三、整体架构设计

### 3.1 目录结构

```
.claude/
├── settings.json                    # 全局配置
├── settings.local.json              # 本地权限配置
│
├── agents/                          # 子智能体定义
│   ├── data-processor.md            # 数据处理专家
│   ├── negative-analyzer.md         # 负面因素分析专家
│   ├── preference-analyst.md        # 消费者偏好分析专家
│   ├── strategy-advisor.md          # 选品策略顾问
│   ├── report-generator.md          # 报告生成专家
│   ├── xhs-researcher.md            # 小红书调研专家（可选）
│   └── web-competitor-analyst.md    # 互联网竞品分析专家（可选）
│
├── commands/                        # 斜杠命令
│   ├── analyze-product.md           # /analyze-product 单品分析
│   ├── batch-analyze.md             # /batch-analyze 批量分析
│   ├── risk-check.md                # /risk-check 风险诊断
│   ├── preference-match.md          # /preference-match 偏好匹配
│   ├── generate-strategy.md         # /generate-strategy 策略生成
│   ├── full-workflow.md             # /full-workflow 完整工作流
│   ├── quick-scan.md                # /quick-scan 快速扫描
│   ├── xhs-research.md              # /xhs-research 小红书调研（可选）
│   └── web-competitor-search.md     # /web-competitor-search 竞品搜索（可选）
│
├── skills/                          # 技能模块
│   ├── product-data-processor/      # 产品数据处理技能
│   ├── negative-factor-analyzer/    # 负面因素识别技能
│   ├── preference-alignment/        # 消费者偏好适配技能
│   ├── selection-strategy/          # 选品策略生成技能
│   ├── competitor-analysis/         # 竞品分析技能
│   ├── report-exporter/             # 报告导出技能
│   ├── xhs-integration/             # 小红书集成技能（可选）
│   └── web-competitor-intelligence/ # 互联网竞品情报技能（可选）
│
├── hooks/                           # 自动化钩子
│   ├── context-loader.py            # 项目上下文加载
│   ├── validate-product-data.py     # 产品数据验证
│   └── enhancement-checker.py       # 增强功能可用性检查
│
└── prompts/                         # Prompt 模板库
    ├── data_extraction.md
    ├── negative_factor.md
    ├── preference_alignment.md
    ├── strategy_generation.md
    ├── xhs_research.md
    └── web_competitor_analysis.md
```

---

## 四、核心 Skills 详细设计

### 4.1 product-data-processor (产品数据处理技能)

**SKILL.md 元数据**：
```yaml
name: product-data-processor
description: 多模态产品数据的收集、清洗和标准化处理，支持文本、图片、评论等多格式输入
allowed-tools: Read, Write, Bash, Glob
```

**核心能力**：
- 商品图片预处理（格式验证、大小检查）
- 详情页文本清洗（HTML 移除、特殊字符处理）
- 评论数据聚合与情感预处理
- 数据质量评估与缺失值处理
- 多格式输入支持（JSON/CSV/图片）

**输出**：
- 标准化的产品数据结构 (JSON)
- 数据质量报告

---

### 4.2 negative-factor-analyzer (负面因素识别技能)

**SKILL.md 元数据**：
```yaml
name: negative-factor-analyzer
description: 识别产品可能存在的负面因素和滞销风险，从产品/生产商/市场/营销四个层面进行分析
allowed-tools: Read, Write, Grep, Glob
```

**负面因素分类体系**：
```
负面因素
├── 产品层面
│   ├── 同质化严重（与竞品相似度高）
│   ├── 品质问题（负面评价集中）
│   ├── 包装缺陷（视觉吸引力不足）
│   └── 定价不合理（高于市场接受度）
│
├── 生产商层面
│   ├── 企业信用风险
│   ├── 生产能力不足
│   └── 资质认证缺失
│
├── 市场层面
│   ├── 市场需求饱和
│   ├── 竞争过度激烈
│   └── 趋势下行
│
└── 营销层面
    ├── 卖点不清晰
    ├── 目标人群错位
    └── 渠道不匹配
```

**风险评级**：
| 等级 | 分数范围 | 说明 |
|------|----------|------|
| 低风险 | 0-30 | 产品竞争力强，市场前景好 |
| 中风险 | 31-60 | 存在一定问题，需要优化 |
| 高风险 | 61-100 | 滞销风险大，不建议选品 |

---

### 4.3 preference-alignment (消费者偏好适配技能)

**SKILL.md 元数据**：
```yaml
name: preference-alignment
description: 基于4C营销理论分析消费者偏好匹配度，生成目标消费者画像
allowed-tools: Read, Write, Grep
```

**4C 理论分析框架**：

| 4C 要素 | 分析维度 | 数据来源 |
|---------|----------|----------|
| Consumer (消费者) | 目标人群画像、购买动机 | 评论分析、销售数据 |
| Cost (成本) | 价格敏感度、性价比认知 | 评论情感、竞品对比 |
| Convenience (便利性) | 购买便捷性、物流体验 | 评论关键词 |
| Communication (沟通) | 品牌认知、营销效果 | 评论情感、社交媒体 |

**偏好匹配度模型**：
```
匹配度得分 = 0.30×功能匹配 + 0.25×情感匹配 + 0.20×文化匹配 + 0.25×价格匹配
```

---

### 4.4 selection-strategy (选品策略生成技能)

**SKILL.md 元数据**：
```yaml
name: selection-strategy
description: 生成可操作的选品决策建议和优化方案，包含评级、建议、卖点提炼
allowed-tools: Read, Write
```

**选品评级标准**：

| 评级 | 分数 | 建议 | 说明 |
|------|------|------|------|
| A级 | 80-100 | 强烈推荐 | 风险低，潜力大 |
| B级 | 60-79 | 推荐 | 风险可控，有一定潜力 |
| C级 | 40-59 | 谨慎 | 存在明显风险，需优化 |
| D级 | 0-39 | 不推荐 | 风险较高或潜力不足 |

**输出内容**：
- 选品评级和评分
- 核心优化建议 (3-5条)
- 差异化卖点提炼
- 营销渠道建议
- 行动计划（立即/短期/长期）

---

### 4.5 competitor-analysis (竞品分析技能)

**SKILL.md 元数据**：
```yaml
name: competitor-analysis
description: 对标竞品进行对比分析，识别差异化机会
allowed-tools: Read, Write, Grep
```

**核心能力**：
- 竞品识别与收集
- 价格对比分析
- 功能特性对比
- 评价情感对比
- 差异化机会识别

---

### 4.6 report-exporter (报告导出技能)

**SKILL.md 元数据**：
```yaml
name: report-exporter
description: 生成多格式的专业诊断报告
allowed-tools: Read, Write
```

**支持格式**：
- Markdown (默认)
- JSON (结构化数据)
- HTML (交互式报告)

---

## 五、增强功能设计（可选）

### 5.1 小红书集成 (xhs-integration)

**SKILL.md 元数据**：
```yaml
name: xhs-integration
description: 小红书产品调研技能，搜索同类产品笔记、分析内容趋势、获取消费者真实反馈
allowed-tools: Read, Write, Bash
dependencies: xiaohongshu-skills
```

**核心能力**：
- 产品笔记搜索（关键词、热度排序）
- 内容趋势分析（热门选题、内容形式）
- 消费者洞察（评论情感、痛点提取）
- 竞品账号分析（爆款笔记、营销策略）

**数据应用场景**：

| 工作流阶段 | 小红书数据应用 |
|------------|----------------|
| 负面因素识别 | 从笔记评论中提取产品缺陷、用户抱怨 |
| 消费者偏好适配 | 分析热门内容识别消费者偏好趋势 |
| 策略生成 | 借鉴爆款笔记的营销策略和卖点表达 |

### 5.2 互联网竞品情报 (web-competitor-intelligence)

**SKILL.md 元数据**：
```yaml
name: web-competitor-intelligence
description: 互联网竞品情报收集技能，搜索电商平台竞品信息、市场定价、行业趋势
allowed-tools: Read, Write, WebSearch, WebFetch
```

**核心能力**：
- 电商平台搜索（淘宝/京东/拼多多）
- 市场趋势分析（行业新闻、消费趋势）
- 竞品价格监控（多平台对比）
- 消费者评价收集（跨平台聚合）

**搜索模板**：
```python
SEARCH_TEMPLATES = {
    "taobao": "{product} 淘宝 价格 销量",
    "jd": "{product} 京东 自营",
    "pdd": "{product} 拼多多 优惠",
    "trend": "{category} 行业趋势 2026",
}
```

### 5.3 增强功能触发流程

```
用户发起分析请求
        │
        ▼
┌───────────────────────────────────────┐
│         检查增强功能可用性             │
│  • 小红书 Skills 是否安装？           │
│  • 互联网访问权限是否开启？            │
└───────────────────────────────────────┘
        │
        ▼
┌───────────────────────────────────────┐
│      展示增强选项给用户选择            │
│  □ 启用小红书调研                     │
│  □ 启用互联网竞品搜索                 │
└───────────────────────────────────────┘
        │
        ▼
    执行分析工作流
        │
        ├─── [启用小红书] ──→ 搜索笔记 → 分析评论 → 整合到负面因素/偏好分析
        │
        ├─── [启用互联网] ──→ 搜索竞品 → 获取价格/评价 → 整合到竞品分析/策略生成
        │
        ▼
    生成增强版诊断报告
```

---

## 六、斜杠命令设计

### 6.1 /analyze-product (单品分析)

**用法**：`/analyze-product [产品数据路径]`

**流程**：
1. 加载产品数据
2. 执行四阶段完整工作流
3. 询问是否启用增强功能
4. 生成交互式诊断报告

### 6.2 /batch-analyze (批量分析)

**用法**：`/batch-analyze [产品目录]`

**流程**：
1. 扫描目录下所有产品
2. 并行执行分析
3. 汇总对比报告
4. 推荐优先级排序

### 6.3 /risk-check (风险诊断)

**用法**：`/risk-check [产品数据路径]`

**流程**：
1. 快速负面因素扫描
2. 风险评级
3. 风险规避建议

### 6.4 /full-workflow (完整工作流)

**用法**：`/full-workflow`

**交互式完整工作流**，包含人工确认检查点：
- 检查点1: 数据质量确认
- 检查点2: 风险因素审核
- 检查点3: 策略建议确认

### 6.5 /quick-scan (快速扫描)

**用法**：`/quick-scan [产品数据路径]`

**快速生成**：
- 基础评分
- 主要风险提示
- 简要建议

---

## 七、Agents 子智能体设计

### 7.1 data-processor (数据处理专家)

```yaml
name: data-processor
description: 多模态数据收集、清洗、标准化专家
tools: Read, Write, Bash, Glob
```

**职责**：多模态数据收集、清洗、标准化

### 7.2 negative-analyzer (负面因素分析专家)

```yaml
name: negative-analyzer
description: 风险识别、负面因素分析专家
tools: Read, Grep, Task
```

**职责**：风险识别、负面因素分析

### 7.3 preference-analyst (偏好分析专家)

```yaml
name: preference-analyst
description: 4C理论分析、消费者画像专家
tools: Read, Grep, Task
```

**职责**：4C理论分析、消费者画像

### 7.4 strategy-advisor (策略顾问)

```yaml
name: strategy-advisor
description: 选品决策、优化建议专家
tools: Read, Write, Task
```

**职责**：选品决策、优化建议生成

### 7.5 report-generator (报告生成专家)

```yaml
name: report-generator
description: 综合报告生成、多格式导出专家
tools: Read, Write
```

**职责**：综合报告生成、多格式导出

---

## 八、配置与 Hooks

### 8.1 settings.json

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Write|Edit",
        "hooks": [
          {
            "type": "command",
            "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/validate-product-data.py",
            "timeout": 30
          }
        ]
      }
    ],
    "UserPromptSubmit": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/context-loader.py"
          }
        ]
      }
    ]
  },
  "skills": {
    "auto-discovery": true,
    "auto-apply": true,
    "matching-strategy": "semantic",
    "priority": "high"
  }
}
```

### 8.2 config.json (增强功能配置)

```json
{
  "enhancements": {
    "xiaohongshu": {
      "enabled": false,
      "skills_path": "",
      "auto_search": true,
      "max_notes": 10
    },
    "web_intelligence": {
      "enabled": false,
      "search_platforms": ["taobao", "jd", "pdd"],
      "max_results": 20
    }
  }
}
```

### 8.3 Hooks 功能

| Hook | 功能 |
|------|------|
| context-loader.py | 加载项目上下文、产品数据目录 |
| validate-product-data.py | 验证产品数据格式和完整性 |
| enhancement-checker.py | 检查增强功能可用性 |

---

## 九、数据规范

### 9.1 标准产品数据格式

```json
{
  "product_id": "PROD_001",
  "product_name": "覃塘莲藕粉",
  "category": "农产品-深加工",
  "description": "产品描述文本...",
  "price": 39.90,
  "specifications": {
    "净含量": "500g",
    "产地": "广西贵港覃塘区"
  },
  "images": [
    "path/to/image1.jpg",
    "path/to/image2.jpg"
  ],
  "reviews": [
    {
      "content": "评论内容",
      "rating": 5,
      "date": "2026-03-01"
    }
  ],
  "manufacturer": {
    "name": "生产企业名称",
    "location": "地址",
    "certifications": ["ISO9001", "有机认证"]
  },
  "sales_data": {
    "monthly_sales": 1000,
    "return_rate": 0.02
  },
  "competitors": [
    {
      "product_name": "竞品名称",
      "price": 35.00,
      "platform": "淘宝"
    }
  ]
}
```

### 9.2 输出报告格式

```
output/
├── reports/
│   ├── PROD_001_diagnosis.md       # 诊断报告
│   ├── PROD_001_strategy.json      # 策略JSON
│   └── PROD_001_report.html        # HTML报告
├── visualizations/
│   ├── risk_radar.png              # 风险雷达图
│   └── preference_match.png         # 偏好匹配图
└── batch_summary/
    └── batch_report_20260323.html   # 批量分析汇总
```

---

## 十、依赖管理（最小化设计）

### 10.1 核心依赖 - 零外部依赖

```yaml
core_dependencies: []  # 仅使用 Python 标准库
python_requires: ">=3.10"
```

**标准库替代方案**：

| 原依赖 | 替代方案 | 标准库模块 |
|--------|----------|------------|
| Pillow | 图片格式验证 | `imghdr`, `os` |
| pyyaml | 配置管理 | `json` |
| pandas | 数据处理 | `json`, `csv` (标准库) |
| openai | 模型调用 | Skills 框架内置能力 |

### 10.2 增强模块依赖（可选）

```yaml
enhancement_dependencies:

  # 小红书集成（可选）
  xiaohongshu:
    source: "https://github.com/autoclaw-cc/xiaohongshu-skills"
    dependencies:
      - uv
    runtime:
      - Chrome 浏览器
    install_command: "uv sync"

  # 互联网竞品搜索（可选）
  web_intelligence:
    dependencies: []
    requires: 网络访问权限
```

---

## 十一、开发计划

### Phase 1: 学习与准备 (Day 1)

- [ ] 仔细阅读 Data_Analysis 项目结构
- [ ] 学习 SKILL.md 格式和编写规范
- [ ] 学习 Agent 和 Command 的定义方式
- [ ] 研究 Hooks 的实现模式

### Phase 2: 核心技能开发 (Day 2-4)

- [ ] `product-data-processor` - 数据处理基础
- [ ] `negative-factor-analyzer` - 核心分析能力
- [ ] `selection-strategy` - 策略输出
- [ ] 编写 Prompt 模板

### Phase 3: 工作流整合 (Day 5-6)

- [ ] `preference-alignment` - 偏好分析
- [ ] `competitor-analysis` - 竞品分析
- [ ] 斜杠命令实现
- [ ] 工作流引擎整合

### Phase 4: 增强模块开发 (Day 7-8)

- [ ] `xhs-integration` - 小红书集成
- [ ] `web-competitor-intelligence` - 互联网竞品搜索
- [ ] 增强功能检查和配置
- [ ] 用户选项交互设计

### Phase 5: 完善与测试 (Day 9-10)

- [ ] `report-exporter` - 多格式报告
- [ ] Hooks 实现
- [ ] 完整测试
- [ ] 文档编写

---

## 十二、文件清单

开发完成后应包含以下文件：

```
.claude/
├── settings.json
├── settings.local.json
│
├── agents/
│   ├── data-processor.md
│   ├── negative-analyzer.md
│   ├── preference-analyst.md
│   ├── strategy-advisor.md
│   ├── report-generator.md
│   ├── xhs-researcher.md
│   └── web-competitor-analyst.md
│
├── commands/
│   ├── analyze-product.md
│   ├── batch-analyze.md
│   ├── risk-check.md
│   ├── preference-match.md
│   ├── generate-strategy.md
│   ├── full-workflow.md
│   ├── quick-scan.md
│   ├── xhs-research.md
│   └── web-competitor-search.md
│
├── skills/
│   ├── product-data-processor/
│   │   ├── SKILL.md
│   │   ├── README.md
│   │   ├── scripts/
│   │   │   ├── __init__.py
│   │   │   └── processor.py
│   │   └── examples/
│   │       └── sample_product.json
│   │
│   ├── negative-factor-analyzer/
│   │   ├── SKILL.md
│   │   ├── README.md
│   │   └── scripts/
│   │
│   ├── preference-alignment/
│   │   ├── SKILL.md
│   │   ├── README.md
│   │   └── scripts/
│   │
│   ├── selection-strategy/
│   │   ├── SKILL.md
│   │   ├── README.md
│   │   └── scripts/
│   │
│   ├── competitor-analysis/
│   │   ├── SKILL.md
│   │   ├── README.md
│   │   └── scripts/
│   │
│   ├── report-exporter/
│   │   ├── SKILL.md
│   │   ├── README.md
│   │   └── scripts/
│   │
│   ├── xhs-integration/
│   │   ├── SKILL.md
│   │   ├── README.md
│   │   └── scripts/
│   │
│   └── web-competitor-intelligence/
│       ├── SKILL.md
│       ├── README.md
│       └── scripts/
│
├── hooks/
│   ├── context-loader.py
│   ├── validate-product-data.py
│   └── enhancement-checker.py
│
├── prompts/
│   ├── data_extraction.md
│   ├── negative_factor.md
│   ├── preference_alignment.md
│   ├── strategy_generation.md
│   ├── xhs_research.md
│   └── web_competitor_analysis.md
│
└── config.json
```

---

## 十三、注意事项

1. **开发前必读**：仔细阅读和学习 `Data_Analysis` 项目的工作模式和代码实现

2. **零依赖原则**：核心 Skills 使用纯 Python 标准库实现，降低使用门槛

3. **渐进增强**：增强功能（小红书、互联网搜索）作为可选项，不影响核心功能使用

4. **中文支持**：所有输出、Prompt、报告支持中文

5. **数据安全**：敏感数据（API Key、产品数据）不硬编码在代码中

---

*文档结束*