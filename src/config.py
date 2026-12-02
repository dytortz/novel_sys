"""配置层：只负责读 .env，把字符串变成带类型的配置对象。"""

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

# 项目根目录 = src 的上一级。用绝对路径，避免"在哪个目录下运行"影响结果。
ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")


@dataclass(frozen=True)
class Settings:
    api_key: str
    base_url: str
    model: str
    output_dir: Path
    temperature: float
    max_tokens: int


def load_settings() -> Settings:
    api_key = (os.getenv("OPENAI_API_KEY") or "").strip()
    if not api_key or api_key.startswith("sk-在这里"):
        raise RuntimeError(
            "缺少 OPENAI_API_KEY。请把 .env.example 复制成 .env，"
            "然后把 OPENAI_API_KEY 改成你自己的 key。"
        )
    return Settings(
        api_key=api_key,
        base_url=(os.getenv("OPENAI_BASE_URL") or "https://api.deepseek.com").strip(),
        model=(os.getenv("MODEL") or "deepseek-chat").strip(),
        output_dir=ROOT / (os.getenv("OUTPUT_DIR") or "output"),
        temperature=float(os.getenv("TEMPERATURE") or 0.85),
        max_tokens=int(os.getenv("MAX_TOKENS") or 4096),
    )