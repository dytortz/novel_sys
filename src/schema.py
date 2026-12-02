"""数据契约：模型吐出来的东西必须先通过这里校验，才允许进入下游。"""

import json
import re

from pydantic import BaseModel, Field


class OutlineError(ValueError):
    """大纲内容不合法。"""


class Chapter(BaseModel):
    title: str = Field(min_length=1)
    summary: str = ""
    content: str = ""


class Outline(BaseModel):
    title: str = Field(min_length=1)
    synopsis: str = ""
    chapters: list[Chapter] = Field(min_length=1)


# 匹配 ```json ... ``` 或 ``` ... ``` 围栏
_FENCE = re.compile(r"```(?:json)?\s*(.*?)```", re.S)


def clean_json(text: str) -> str:
    """把模型输出里包着的 JSON 对象剥出来。

    模型常见的三种脏输出：带 ```json 围栏、前面有"好的，这是结果："、
    后面有"希望对你有帮助"。这里全部剥掉，只留 {...}。
    """
    if not text or not text.strip():
        raise OutlineError("模型返回了空内容")

    body = text.strip()

    fenced = _FENCE.search(body)
    if fenced:
        body = fenced.group(1).strip()

    start = body.find("{")
    end = body.rfind("}")
    if start == -1 or end == -1 or end <= start:
        raise OutlineError(f"输出里找不到 JSON 对象，内容是：{body[:200]}")

    return body[start : end + 1]


def parse_outline(text: str) -> Outline:
    """清洗 + 解析 + 结构校验，一步到位。失败抛 OutlineError。"""
    raw = clean_json(text)
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise OutlineError(f"JSON 语法错误：{exc}") from exc
    try:
        return Outline.model_validate(data)
    except Exception as exc:  # pydantic 的 ValidationError
        raise OutlineError(f"结构不符合约定：{exc}") from exc