"""模型调用层：全项目唯一的出口，换模型只改 .env，不改这里。"""

from functools import lru_cache

from openai import OpenAI

from .config import Settings, load_settings


@lru_cache(maxsize=1)
def _settings() -> Settings:
    return load_settings()


@lru_cache(maxsize=1)
def _client() -> OpenAI:
    s = _settings()
    return OpenAI(api_key=s.api_key, base_url=s.base_url)


def chat(
    messages: list[dict],
    *,
    temperature: float | None = None,
    max_tokens: int | None = None,
    json_mode: bool = False,
) -> str:
    """发一轮对话，返回纯文本。失败直接抛异常，由上层决定是否重试。"""
    s = _settings()
    kwargs = {
        "model": s.model,
        "messages": messages,
        "temperature": s.temperature if temperature is None else temperature,
        "max_tokens": s.max_tokens if max_tokens is None else max_tokens,
    }
    if json_mode:
        kwargs["response_format"] = {"type": "json_object"}

    try:
        resp = _client().chat.completions.create(**kwargs)
    except Exception:
        # 一些第三方兼容端点不支持 response_format，去掉后重试一次
        if "response_format" in kwargs:
            kwargs.pop("response_format")
            resp = _client().chat.completions.create(**kwargs)
        else:
            raise

    content = resp.choices[0].message.content
    if not content or not content.strip():
        raise RuntimeError("模型返回了空内容")
    return content