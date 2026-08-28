# COMPATIBILITY.md — 跨框架兼容与模型接入指南

本文档说明如何让本仓库的**技能（SKILL.md + 确定性脚本）**在多个主流 AI 编码宿主下被加载与执行，
以及如何接入 `deepseek-v4-flash-vision-exp` 多模态模型作为技能内分析引擎。

---

## 一、核心结论：技能格式本身已跨框架兼容

本仓库的 `SKILL.md` 采用 **YAML frontmatter（`name` + `description`）+ Markdown 指令体** 的结构，
与开源 **agentskills.io** 开放技能标准一致。以下宿主均能识别这种格式：

| 宿主 | 识别 SKILL.md | 说明 |
|------|--------------|------|
| **Claude Code** | ✅ 原生 | `.claude/skills/`、`/name` 命令、自动探测 |
| **Codex CLI** | ✅ 原生 | 格式一致；发现目录见下表 |
| **WorkBuddy** | ✅ 高度兼容 | 用 SKILL.md + YAML frontmatter，惰性加载 |

> 因此**无需改写技能内容**即可跨宿主使用；需要处理的是「**发现目录**」「**工具名差异**」
> 「**宿主专属机制（斜杠命令/钩子）**」三处差异。

---

## 二、技能发现目录

| 宿主 | 默认技能目录 | 是否读取 `.claude/skills/` |
|------|--------------|---------------------------|
| Claude Code | `.claude/skills/`、`~/.claude/skills/` | 是（原生） |
| Codex CLI | `.agents/skills/`（`$CWD`、`$REPO_ROOT`、`$HOME`、`/etc/codex/skills`） | 否，另用 `.agents/skills` |
| WorkBuddy | `~/.workbuddy/`（skills 目录） | 未确证；建议复用到其技能目录 |

**适配方式（零复制）**：用项目根 `sync_skills.py` 一键把 `.claude/skills` 同步到 `.agents/skills/`
与 `.workbuddy/skills/`，保持单份源码、多份部署：

```bash
# 同步到默认目标（.agents/skills 与 .workbuddy/skills）
python sync_skills.py

# 只预览将复制/删除的文件
python sync_skills.py --dry-run

# 先清空目标中多余文件再复制
python sync_skills.py --clean
```

同步会附带复制共享库 `_shared/`（含 DeepSeek Vision 分析引擎），因此镜像后的技能**自含可用**。

---

## 三、工具名差异与真实需求

各宿主的可用工具名不同，但本仓库技能的**实际分析逻辑全部封装在确定性 Python 脚本**中，
通过 `shell`/`bash` 执行即可，**不依赖任何宿主专有的编辑/检索工具名**。

| 能力 | Claude Code | Codex CLI | WorkBuddy |
|------|-------------|-----------|-----------|
| 执行脚本/命令 | `Bash` | `shell`（bash/sh/zsh/powershell/cmd） | `bash` |
| 命令输出 | `Bash` 输出 | `shell` 输出 | `bash` 输出 |
| 读写文件 | `Read`/`Edit`/`Write`/`Glob`/`Grep` | `apply_patch`（编辑） | `read`/`write` |
| 子任务/智能体 | `Task` | MCP 命名空间工具 | `tool-search` 等按需展开 |
| 联网 | `WebFetch`/`WebSearch` | `web_fetch`/`web_search` | 见其插件 |

> 提醒：`SKILL.md` 中的 `allowed-tools` 是 **Anthropic 扩展**，Codex/WorkBuddy 加载时会**忽略**它，
> 但不影响技能被识别。只要宿主提供 `shell`/`bash` 与读写能力，技能内脚本即可运行。

**并发/打包建议**：跨宿主运行时，优先在技能中调用 `scripts/*.py`（如 `python .claude/skills/.../scripts/xxx.py`），
而非让宿主用其专有工具读取/改写数据；这样能最大化复用同一份逻辑。

---

## 四、宿主专属机制的说明

- **斜杠命令**（`/start`、`/risk-check` 等）：是 Claude Code 专属命令层。Codex 使用 `/skills` 与
  `$skill` 调用技能，WorkBuddy 使用其技能系统；跨宿主的**统一入口是技能本身（SKILL.md）**，
  斜杠命令可作为 Claude Code 的增强。
- **钩子**（`.claude/hooks/*.py` + `settings.json`）：Claude Code 专属（PostToolUse / UserPromptSubmit）。
  WorkBuddy 用 `~/.workbuddy/hooks/`。这些钩子为增强体验，跨宿主非必需——缺失不影响核心分析。
- **模型相关配置**（`config.json` 的 `model_adapter`）在 Claude 环境生效；跨宿主时请改用环境变量或
  `.env`（见下文第五节），保证在 Codex/WorkBuddy 下同样可读。

---

## 五、DeepSeek Vision 分析引擎接入

### 5.1 角色

把 `deepseek-v4-flash-vision-exp`（DeepSeek 官方多模态视觉实验模型）接入为**技能内分析引擎**：
当分析涉及**产品图片理解 / OCR / 产品信息提取 / 文本分析**时调用；未配置 Key 时自动回退到
纯规则引擎（即「模拟分析模式」），**不影响现有功能**。

### 5.2 配置

```bash
cp .env.example .env
# 编辑 .env，填入真实 DEEPSEEK_API_KEY
```

```ini
DEEPSEEK_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxx
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-v4-flash-vision-exp
DEEPSEEK_DETAIL=high
```

> `.env` 已被 `.gitignore` 忽略，**切勿提交真实 Key**。模型对接走 **OpenAI 兼容协议**
> （`POST {base_url}/chat/completions`），仅需 urllib 标准库，无新增第三方依赖。

### 5.3 适配器位置与接口

共享适配器：`.claude/skills/_shared/model_adapter.py`（纯标准库）。关键接口：

```python
from model_adapter import DeepSeekVisionClient
client = DeepSeekVisionClient()          # 自动读取 env/.env/config.json
client.is_available()                    # 是否已配置 Key
client.analyze_text(prompt, system=...)  # 文本分析
client.analyze_image(path_or_url, prompt)# 图片理解/OCR（base64/URL）
client.extract_product_from_image(path)  # 图片→结构化产品字典（供 extractor 使用）
```

命令行直用：

```bash
python .claude/skills/_shared/model_adapter.py --status            # 检查可用性
python .claude/skills/_shared/model_adapter.py --image poster.jpg --prompt "提取产品信息，输出JSON"
python .claude/skills/_shared/model_adapter.py --text "产品描述" --json
```

### 5.4 已接入点

- `unstructured-data-extractor/scripts/extractor.py`：`--image <图片路径>` 直接把产品图交给
  Vision 模型提取结构化信息；无 Key/失败时回退为「缺失必填字段 + 说明」，不中断。
  ```bash
  python .claude/skills/unstructured-data-extractor/scripts/extractor.py --image input/images/海报.jpg -o output/extracted.json
  ```

### 5.5 模型接入事实表

| 项 | 值 |
|----|----|
| 模型 id | `deepseek-v4-flash-vision-exp` |
| Base URL | `https://api.deepseek.com`（OpenAI 兼容） |
| 多模态 | 支持 `image_url`（base64 data URL 或 http(s) URL） |
| 图片 detail | `low` / `high` / `original` / `auto` |
| 限制 | 图片仅在 `user` 消息；请求体 ≤48MiB |
| 第三方渠道 | OpenRouter：`deepseek/deepseek-v4-flash-vision-exp`（base_url `https://openrouter.ai/api/v1`） |

---

## 六、限制与注意事项

1. **工具名来源**：Codex 工具名取自其官方文档/源码；WorkBuddy 部分工具名来自第三方对闭源产品的
   复刻观察，可能随其版本变化，请以实际宿主为准。
2. **WorkBuddy 目录**：未确证其原生挂载 `.claude/skills/`，建议用 `sync_skills.py` 复刻到其技能目录。
3. **增强功能**：`xhs-integration`、`web-competitor-intelligence` 目前为模拟模式，需外部依赖/网络，
   跨宿主的可用性取决于宿主是否提供相应能力。
4. **Windows 编码**：终端打印中文/`⚠` 需 utf-8 stdout（脚本已处理）；若遇乱码可检查终端代码页。
5. **路径历史遗留**：部分命令（如 `analyze-product.md`）引用 `@data/`，而实际数据在 `input/products/`，
   属待统一的历史问题，跨宿主沿用 `input/` 为准。
