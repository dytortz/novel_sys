# 小说自动化生成系统

给一个主题，自动生成大纲、逐章扩写成正文，最后导出 Markdown 与 Word 两种格式。

一个典型的多步骤编排（Chaining）应用：把"写一本书"拆成"先规划、再写作、最后导出"三个步骤，每步调用一次大模型。

> 示例主题：*林黛玉大战鲁智深* → 生成《绛珠禅杖录》，5 章约 8000 字。

## 功能特性

- **一键生成**：主题 → 大纲 → 逐章正文 → 成书，一条命令完成
- **结构化大纲**：模型返回 JSON，用 Pydantic 校验（标题 / 梗概 / 各章要点），不合法自动重试
- **逐章扩写**：每章带入上一章结尾，保证情节连贯
- **双格式导出**：Markdown 与 Word（.docx），章节自动分页、中文字体已适配
- **容错设计**：清洗 Markdown 代码块围栏、JSON 语法容错、校验失败回喂错误重试
- **模型可换**：兼容 OpenAI 及所有 OpenAI 协议端点（DeepSeek / 阿里百炼 / 智谱 等），换模型只改配置

## 工作原理

```
用户主题
   │
   ├─▶ 1. 规划  generate_outline()
   │        └─ LLM 生成 JSON → 清洗 → Pydantic 校验 →（失败重试）
   │
   ├─▶ 2. 写作  循环每章
   │        └─ LLM（本章要点 + 上一章结尾 500 字）→ 回填正文
   │
   └─▶ 3. 导出  to_markdown() / to_docx()
            └─ output/book.md、output/book.docx
```

## 快速开始

### 1. 准备环境

需要 Python 3.10 及以上（开发环境为 3.12）。

```bash
git clone https://github.com/dytortz/novel_sys.git
cd novel_sys
```

### 2. 创建虚拟环境

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # macOS / Linux
```

### 3. 安装依赖

```bash
pip install -r requirements.txt
```

### 4. 配置 API Key

```bash
copy .env.example .env        # Windows
# cp .env.example .env        # macOS / Linux
```

编辑 `.env`，填入你的 Key：

```ini
OPENAI_API_KEY=sk-your-key-here
OPENAI_BASE_URL=https://api.deepseek.com
MODEL=deepseek-chat
```

> `.env` 已被 `.gitignore` 排除，不会提交到仓库。

### 5. 运行

```bash
python main.py --theme "林黛玉大战鲁智深" --chapters 5 --write 2
```

## 配置项

| 变量 | 说明 | 默认值 |
|---|---|---|
| `OPENAI_API_KEY` | API 密钥 | 无（必填） |
| `OPENAI_BASE_URL` | 接口地址 | `https://api.deepseek.com` |
| `MODEL` | 模型名称 | `deepseek-chat` |
| `OUTPUT_DIR` | 输出目录 | `output` |
| `TEMPERATURE` | 写作温度 | `0.85` |
| `MAX_TOKENS` | 单次生成上限 | `4096` |

常用服务商：

| 服务商 | `OPENAI_BASE_URL` | `MODEL` 示例 |
|---|---|---|
| DeepSeek | `https://api.deepseek.com` | `deepseek-chat` |
| 阿里百炼 | `https://dashscope.aliyuncs.com/compatible-mode/v1` | `qwen-plus` |
| 智谱 | `https://open.bigmodel.cn/api/paas/v4` | `glm-4-plus` |
| OpenAI | `https://api.openai.com/v1` | `gpt-4o-mini` |

## 命令行参数

| 参数 | 必填 | 说明 |
|---|---|---|
| `--theme` | 是 | 小说主题 |
| `--chapters` | 否 | 计划的总章数，默认 10 |
| `--write` | 否 | 实际写作的章数，调试用；不填则全部 |
| `--format` | 否 | `md` / `docx` / `both`，默认 `both` |

示例：

```bash
# 先小规模试跑：生成 6 章大纲，只写前 2 章
python main.py --theme "真假美猴王被如来杀死" --chapters 6 --write 2

# 正式生成：10 章全写，两种格式都导出
python main.py --theme "真假美猴王被如来杀死" --chapters 10
```

## 输出

```
output/
├── book.json     # 完整结构化数据（含每章正文）
├── book.md       # Markdown 版
└── book.docx     # Word 版（章节分页、首行缩进）
```

`book.json` 保存了全部内容，可用于二次加工或续写。

## 项目结构

```
novel_sys/
├── main.py              # CLI 入口，只做参数解析
├── requirements.txt
├── .env.example         # 配置模板
├── src/
│   ├── config.py        # 读取 .env，输出带类型的配置对象
│   ├── schema.py        # 数据契约（Outline / Chapter）+ JSON 清洗
│   ├── prompts.py       # 所有提示词模板
│   ├── llm_client.py    # 模型调用唯一出口（chat / json_mode）
│   ├── pipeline.py      # 编排：规划 → 写作 → 落盘
│   └── exporter.py      # 导出 Markdown / Word
├── tests/
│   └── test_schema.py   # 不联网的单元测试
└── output/              # 生成结果（gitignore）
```

## 测试

```bash
pytest -q
```

测试不调用真实模型，只覆盖 JSON 清洗与结构校验，几秒内跑完，不消耗额度。

## 设计要点

- **单一模型出口**：所有请求都经过 `llm_client.chat()`，换服务商只改 `.env`，业务代码零改动。
- **契约先行**：模型输出先经 `schema.py` 校验，再进入下游。JSON 不合法就把错误回喂给模型重试，避免脏数据污染整本书。
- **上下文控制**：写第 N 章时只带上一章结尾 500 字，而不是全书。否则写到第 10 章时 prompt 会膨胀到上下文上限。
- **调试友好**：核心产物逐级落盘（`outline.json` → `book.json`），失败时可以从中间产物继续，不必重跑。

## 已知限制

- 单线程顺序生成，一本 10 章的书约需数分钟
- 单章长度受 `max_tokens` 限制，超长章节可能被截断
- Windows 下若 `book.docx` 正在 Word/WPS 中打开，导出会因文件占用失败，请先关闭文件
- 导出的 Word 使用「微软雅黑」+ 1.5 倍行距，未提供样式自定义

## 后续计划

- [ ] Gradio Web 界面（手机浏览器可用）
- [ ] `--resume`：从 `book.json` 断点续写
- [ ] 章节字数、生成耗时统计
- [ ] 多模型对比生成

## 说明

本项目用于学习与练习：复习 Python 工程化（虚拟环境、依赖管理、单元测试、Git 工作流），体验用 AI 辅助开发一个完整小系统。

模型生成内容仅供演示，请自行核对事实与版权合规性。
