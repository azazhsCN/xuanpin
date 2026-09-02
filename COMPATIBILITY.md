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

## 五、多模态视觉模型分析引擎接入（OpenAI 兼容）

### 5.1 角色

**宿主 agent 环境（默认）**：分析流程由宿主自身的模型驱动——产品图片理解 / OCR / 产品信息提取 /
文本分析**直接由宿主多模态模型完成，无需配置任何外部模型 Key**。例如 `/smart-extract` 让宿主用 Read
看图，`unstructured-data-extractor` 由宿主模型识图。

`_shared/model_adapter.py` 是可选的 **OpenAI-compatible 离线后备引擎**：仅在**无宿主、纯命令行/离线**
场景需要独立视觉分析时启用（`config.json` 的 `model_adapter.enabled` 默认 `false`）。它通过切换
`provider` 支持 DeepSeek / Qwen-VL / GLM / MiMo / custom，用于离线时复用同一份分析能力，**不改变宿主环境下的行为**。

### 5.2 配置

> 宿主环境**无需配置**；以下仅用于**离线后备**（无宿主、纯脚本）场景，默认关闭。

```bash
cp .env.example .env
# 编辑 .env，填入对应 provider 的 API Key
```

选择 provider：在 `.env` 设 `MODEL_ADAPTER_PROVIDER`（deepseek/qwen/glm/mimo/custom），或在
`.claude/config.json` 的 `model_adapter.provider` 设置。默认 `deepseek`。

```ini
MODEL_ADAPTER_PROVIDER=deepseek

# DeepSeek（默认）
DEEPSEEK_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxx
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-v4-flash-vision-exp

# 小米 MiMo（多模态）
# MIMO_API_KEY=xxx
# MIMO_BASE_URL=https://api.xiaomimimo.com/v1
# MIMO_MODEL=mimo-v2.5

# 通义千问 Qwen-VL（DashScope）
# QWEN_API_KEY=sk-xxx
# QWEN_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
# QWEN_MODEL=qwen-vl-plus
```

> `.env` 已被 `.gitignore` 忽略，**切勿提交真实 Key**。模型对接统一走 **OpenAI 兼容协议**
> （`POST {base_url}/chat/completions` + `image_url`），仅需 urllib 标准库，无新增第三方依赖。

### 5.3 适配器位置与接口

共享适配器：`.claude/skills/_shared/model_adapter.py`（纯标准库，通用客户端 `VisionClient`）。关键接口：

```python
from model_adapter import VisionClient   # DeepSeekVisionClient 为其向后兼容别名
client = VisionClient()                   # 自动读取 env/.env/config.json + provider 预置
client.is_available()                     # 是否已配置 Key
client.analyze_text(prompt, system=...)   # 文本分析
client.analyze_image(path_or_url, prompt) # 图片理解/OCR（base64/URL）
client.extract_product_from_image(path)   # 图片→结构化产品字典（供 extractor 使用）
```

命令行直用：

```bash
python .claude/skills/_shared/model_adapter.py --status            # 检查可用性/当前 provider
python .claude/skills/_shared/model_adapter.py --providers         # 列出内置 provider
python .claude/skills/_shared/model_adapter.py --provider qwen --status  # 指定 provider
python .claude/skills/_shared/model_adapter.py --image poster.jpg --prompt "提取产品信息，输出JSON"
python .claude/skills/_shared/model_adapter.py --text "产品描述" --json
```

### 5.4 已接入点

- `unstructured-data-extractor/scripts/extractor.py`：`--image <图片路径>` 直接把产品图交给
  Vision 模型提取结构化信息；无 Key/失败时回退为「缺失必填字段 + 说明」，不中断。
  ```bash
  python .claude/skills/unstructured-data-extractor/scripts/extractor.py --image input/images/海报.jpg -o output/extracted.json
  ```

### 5.5 内置 provider 与事实表

| provider | 模型示例 | OpenAI 兼容 Base URL | 支持图片(vision) | 备注 |
|----------|----------|----------------------|------------------|------|
| `deepseek` | `deepseek-v4-flash-vision-exp` | `https://api.deepseek.com` | ✅ | 默认；多模态视觉实验模型 |
| `qwen` | `qwen-vl-plus`(Qwen-VL 系列) | `https://dashscope.aliyuncs.com/compatible-mode/v1` | ✅ | 阿里云百炼 DashScope |
| `glm` | `glm-4v` | `https://open.bigmodel.cn/api/paas/v4` | ✅ | 智谱 |
| `mimo` | `mimo-v2.5` | `https://api.xiaomimimo.com/v1` | ✅ | 小米多模态模型（base_url 以官方实际为准） |
| `custom` | 任意 | 你自定 | ✅ | `MODEL_ADAPTER_BASE_URL/MODEL` 覆盖 |

> 通用覆盖：`MODEL_ADAPTER_API_KEY` / `MODEL_ADAPTER_BASE_URL` / `MODEL_ADAPTER_MODEL` 可覆盖任意 provider。
> 图片 `detail`：`low` / `high` / `original` / `auto`；部分平台对 base64 图片有大小限制
> （如 DashScope 建议 <7MB）。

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
