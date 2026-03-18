# AI 文本导出工具

一个轻量命令行工具：把 AI 输出文本自动导出成 **PDF / DOCX / TXT / MD / HTML** 文件。

## 功能

- 支持输入来源：
  - `--input` 指定文本文件
  - 或直接使用管道输入（stdin）
- 支持导出格式：`pdf`, `docx`, `txt`, `md`, `html`
- 支持通过后缀自动识别格式（例如输出 `result.pdf`）

## 安装

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 用法

### 1) 从文件导出 PDF

```bash
python ai_text_exporter.py -i ai_output.txt -o result.pdf
```

### 2) 从标准输入导出 DOCX

```bash
echo "这是 AI 输出内容" | python ai_text_exporter.py -o out.docx
```

### 3) 显式指定格式导出 HTML

```bash
python ai_text_exporter.py -i ai_output.txt -o page.any -f html --title "会议纪要"
```

## 参数说明

- `-i, --input`：输入文本路径（可省略，省略时从 stdin 读取）
- `-o, --output`：输出文件路径（必填）
- `-f, --format`：输出格式（可选，不填则按输出后缀自动识别）
- `--title`：文档标题（用于 PDF/HTML）

## 注意

- 导出 PDF 需要 `reportlab`
- 导出 DOCX 需要 `python-docx`
