"""不联网的单元测试：只测清洗和校验，不调真实模型。"""

import pytest

from src.schema import OutlineError, clean_json, parse_outline


def test_clean_json_strips_fence():
    raw = '好的，结果如下：\n```json\n{"title": "书", "chapters": []}\n```\n希望有帮助'
    out = clean_json(raw)
    assert out.startswith("{") and out.endswith("}")


def test_clean_json_rejects_text():
    with pytest.raises(OutlineError):
        clean_json("我今天不想写小说")


def test_clean_json_rejects_empty():
    with pytest.raises(OutlineError):
        clean_json("   ")


def test_parse_outline_ok():
    raw = (
        '{"title": "真假美猴王", "synopsis": "梗概",'
        ' "chapters": [{"title": "第一章 出场", "summary": "要点"}]}'
    )
    outline = parse_outline(raw)
    assert outline.chapters[0].title == "第一章 出场"
    assert outline.chapters[0].content == ""


def test_parse_outline_rejects_bad_json():
    with pytest.raises(OutlineError):
        parse_outline('{"title": "书", "chapters": [}')


def test_parse_outline_rejects_wrong_shape():
    with pytest.raises(OutlineError):
        parse_outline('{"name": "没有 title 字段"}')