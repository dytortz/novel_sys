"""CLI 入口：只做参数解析和调用，不写业务逻辑。"""

import click

from src import exporter, pipeline
from src.config import load_settings


@click.command()
@click.option("--theme", required=True, help="小说主题，例如：真假美猴王被如来杀死")
@click.option("--chapters", default=10, show_default=True, help="计划的总章数")
@click.option(
    "--write",
    "write_chapters",
    type=int,
    default=None,
    help="实际写作的章数，调试时写 2 就只生成前 2 章，默认全部",
)
@click.option(
    "--format",
    "fmt",
    type=click.Choice(["md", "docx", "both"]),
    default="both",
    show_default=True,
    help="导出格式",
)
def run(theme: str, chapters: int, write_chapters: int | None, fmt: str) -> None:
    """给一个主题，自动生成一部小说。"""
    settings = load_settings()
    outline = pipeline.generate_book(theme, chapters, write_chapters)

    pipeline.save_json(outline, settings.output_dir / "book.json")
    print(f"[save] {settings.output_dir / 'book.json'}")

    if fmt in ("md", "both"):
        exporter.to_markdown(outline, settings.output_dir / "book.md")
        print(f"[save] {settings.output_dir / 'book.md'}")

    if fmt in ("docx", "both"):
        exporter.to_docx(outline, settings.output_dir / "book.docx")
        print(f"[save] {settings.output_dir / 'book.docx'}")

    click.echo("全部完成。")


if __name__ == "__main__":
    run()