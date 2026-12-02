"""编排层：把「规划 → 写作 → 落盘」串成一条流水线。"""

from pathlib import Path

from . import prompts
from .llm_client import chat
from .schema import Outline, OutlineError, parse_outline

# 写下一章时，只把上一章结尾这么多字带进 prompt，控制 token 消耗
TAIL_CHARS = 500


def generate_outline(theme: str, n_chapters: int = 10, retries: int = 2) -> Outline:
    """主题 → 大纲。JSON 不合法就把错误回喂给模型重试。"""
    messages = prompts.outline_prompt(theme, n_chapters)
    last_err: Exception | None = None

    for _ in range(retries + 1):
        raw = chat(messages, json_mode=True)
        try:
            outline = parse_outline(raw)
            if len(outline.chapters) != n_chapters:
                raise OutlineError(
                    f"章节数应为 {n_chapters}，实际 {len(outline.chapters)}"
                )
            print(f"[ok] 大纲《{outline.title}》，共 {len(outline.chapters)} 章")
            return outline
        except Exception as exc:
            last_err = exc
            print(f"[warn] 大纲不合法：{exc}")
            messages = messages + [
                {"role": "assistant", "content": raw[:3000]},
                {
                    "role": "user",
                    "content": f"上面的 JSON 有问题：{exc}。请重新只输出合法 JSON，不要任何解释。",
                },
            ]

    raise OutlineError(f"多次重试后仍无法生成合法大纲：{last_err}")


def generate_book(
    theme: str,
    n_chapters: int = 10,
    write_chapters: int | None = None,
) -> Outline:
    """主题 → 大纲 → 逐章正文。write_chapters 用于调试：只写前 N 章。"""
    outline = generate_outline(theme, n_chapters)
    limit = len(outline.chapters)
    if write_chapters is not None:
        limit = min(write_chapters, limit)

    prev_tail = ""
    for i in range(limit):
        print(f"[write] 第 {i + 1}/{limit} 章 {outline.chapters[i].title}")
        text = chat(
            prompts.chapter_prompt(theme, outline.title, outline.chapters, i, prev_tail),
            temperature=0.9,
        )
        outline.chapters[i].content = text.strip()
        prev_tail = outline.chapters[i].content[-TAIL_CHARS:]

    return outline


def save_json(outline: Outline, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(outline.model_dump_json(indent=2), encoding="utf-8")
    return path