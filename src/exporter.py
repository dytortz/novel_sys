"""导出层：把内存里的 Outline 落成 Markdown 或 Word。"""

from pathlib import Path

from docx import Document
from docx.oxml.ns import qn
from docx.shared import Pt

from .schema import Outline

FONT = "微软雅黑"
INDENT = Pt(21)  # 首行缩进两个中文字


def to_markdown(outline: Outline, path: Path) -> Path:
    lines = [f"# {outline.title}", ""]
    if outline.synopsis:
        lines += [f"> {outline.synopsis}", ""]
    for ch in outline.chapters:
        lines += [f"## {ch.title}", "", (ch.content or "（未生成）"), ""]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


def _apply_font(run) -> None:
    """中文字体要同时设 ascii 和 eastAsia，否则 Word 里会回落成宋体。"""
    run.font.name = FONT
    run.font.size = Pt(12)
    run._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), FONT)


def to_docx(outline: Outline, path: Path) -> Path:
    doc = Document()

    heading = doc.add_heading(outline.title, level=0)
    for run in heading.runs:
        _apply_font(run)

    if outline.synopsis:
        para = doc.add_paragraph(outline.synopsis)
        for run in para.runs:
            _apply_font(run)

    last = len(outline.chapters) - 1
    for i, ch in enumerate(outline.chapters):
        h2 = doc.add_heading(ch.title, level=1)
        for run in h2.runs:
            _apply_font(run)

        for line in (ch.content or "（未生成）").splitlines():
            if not line.strip():
                continue
            para = doc.add_paragraph(line.strip())
            para.paragraph_format.first_line_indent = INDENT
            para.paragraph_format.line_spacing = 1.5
            for run in para.runs:
                _apply_font(run)

        if i != last:
            doc.add_page_break()  # 每章另起一页

    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        doc.save(path)
    except PermissionError as exc:
        raise SystemExit(
            f"写不了 {path}：这个文件正在被 Word/WPS 打开，请先关闭它再运行。"
        ) from exc
    return path