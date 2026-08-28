"""
DeepSeek Vision 分析引擎适配器
================================
调用 DeepSeek 官方多模态视觉模型 ``deepseek-v4-flash-vision-exp``，
为电商选品技能提供「图片理解 / OCR / 产品信息提取 / 文本分析」能力。

设计原则
--------
- 纯 Python 标准库实现（``urllib``），零外部依赖，保持项目「核心零依赖」承诺。
- DeepSeek 采用 OpenAI 兼容协议：``POST {base_url}/chat/completions``。
- 无 API Key / 请求失败时，本模块返回 ``None``，由调用方回退到现有规则引擎，
  保证原有「模拟分析模式」完全不受影响。

配置来源（优先级从高到低）
--------------------------
1. 环境变量  ``DEEPSEEK_API_KEY`` / ``DEEPSEEK_BASE_URL`` / ``DEEPSEEK_MODEL``
2. 项目根 ``.env`` 文件
3. ``.claude/config.json`` 的 ``model_adapter`` 段（Claude 为主机时生效）

用法
----
.. code-block:: python

    from model_adapter import DeepSeekVisionClient
    client = DeepSeekVisionClient()
    if client.is_available():
        info = client.analyze_image("poster.jpg", "提取产品名称/价格，输出JSON")
        text = client.analyze_text("总结这段产品描述")

命令行
------
.. code-block:: bash

    python model_adapter.py --image poster.jpg --prompt "提取产品信息，输出JSON"
    python model_adapter.py --text "产品描述文字"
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
# 配置
# --------------------------------------------------------------------------- #
@dataclass
class ModelConfig:
    """分析引擎配置。"""
    model: str = "deepseek-v4-flash-vision-exp"
    base_url: str = "https://api.deepseek.com"
    api_key: str = ""
    timeout: int = 60
    detail: str = "high"          # low / high / original / auto
    max_tokens: int = 2048
    temperature: float = 0.2
    fallback_to_rules: bool = True

    @property
    def chat_url(self) -> str:
        return self.base_url.rstrip("/") + "/chat/completions"

    @classmethod
    def from_env(cls) -> "ModelConfig":
        """仅从环境变量构建。"""
        return cls(
            model=os.environ.get("DEEPSEEK_MODEL", cls.model),
            base_url=os.environ.get("DEEPSEEK_BASE_URL", cls.base_url),
            api_key=os.environ.get("DEEPSEEK_API_KEY", ""),
            detail=os.environ.get("DEEPSEEK_DETAIL", cls.detail),
        )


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


@dataclass
class _ConfigSource:
    """标记配置来源于哪一级（用于日志/调试）。"""
    key: str
    source: str = ""


def _auto_config() -> "ModelConfig":
    """从环境变量 / .env / config.json 自动合并配置。"""
    root = _find_project_root()

    platform_cfg = _read_config_json((root / ".claude" / "config.json") if root else None)
    dotenv = _read_dotenv((Path.cwd() / ".env")) or _read_dotenv((root / ".env")) if root else {}

    # 优先级：环境变量 > .env > config.json > 默认值
    merged = ModelConfig.from_env()
    if not merged.api_key:
        merged.api_key = dotenv.get("DEEPSEEK_API_KEY", "")
    if not merged.api_key:
        merged.api_key = platform_cfg.get("api_key", "")
    if not merged.base_url or merged.base_url == ModelConfig.base_url:
        merged.base_url = dotenv.get("DEEPSEEK_BASE_URL", platform_cfg.get("base_url", merged.base_url))
    if not merged.model or merged.model == ModelConfig.model:
        merged.model = dotenv.get("DEEPSEEK_MODEL", platform_cfg.get("model", merged.model))
    if merged.detail == ModelConfig.detail:
        merged.detail = platform_cfg.get("detail", merged.detail)
    merged.fallback_to_rules = platform_cfg.get("fallback_to_rules", merged.fallback_to_rules)
    return merged


# --------------------------------------------------------------------------- #
# 客户端
# --------------------------------------------------------------------------- #
class DeepSeekVisionClient:
    """DeepSeek 多模态视觉模型客户端（OpenAI 兼容）。"""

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
        """本地图片理解 / OCR。图片必须以 base64 data URL 形式传给模型。"""
        if not self.available:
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
        """直接从产品图片提取结构化产品信息（返回 dict）。

        prompt 让模型输出严格 JSON，随后尽力解析；解析失败抛 ValueError。
        """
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

    parser = argparse.ArgumentParser(description="DeepSeek Vision 分析引擎适配器")
    parser.add_argument("--image", "-i", help="本地图片路径")
    parser.add_argument("--image-url", help="图片 URL")
    parser.add_argument("--text", "-t", help="纯文本 prompt")
    parser.add_argument("--system", help="system 提示")
    parser.add_argument("--json", action="store_true", help="要求模型输出 JSON")
    parser.add_argument("--detail", choices=["low", "high", "original", "auto"],
                        help="图片 detail 等级")
    parser.add_argument("--status", action="store_true", help="仅检查可用性")
    args = parser.parse_args()

    client = DeepSeekVisionClient()

    if args.status:
        print(json.dumps({
            "available": client.is_available(),
            "model": client.config.model,
            "base_url": client.config.base_url,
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
            "reason": "引擎不可用或请求失败（无 DEEPSEEK_API_KEY 时请使用规则回退）",
        }, ensure_ascii=False))
        return 2

    print(content)
    return 0


if __name__ == "__main__":
    sys.exit(main())
