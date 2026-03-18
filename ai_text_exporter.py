#!/usr/bin/env python3
"""将 AI 输出文本转换为 PDF 或其他常见文档格式的小工具。"""

from __future__ import annotations

import argparse
import html
import sys
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="把 AI 输出文本转换为 PDF / DOCX / TXT / MD / HTML 文件"
    )
    parser.add_argument(
        "--input",
        "-i",
        type=Path,
        help="输入文本文件路径；不提供时默认读取标准输入",
    )
    parser.add_argument(
        "--output",
        "-o",
        type=Path,
        required=True,
        help="输出文件路径（如 result.pdf）",
    )
    parser.add_argument(
        "--format",
        "-f",
        choices=["pdf", "docx", "txt", "md", "html"],
        help="输出格式，不填则根据输出文件后缀自动识别",
    )
    parser.add_argument(
        "--title",
        default="AI 导出文档",
        help="文档标题（用于 PDF/HTML）",
    )
    return parser.parse_args()


def read_input_text(input_path: Path | None) -> str:
    if input_path:
        return input_path.read_text(encoding="utf-8")
    data = sys.stdin.read()
    if not data.strip():
        raise ValueError("未读取到输入文本：请传入 --input 文件，或通过管道传入文本。")
    return data


def detect_format(output_path: Path, fmt: str | None) -> str:
    if fmt:
        return fmt
    suffix = output_path.suffix.lower().lstrip(".")
    if suffix in {"pdf", "docx", "txt", "md", "html"}:
        return suffix
    raise ValueError("无法识别输出格式，请使用 --format 指定。")


def write_pdf(text: str, output_path: Path, title: str) -> None:
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.cidfonts import UnicodeCIDFont
        from reportlab.pdfgen import canvas
    except ImportError as exc:
        raise RuntimeError(
            "缺少 reportlab 依赖。请先执行: pip install reportlab"
        ) from exc

    output_path.parent.mkdir(parents=True, exist_ok=True)

    pdfmetrics.registerFont(UnicodeCIDFont("STSong-Light"))

    c = canvas.Canvas(str(output_path), pagesize=A4)
    width, height = A4
    margin = 50
    y = height - margin

    c.setFont("STSong-Light", 16)
    c.drawString(margin, y, title)
    y -= 30

    c.setFont("STSong-Light", 11)
    line_height = 16

    for raw_line in text.splitlines() or [""]:
        line = raw_line
        while line:
            chunk = line[:70]
            line = line[70:]
            c.drawString(margin, y, chunk)
            y -= line_height
            if y < margin:
                c.showPage()
                c.setFont("STSong-Light", 11)
                y = height - margin
        if raw_line == "":
            y -= line_height
        if y < margin:
            c.showPage()
            c.setFont("STSong-Light", 11)
            y = height - margin

    c.save()


def write_docx(text: str, output_path: Path) -> None:
    try:
        from docx import Document
    except ImportError as exc:
        raise RuntimeError(
            "缺少 python-docx 依赖。请先执行: pip install python-docx"
        ) from exc

    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc = Document()
    for line in text.splitlines():
        doc.add_paragraph(line)
    if not text.strip():
        doc.add_paragraph("")
    doc.save(str(output_path))


def write_txt_or_md(text: str, output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(text, encoding="utf-8")


def write_html(text: str, output_path: Path, title: str) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    escaped = html.escape(text)
    content = f"""<!doctype html>
<html lang=\"zh-CN\">
<head>
  <meta charset=\"utf-8\" />
  <meta name=\"viewport\" content=\"width=device-width, initial-scale=1\" />
  <title>{html.escape(title)}</title>
  <style>
    body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; max-width: 860px; margin: 2rem auto; padding: 0 1rem; }}
    pre {{ white-space: pre-wrap; word-break: break-word; line-height: 1.6; }}
  </style>
</head>
<body>
  <h1>{html.escape(title)}</h1>
  <pre>{escaped}</pre>
</body>
</html>
"""
    output_path.write_text(content, encoding="utf-8")


def main() -> int:
    args = parse_args()
    try:
        text = read_input_text(args.input)
        fmt = detect_format(args.output, args.format)

        if fmt == "pdf":
            write_pdf(text, args.output, args.title)
        elif fmt == "docx":
            write_docx(text, args.output)
        elif fmt in {"txt", "md"}:
            write_txt_or_md(text, args.output)
        elif fmt == "html":
            write_html(text, args.output, args.title)
        else:
            raise ValueError(f"不支持的格式: {fmt}")

        print(f"✅ 已导出: {args.output} ({fmt})")
        return 0
    except Exception as exc:  # pylint: disable=broad-except
        print(f"❌ 导出失败: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
