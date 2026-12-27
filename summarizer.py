#!/usr/bin/env python3
"""Summarize Chinese text with the Grok API.

Usage:
    export XAI_API_KEY="your-api-key"
    python3 summarizer.py article.txt
    cat article.txt | python3 summarizer.py
"""

import json
import os
import sys
import urllib.error
import urllib.request

API_URL = "https://api.x.ai/v1/chat/completions"
DEFAULT_MODEL = "grok-4.7"

PROMPT = """请阅读下面的中文文本，并输出：
1. 一句话摘要
2. 3-5 条关键要点（每条一行，以 "- " 开头）

只输出摘要和要点，不要添加额外解释。

文本：
{text}
"""


def read_input(argv: list[str]) -> str:
    if len(argv) > 1:
        with open(argv[1], encoding="utf-8") as f:
            return f.read().strip()
    return sys.stdin.read().strip()


def summarize(text: str) -> str:
    api_key = os.environ.get("XAI_API_KEY")
    if not api_key:
        raise SystemExit("请先设置环境变量 XAI_API_KEY")

    payload = {
        "model": os.environ.get("XAI_MODEL", DEFAULT_MODEL),
        "messages": [{"role": "user", "content": PROMPT.format(text=text)}],
        "temperature": 0.3,
    }
    request = urllib.request.Request(
        API_URL,
        data=json.dumps(payload).encode("utf-8"),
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


def main() -> None:
    text = read_input(sys.argv)
    if not text:
        raise SystemExit("没有读到文本，请传入文件或通过标准输入提供文本")
    print(summarize(text))


if __name__ == "__main__":
    main()
