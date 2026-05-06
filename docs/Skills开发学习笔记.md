# Skills 开发学习笔记

> 版本：v1.0
> 日期：2026-03-24
> 基于 Data_Analysis 项目学习整理

---

## 一、SKILL.md 编写规范

### 1.1 元数据结构

```yaml
---
name: skill-name                    # 技能名称（唯一标识）
description: 技能描述               # 详细描述，用于自动匹配
allowed-tools: Read, Write, Bash, Glob  # 允许使用的工具
---
```

**关键字段说明**：

| 字段 | 必填 | 说明 |
|------|------|------|
| `name` | 是 | 技能唯一标识符，用于调用 |
| `description` | 是 | 详细描述，支持语义匹配 |
| `allowed-tools` | 是 | 限制技能可用的工具集 |

**常用工具组合**：
- 数据处理：`Read, Write, Bash, Glob`
- 分析类：`Read, Grep, Glob`
- 报告生成：`Read, Write`

### 1.2 主体结构

```markdown
# 技能标题

简短描述技能功能

## Instructions

### 1. 数据分析
具体步骤说明...

### 2. 核心功能
功能说明...

## Usage Examples

### 基础用法
```
示例命令或描述
```

## Key Features

- **功能1**: 说明
- **功能2**: 说明

## File Requirements

数据格式要求

## Output Files Generated

- `output1.csv`: 说明
- `output2.json`: 说明

## Dependencies

- pandas, numpy for data processing
- matplotlib for visualization

## Best Practices

最佳实践建议
```

### 1.3 中文支持

```yaml
# 支持中文字段名和描述
description: 执行RFM客户细分分析，支持中文数据格式和可视化

# 示例
- **user_id**: 客户识别码（用户码）
- **order_date**: 购买日期（消费日期）
```

---

## 二、Agent 子智能体定义规范

### 2.1 元数据结构

```yaml
---
name: agent-name                    # 智能体名称
description: 智能体描述             # 详细描述能力范围
tools: Read, Write, Bash, Grep, Glob, Task  # 可用工具
---
```

### 2.2 主体结构

```markdown
你是[角色定位]专家。你的使命是[核心目标]。

## Core Expertise

### 统计分析
- 描述性统计（均值、中位数、标准差）
- 推断性统计（假设检验、置信区间）

### 数据质量评估
- 缺失值分析
- 数据类型验证

## Analysis Methodology

### Phase 1: 数据理解
1. **数据结构分析**
   - 检查数据维度、列、数据类型
   - 识别关键变量及其关系

### Phase 2: 深度探索
...

## Working Process

### 1. 初始数据加载
```python
# 示例代码
import pandas as pd
df = pd.read_csv('dataset.csv')
```

## Best Practices

### 数据质量优先
- 分析前验证数据质量
- 文档化数据清洗过程

## Communication Style

### 技术用户
- 使用专业术语
- 提供代码示例

### 业务用户
- 转化为业务语言
- 聚焦实际建议

## Output Standards

### 分析报告应包含
1. **执行摘要**: 关键发现
2. **方法论**: 分析方法
3. **关键洞察**: 重要发现

## Collaboration Guidelines

### 与其他智能体协作
- **visualization-specialist**: 提供统计洞察
- **report-writer**: 提供详细发现

## Tool Usage
- Use **Read** 检查数据文件
- Use **Write** 创建分析报告
- Use **Bash** 运行Python脚本
```

### 2.3 关键设计原则

1. **角色定位清晰**：明确智能体的专业领域
2. **方法论结构化**：分阶段、分步骤描述工作流程
3. **示例代码嵌入**：提供具体的代码示例
4. **协作机制**：说明与其他智能体的协作方式

---

## 三、Command 斜杠命令实现规范

### 3.1 元数据结构

```yaml
---
allowed-tools: Task, Read, Write, Bash, Grep, Glob
argument-hint: [dataset] [analysis_type]  # 参数提示
description: 命令功能描述
---
```

### 3.2 参数传递

```markdown
## Context
- Dataset location: @data_storage/$1    # 第一个参数
- Analysis type: $2                     # 第二个参数
- Current working directory: !`pwd`     # 命令执行结果
```

**参数引用方式**：
- `$1`, `$2`, `$3`...：位置参数
- `@path/`：引用项目路径
- `!`command``：执行命令并嵌入结果

### 3.3 命令结构

```markdown
# 命令标题

执行[功能]于[目标]$1，类型$2，使用[data-explorer]子智能体。

## Context
- 参数和环境信息

## Your Task

使用[data-explorer]子智能体执行分析：

### 1. 数据评估
- 加载并检查数据结构
- 检查数据类型、缺失值

### 2. 统计分析
...

## Expected Output

### 分析报告
- **执行摘要**: 关键发现
- **数据概览**: 数据特征

### 文件输出
- `analysis_reports/summary_$1.md`
- `analysis_reports/stats_$1.csv`

## Quality Assurance
- 验证所有统计计算
- 交叉验证重要发现

## Example Usage
```bash
/analyze user_behavior.csv exploratory
/analyze sales_data.csv statistical
```
```

---

## 四、Hooks 自动化钩子实现规范

### 4.1 settings.json 配置

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Write|Edit",           // 触发条件：工具名匹配
        "hooks": [
          {
            "type": "command",
            "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/validate-analysis.py",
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
  }
}
```

### 4.2 Hook 事件类型

| 事件 | 触发时机 | 用途 |
|------|----------|------|
| `PostToolUse` | 工具执行后 | 验证输出、质量检查 |
| `UserPromptSubmit` | 用户提交提示词后 | 加载上下文 |

### 4.3 Hook 脚本模板

**输入格式**（stdin JSON）：
```json
{
  "tool_name": "Write",
  "tool_input": {
    "file_path": "/path/to/file.py",
    "content": "file content..."
  }
}
```

**输出格式**：
```json
// UserPromptSubmit 事件
{
  "hookSpecificOutput": {
    "hookEventName": "UserPromptSubmit",
    "additionalContext": "额外的上下文信息..."
  }
}

// PostToolUse 事件（非阻塞）
// 输出到 stderr 作为警告，不阻止操作
```

### 4.4 Hook 实现要点

```python
#!/usr/bin/env python3
import json
import sys

def main():
    try:
        # 读取 stdin
        input_data = json.load(sys.stdin)

        # 处理逻辑
        tool_name = input_data.get("tool_name", "")

        # 输出结果
        output = {"hookSpecificOutput": {...}}
        print(json.dumps(output))

        sys.exit(0)
    except Exception as e:
        print(f"Hook error: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
```

---

## 五、settings.json 配置规范

### 5.1 skills 配置

```json
{
  "skills": {
    "auto-discovery": true,      // 自动发现技能
    "auto-apply": true,          // 自动应用相关技能
    "matching-strategy": "semantic",  // 匹配策略：语义匹配
    "priority": "high"           // 优先级
  }
}
```

### 5.2 settings.local.json 配置

```json
{
  "permissions": {
    "allow": [
      "Bash(python:*)",           // 允许执行 Python
      "Skill(*)",                 // 允许所有技能
      "Skill(skill-name)"         // 允许特定技能
    ],
    "deny": [],
    "ask": []
  }
}
```

---

## 六、项目目录结构规范

```
.claude/
├── settings.json              # 全局配置
├── settings.local.json        # 本地权限配置
│
├── agents/                    # 子智能体定义
│   └── agent-name.md          # Agent 定义文件
│
├── commands/                  # 斜杠命令
│   └── command-name.md        # Command 定义文件
│
├── skills/                    # 技能模块
│   └── skill-name/
│       ├── SKILL.md           # 技能定义（必需）
│       ├── README.md          # 使用说明
│       ├── scripts/           # 脚本目录
│       │   ├── __init__.py
│       │   └── main.py
│       ├── examples/          # 示例目录
│       │   └── sample_data/
│       └── requirements.txt   # 依赖（可选）
│
├── hooks/                     # 自动化钩子
│   └── hook-name.py           # Hook 脚本
│
└── prompts/                   # Prompt 模板库
    └── template-name.md       # 模板文件
```

---

## 七、电商选品 Skills 开发映射

### 7.1 核心技能映射

| 原模块 | 新 Skill | 核心能力 |
|--------|----------|----------|
| data_input.py | product-data-processor | 多模态数据收集、清洗、标准化 |
| negative_factor.py | negative-factor-analyzer | 负面因素识别、风险评估 |
| preference.py | preference-alignment | 4C理论分析、偏好匹配 |
| strategy.py | selection-strategy | 策略生成、评级建议 |

### 7.2 Agent 映射

| 新 Agent | 职责 |
|----------|------|
| data-processor | 数据处理专家 |
| negative-analyzer | 负面因素分析专家 |
| preference-analyst | 消费者偏好分析专家 |
| strategy-advisor | 选品策略顾问 |
| report-generator | 报告生成专家 |

### 7.3 Command 映射

| 命令 | 功能 |
|------|------|
| /analyze-product | 单品分析 |
| /batch-analyze | 批量分析 |
| /risk-check | 风险诊断 |
| /full-workflow | 完整工作流 |

---

## 八、开发注意事项

1. **零依赖原则**：核心 Skills 使用纯 Python 标准库
2. **中文支持**：所有输出、Prompt、报告支持中文
3. **数据安全**：敏感数据不硬编码
4. **渐进增强**：增强功能作为可选项
5. **代码复用**：可从现有 src/ 模块提取逻辑到 Skills

---

*学习笔记完成，可进入 Phase 2 核心技能开发*