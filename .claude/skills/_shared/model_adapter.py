"""
多模态视觉模型分析引擎适配器（通用 OpenAI-compatible）
==========================================================
为电商选品技能提供「图片理解 / OCR / 产品信息提取 / 文本分析」能力。

**支持多模型**：通过配置 ``provider`` 或 ``model``+``base_url`` 即可切换，
统一走 OpenAI 兼容协议 ``POST {base_url}/chat/completions``，无需为每个模型
编写专用代码。内置常见模型预置（DeepSeek / Qwen-VL / GLM / MiMo / custom）。

设计原则
--------
- 纯 Python 标准库实现（``urllib``），零外部依赖，保持项目「核心零依赖」承诺。
- 无 API Key / 请求失败时，本模块返回 ``None``，由调用方回退到现有规则引擎，
  保证原有「模拟分析模式」完全不受影响。

配置来源（优先级从高到低）
--------------------------
1. 环境变量：``<PROVIDER>_API_KEY`` / ``<PROVIDER>_BASE_URL`` / ``<PROVIDER>_MODEL``
   （``<PROVIDER>`` 为 ``DEEPSEEK_`` / ``QWEN_`` / ``GLM_`` / ``MIMO_`` 等）
   或通用前缀 ``MODEL_ADAPTER_API_KEY`` / ``MODEL_ADAPTER_BASE_URL`` / ``MODEL_ADAPTER_MODEL``
2. 项目根 ``.env`` 文件
3. ``.claude/config.json`` 的 ``model_adapter`` 段（Claude 为主机时生效）

provider 切换
-------------
- 默认 ``deepseek``。可在 ``.claude/config.json`` 的 ``model_adapter.provider``
  或环境变量 ``MODEL_ADAPTER_PROVIDER`` 中设为 ``qwen`` / ``glm`` / ``custom`` 等。
- ``vision`` 标志标注该模型是否支持图片（如 MiMo 目前为纯文本模型）。

用法
----
.. code-block:: python

    from model_adapter import VisionClient  # DeepSeekVisionClient 为其别名
    client = VisionClient()                # 自动读取 env/.env/config.json
    if client.is_available():
        info = client.analyze_image("poster.jpg", "提取产品名称/价格，输出JSON")
        text = client.analyze_text("总结这段产品描述")

命令行
------
.. code-block:: bash

    python model_adapter.py --status                       # 检查可用性/当前 provider
    python model_adapter.py --image poster.jpg --prompt "提取产品信息，输出JSON"
    python model_adapter.py --text "产品描述文字" --json
    python model_adapter.py --provider qwen --status       # 指定 provider
"""

import os
import io
import sys
import json
import base64
import mimetypes
import urllib.request
import urllib.error
from pathlib import Path
from dataclasses import dataclass, field
from typing import Dict, Any, Optional, List


# --------------------------------------------------------------------------- #
# 内置模型预置（均走 OpenAI 兼容协议）
# --------------------------------------------------------------------------- #
# 说明：mimo-v2.5 为小米多模态模型，默认无预置托管端点，可自部署或自填 base_url。
PROVIDERS: Dict[str, Dict[str, Any]] = {
    "deepseek": {
        "model": "deepseek-v4-flash-vision-exp",
        "base_url": "https://api.deepseek.com",
        "env_prefix": "DEEPSEEK_",
        "vision": True,
    },
    "qwen": {
        "model": "qwen-vl-plus",
        "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
        "env_prefix": "QWEN_",
        "vision": True,
    },
    "glm": {
        "model": "glm-4v",
        "base_url": "https://open.bigmodel.cn/api/paas/v4",
        "env_prefix": "GLM_",
        "vision": True,
    },
    "mimo": {
        "model": "mimo-v2.5",
        "base_url": "https://api.xiaomimimo.com/v1",
        "env_prefix": "MIMO_",
        "vision": True,          # 纯文本，自部署才可用
    },
    "custom": {
        "model": "",
        "base_url": "",
        "env_prefix": "MODEL_ADAPTER_",
        "vision": True,
    },
}

DEFAULT_PROVIDER = "deepseek"
GENERIC_ENV_PREFIX = "MODEL_ADAPTER_"


# --------------------------------------------------------------------------- #
# 配置
# --------------------------------------------------------------------------- #
@dataclass
class ModelConfig:
    """分析引擎配置。"""
    provider: str = DEFAULT_PROVIDER
    model: str = ""
    base_url: str = ""
    api_key: str = ""
    api_key_env: str = GENERIC_ENV_PREFIX + "API_KEY"
    detail: str = "high"          # low / high / original / auto
    max_tokens: int = 2048
    temperature: float = 0.2
    timeout: int = 60
    fallback_to_rules: bool = True
    vision: bool = True

    @property
    def chat_url(self) -> str:
        return self.base_url.rstrip("/") + "/chat/completions"


def _env(*names: str) -> str:
    """返回第一个非空环境变量的值。"""
    for name in names:
        val = os.environ.get(name, "")
        if val:
            return val.strip()
    return ""


def _preset(provider: str) -> Dict[str, Any]:
    return PROVIDERS.get(provider or DEFAULT_PROVIDER, PROVIDERS["custom"])


def _effective_provider() -> str:
    """确定当前 provider：config.json > 环境变量 > 默认。"""
    root = _find_project_root()
    cfg = _read_config_json((root / ".claude" / "config.json") if root else None)
    return (cfg.get("provider") or _env(GENERIC_ENV_PREFIX + "PROVIDER") or DEFAULT_PROVIDER).lower()


# --------------------------------------------------------------------------- #
# 文件/配置读取
# --------------------------------------------------------------------------- #
def _find_project_root(start: Optional[Path] = None) -> Optional[Path]:
    """向上查找包含 .claude 目录的项目根。"""
    current = (start or Path(__file__).resolve()).parent
    for parent in [current] + list(current.parents):
        if (parent / ".claude").exists():
            return parent
    # 退而求其次：返回当前工作目录
    return Path.cwd()


def _read_dotenv(path: Path) -> Dict[str, str]:
    """最简 .env 解析（不引入 python-dotenv 依赖）。"""
    result: Dict[str, str] = {}
    if not path.exists():
        return result
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        value = value.strip().strip('"').strip("'")
        if key.strip():
            result[key.strip()] = value
    return result


def _read_config_json(path: Optional[Path]) -> Dict[str, Any]:
    """读取 config.json 的 model_adapter 段。"""
    if path is None or not path.exists():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data.get("model_adapter", {}) or {}
    except (json.JSONDecodeError, OSError):
        return {}


def _auto_config() -> "ModelConfig":
    """从环境变量 / .env / config.json / provider 预置自动合并配置。"""
    root = _find_project_root()

    provider = _effective_provider()
    preset = _preset(provider)
    prefix = preset.get("env_prefix", GENERIC_ENV_PREFIX)

    platform_cfg = _read_config_json((root / ".claude" / "config.json") if root else None)
    dotenv = _read_dotenv((Path.cwd() / ".env")) if (Path.cwd() / ".env").exists() else {}
    if root and not dotenv:
        dotenv = _read_dotenv((root / ".env"))

    # 环境变量：provider 特定前缀优先，通用前缀兜底
    api_key = _env(prefix + "API_KEY", GENERIC_ENV_PREFIX + "API_KEY")
    model = _env(prefix + "MODEL", GENERIC_ENV_PREFIX + "MODEL")
    base_url = _env(prefix + "BASE_URL", GENERIC_ENV_PREFIX + "BASE_URL")
    detail = _env(prefix + "DETAIL", GENERIC_ENV_PREFIX + "DETAIL")

    # 兜底：.env -> config.json -> provider 预置 -> 默认
    if not api_key:
        api_key = dotenv.get(prefix + "API_KEY") or dotenv.get(GENERIC_ENV_PREFIX + "API_KEY", "")
    if not api_key:
        api_key = platform_cfg.get("api_key", "")

    model = model or dotenv.get(prefix + "MODEL") or platform_cfg.get("model") or preset["model"]
    base_url = base_url or dotenv.get(prefix + "BASE_URL") or platform_cfg.get("base_url") or preset["base_url"]
    detail = detail or platform_cfg.get("detail", "high")

    return ModelConfig(
        provider=provider,
        model=model,
        base_url=base_url,
        api_key=api_key,
        api_key_env=GENERIC_ENV_PREFIX + "API_KEY",
        detail=detail,
        fallback_to_rules=platform_cfg.get("fallback_to_rules", True),
        vision=bool(preset.get("vision", True)),
    )


# --------------------------------------------------------------------------- #
# 客户端
# --------------------------------------------------------------------------- #
class VisionClient:
    """通用 OpenAI-compatible 多模态视觉模型客户端。"""

    def __init__(self, config: Optional[ModelConfig] = None):
        self.config = config or _auto_config()
        self.available = bool(self.config.api_key)

    def is_available(self) -> bool:
        """是否具备可用的 API Key。"""
        return self.available

    def _post(self, payload: Dict[str, Any],
              retries: int = 1) -> Optional[Dict[str, Any]]:
        """向 /chat/completions 发送请求，返回响应 JSON；失败返回 None。"""
        if not self.available:
            return None

        body = json.dumps(payload).encode("utf-8")
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.config.api_key}",
        }
        req = urllib.request.Request(self.config.chat_url, data=body, headers=headers, method="POST")

        last_err: Optional[str] = None
        for attempt in range(retries + 1):
            try:
                with urllib.request.urlopen(req, timeout=self.config.timeout) as resp:
                    raw = resp.read().decode("utf-8", errors="replace")
                    return json.loads(raw)
            except urllib.error.HTTPError as e:
                try:
                    err_body = e.read().decode("utf-8", errors="replace")[:800]
                except Exception:
                    err_body = ""
                last_err = f"HTTP {e.code}: {err_body}"
                # 4xx 不重试（参数/鉴权问题），5xx 重试一次
                if 400 <= e.code < 500:
                    break
            except urllib.error.URLError as e:
                last_err = f"网络错误: {e.reason}"
            except Exception as e:  # noqa: BLE001
                last_err = f"未知错误: {e}"

        self._debug(f"分析引擎请求失败: {last_err}")
        return None

    def _debug(self, msg: str) -> None:
        if os.environ.get("XUANPIN_DEBUG"):
            print(f"[model_adapter] {msg}", file=sys.stderr)

    def _content(self, content: str) -> str:
        r = self._post({
            "model": self.config.model,
            "messages": [{"role": "user", "content": content}],
            "temperature": self.config.temperature,
            "max_tokens": self.config.max_tokens,
        })
        return self._extract_content(r)

    @staticmethod
    def _extract_content(resp: Optional[Dict[str, Any]]) -> Optional[str]:
        if not resp:
            return None
        try:
            return resp["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError):
            return None

    def analyze_text(self, prompt: str, system: Optional[str] = None,
                     json_mode: bool = False) -> Optional[str]:
        """纯文本分析。system 可选；json_mode 时尝试追加 JSON 约束提示。"""
        if not self.available:
            return None

        if system:
            system += "\n\n请只返回可被 json.loads 解析的 JSON 内容。" if json_mode else ""
        else:
            system = ("你是一个电商选品分析助手。请只返回可被 json.loads 解析的 JSON 内容。"
                      if json_mode else "你是一个电商选品分析助手。")

        messages: List[Dict[str, Any]] = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        payload: Dict[str, Any] = {
            "model": self.config.model,
            "messages": messages,
            "temperature": self.config.temperature,
            "max_tokens": self.config.max_tokens,
        }
        if json_mode:
            payload["response_format"] = {"type": "json_object"}

        return self._extract_content(self._post(payload))

    def analyze_image(self, image_path: str, prompt: str,
                      detail: Optional[str] = None) -> Optional[str]:
        """本地图片理解 / OCR（图片以 base64 data URL 传给模型）。"""
        if not self.available:
            return None
        if not self.config.vision:
            self._debug(f"当前 provider '{self.config.provider}' 不支持图片，将返回 None")
            return None

        img_path = Path(image_path)
        if not img_path.exists():
            self._debug(f"图片不存在: {image_path}")
            return None

        mime = mimetypes.guess_type(img_path.name)[0] or "image/jpeg"
        try:
            b64 = base64.b64encode(img_path.read_bytes()).decode("ascii")
        except OSError as e:
            self._debug(f"读取图片失败: {e}")
            return None

        image_url = f"data:{mime};base64,{b64}"
        return self.analyze_image_url(image_url, prompt, detail)

    def analyze_image_url(self, image_url: str, prompt: str,
                          detail: Optional[str] = None) -> Optional[str]:
        """图片（base64 data URL 或 http(s) URL）+ 文本 的多模态请求。"""
        if not self.available:
            return None

        detail = detail or self.config.detail
        content_block: List[Dict[str, Any]] = [
            {
                "type": "image_url",
                "image_url": {"url": image_url, "detail": detail},
            },
            {"type": "text", "text": prompt},
        ]
        payload = {
            "model": self.config.model,
            "messages": [{"role": "user", "content": content_block}],
            "temperature": self.config.temperature,
            "max_tokens": self.config.max_tokens,
        }
        return self._extract_content(self._post(payload))

    def extract_product_from_image(self, image_path: str,
                                   extra_instruction: str = "") -> Optional[Dict[str, Any]]:
        """直接从产品图片提取结构化产品信息（返回 dict）。"""
        base_prompt = (
            "你是电商选品数据标注助手。请仔细观察这张产品图片（宣传图/包装图/海报），"
            "提取产品信息，严格输出一个 JSON 对象，字段如下："
            '{"product_name": "", "category": "", "description": "", "price": 0, '
            '"specifications": {}, "selling_points": [], "manufacturer": {"name": "", "certifications": []}}。'
            "无法确定的值填 null 或空，不要臆造。只输出 JSON，不要解释。"
        )
        if extra_instruction:
            base_prompt += "\n补充要求：" + extra_instruction

        content = self.analyze_image(image_path, base_prompt)
        if content is None:
            return None
        parsed = self._parse_json(content)
        if parsed is None:
            raise ValueError("模型未返回可解析的 JSON")
        return parsed if isinstance(parsed, dict) else None

    @staticmethod
    def _parse_json(text: str) -> Optional[Any]:
        """尽力从模型输出中解析 JSON（含 ```json···``` 代码块、前后杂质）。"""
        if not text:
            return None
        text = text.strip()
        # 去掉 markdown 代码围栏
        if text.startswith("```"):
            text = text.lstrip("`").lstrip("json").rstrip("`").strip()
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            pass
        # 提取第一个 { 到最后一个 } 之间的片段
        start, end = text.find("{"), text.rfind("}")
        if start != -1 and end != -1 and end > start:
            try:
                return json.loads(text[start:end + 1])
            except json.JSONDecodeError:
                return None
        return None


# 向后兼容别名（extractor 等历史调用者仍可用）
DeepSeekVisionClient = VisionClient


# --------------------------------------------------------------------------- #
# 命令行入口
# --------------------------------------------------------------------------- #
def _setup_stdout() -> None:
    if sys.platform == "win32":
        try:
            sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
            sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8")
        except Exception:
            pass


def main() -> int:
    _setup_stdout()
    import argparse

    parser = argparse.ArgumentParser(description="多模态视觉模型分析引擎适配器")
    parser.add_argument("--provider", "-p", choices=list(PROVIDERS.keys()),
                        help="指定模型提供方（deepseek/qwen/glm/mimo/custom）")
    parser.add_argument("--image", "-i", help="本地图片路径")
    parser.add_argument("--image-url", help="图片 URL")
    parser.add_argument("--text", "-t", help="纯文本 prompt")
    parser.add_argument("--system", help="system 提示")
    parser.add_argument("--json", action="store_true", help="要求模型输出 JSON")
    parser.add_argument("--detail", choices=["low", "high", "original", "auto"],
                        help="图片 detail 等级")
    parser.add_argument("--status", action="store_true", help="仅检查可用性")
    parser.add_argument("--providers", action="store_true", help="列出内置 provider")
    args = parser.parse_args()

    if args.providers:
        for name, p in PROVIDERS.items():
            print(f"{name:10s} vision={p['vision']!s:5s} model={p['model'] or '-'}  base={p['base_url'] or '-'}")
        return 0

    client = VisionClient()
    if args.provider:
        client.config = _auto_config_for(args.provider) or client.config

    if args.status:
        print(json.dumps({
            "available": client.is_available(),
            "provider": client.config.provider,
            "model": client.config.model,
            "base_url": client.config.base_url,
            "vision": client.config.vision,
            "detail": client.config.detail,
            "has_api_key": bool(client.config.api_key),
        }, ensure_ascii=False, indent=2))
        return 0

    if args.image:
        detail = args.detail or client.config.detail
        content = client.analyze_image(args.image, args.text or "描述这张图片", detail)
    elif args.image_url:
        detail = args.detail or client.config.detail
        content = client.analyze_image_url(args.image_url, args.text or "描述这张图片", detail)
    elif args.text:
        content = client.analyze_text(args.text, system=args.system, json_mode=args.json)
    else:
        print("请提供 --image / --image-url / --text 参数，或使用 --status")
        return 1

    if content is None:
        print(json.dumps({
            "ok": False,
            "reason": "引擎不可用或请求失败（未配置 API Key 或无 vision 能力，请使用规则回退）",
        }, ensure_ascii=False))
        return 2

    print(content)
    return 0


def _auto_config_for(provider: str) -> Optional[ModelConfig]:
    """按指定 provider 构建配置（用于 CLI --provider 覆盖）。"""
    if provider not in PROVIDERS:
        return None
    from dataclasses import replace
    base = _auto_config()
    preset = PROVIDERS[provider]
    prefix = preset["env_prefix"]
    cfg = replace(
        base,
        provider=provider,
        model=_env(prefix + "MODEL", GENERIC_ENV_PREFIX + "MODEL") or preset["model"],
        base_url=_env(prefix + "BASE_URL", GENERIC_ENV_PREFIX + "BASE_URL") or preset["base_url"],
        api_key=_env(prefix + "API_KEY", GENERIC_ENV_PREFIX + "API_KEY") or base.api_key,
        vision=bool(preset.get("vision", True)),
    )
    return cfg


if __name__ == "__main__":
    sys.exit(main())
