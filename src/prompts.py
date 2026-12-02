"""提示词模板：全部集中在这里，方便反复调，不用满项目找字符串。"""

OUTLINE_SYSTEM = (
    "你是资深网络小说策划。你只输出合法 JSON，"
    "不输出解释、不输出 Markdown 代码块、不输出多余文字。"
)

WRITER_SYSTEM = "你是资深中文网络小说写手，文笔流畅，擅长长篇叙事和埋伏笔。"


def outline_prompt(theme: str, n_chapters: int) -> list[dict]:
    user = f"""为下面的主题设计一部小说的骨架，共 {n_chapters} 章。

主题：{theme}

严格按这个 JSON 结构输出，字段名一个字都不能改，chapters 的数量必须正好是 {n_chapters}：
{{
  "title": "书名",
  "synopsis": "150 字以内的故事梗概",
  "chapters": [
    {{"title": "第一章 标题", "summary": "本章 80 字以内的情节要点"}}
  ]
}}"""
    return [
        {"role": "system", "content": OUTLINE_SYSTEM},
        {"role": "user", "content": user},
    ]


def chapter_prompt(
    theme: str,
    book_title: str,
    chapters: list,
    idx: int,
    prev_tail: str,
) -> list[dict]:
    cur = chapters[idx]
    plan = "\n".join(
        f"{i + 1}. {c.title}：{c.summary}" for i, c in enumerate(chapters)
    )
    user = f"""正在写《{book_title}》（主题：{theme}）。

全书章节规划：
{plan}

现在只写第 {idx + 1} 章《{cur.title}》。
本章要点：{cur.summary}
上一章结尾：{prev_tail or "（这是第一章，没有上文）"}

要求：
1. 只输出本章正文，不要输出章节标题，不要任何解释或评论。
2. 1200~2000 字，情节必须承接上一章结尾。
3. 语言流畅，多用对话和动作，少用形容词堆砌。
4. 结尾留一个钩子，让读者想往下看。"""
    return [
        {"role": "system", "content": WRITER_SYSTEM},
        {"role": "user", "content": user},
    ]