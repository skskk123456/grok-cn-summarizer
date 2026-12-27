#!/usr/bin/env python3
"""Summarize Chinese text with the Grok API.

Usage:
    export XAI_API_KEY="your-api-key"
    python3 summarizer.py article.txt
    python3 summarizer.py --url https://example.com/article
    cat article.txt | python3 summarizer.py --format markdown
"""

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request
from html.parser import HTMLParser

API_URL = "https://api.x.ai/v1/chat/completions"
DEFAULT_MODEL = "grok-4.7"
MAX_INPUT_CHARS = 20000

PROMPT = """请阅读下面的中文文本，并输出：
1. 一句话摘要
2. {points} 条关键要点（每条一行，以 "- " 开头）

只输出摘要和要点，不要添加额外解释。

文本：
{text}
"""


class TextExtractor(HTMLParser):
    """Extract readable text from an HTML page, skipping scripts/styles."""

    SKIP_TAGS = {"script", "style", "noscript", "svg"}

    def __init__(self) -> None:
        super().__init__()
        self._skip_depth = 0
        self.parts: list[str] = []

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP_TAGS:
            self._skip_depth += 1

    def handle_endtag(self, tag):
        if tag in self.SKIP_TAGS and self._skip_depth > 0:
            self._skip_depth -= 1

    def handle_data(self, data):
        if self._skip_depth == 0:
            text = data.strip()
            if text:
                self.parts.append(text)


def extract_text_from_html(html: str) -> str:
    parser = TextExtractor()
    parser.feed(html)
    return re.sub(r"\n{3,}", "\n\n", "\n".join(parser.parts)).strip()


def fetch_url(url: str) -> str:
    request = urllib.request.Request(
        url, headers={"User-Agent": "grok-cn-summarizer/0.2"}
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            charset = response.headers.get_content_charset() or "utf-8"
            html = response.read().decode(charset, errors="replace")
    except urllib.error.URLError as e:
        raise SystemExit(f"网页读取失败: {e.reason}") from e
    return extract_text_from_html(html)


def read_input(args: argparse.Namespace) -> str:
    if args.url:
        return fetch_url(args.url)
    if args.file:
        with open(args.file, encoding="utf-8") as f:
            return f.read().strip()
    return sys.stdin.read().strip()


def build_payload(text: str, model: str, points: int) -> dict:
    return {
        "model": model,
        "messages": [
            {
                "role": "user",
                "content": PROMPT.format(points=points, text=text[:MAX_INPUT_CHARS]),
            }
        ],
        "temperature": 0.3,
    }


def summarize(text: str, model: str, points: int = 5) -> str:
    api_key = os.environ.get("XAI_API_KEY")
    if not api_key:
        raise SystemExit("请先设置环境变量 XAI_API_KEY")

    request = urllib.request.Request(
        API_URL,
        data=json.dumps(build_payload(text, model, points)).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            data = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        raise SystemExit(f"Grok API 请求失败: HTTP {e.code}") from e
    except urllib.error.URLError as e:
        raise SystemExit(f"网络请求失败: {e.reason}") from e

    return data["choices"][0]["message"]["content"].strip()


def format_output(summary: str, output_format: str) -> str:
    if output_format == "markdown":
        return f"## 摘要\n\n{summary}\n"
    return summary


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="用 Grok API 把中文长文整理成摘要和要点"
    )
    parser.add_argument("file", nargs="?", help="要摘要的文本文件（不填则读标准输入）")
    parser.add_argument("--url", help="要摘要的网页链接")
    parser.add_argument(
        "--model",
        default=os.environ.get("XAI_MODEL", DEFAULT_MODEL),
        help=f"Grok 模型，默认 {DEFAULT_MODEL}（或环境变量 XAI_MODEL）",
    )
    parser.add_argument(
        "--points", type=int, default=5, choices=range(1, 11),
        help="关键要点条数，1-10，默认 5",
    )
    parser.add_argument(
        "--format", choices=["text", "markdown"], default="text",
        help="输出格式，默认 text",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> None:
    args = parse_args(argv)
    text = read_input(args)
    if not text:
        raise SystemExit("没有读到文本，请传入文件、--url 或通过标准输入提供文本")
    print(format_output(summarize(text, args.model, args.points), args.format))


if __name__ == "__main__":
    main()
