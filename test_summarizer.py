import json
import os
import unittest
from unittest.mock import MagicMock, patch

import summarizer


class TestExtractText(unittest.TestCase):
    def test_extracts_text_and_skips_scripts(self):
        html = (
            "<html><head><style>.x{color:red}</style></head>"
            "<body><h1>标题</h1><script>alert(1)</script>"
            "<p>第一段。</p><p>第二段。</p></body></html>"
        )
        text = summarizer.extract_text_from_html(html)
        self.assertIn("标题", text)
        self.assertIn("第一段。", text)
        self.assertNotIn("alert", text)
        self.assertNotIn("color", text)


class TestPayload(unittest.TestCase):
    def test_build_payload(self):
        payload = summarizer.build_payload("测试文本", "grok-4.7", 3)
        self.assertEqual(payload["model"], "grok-4.7")
        content = payload["messages"][0]["content"]
        self.assertIn("3 条关键要点", content)
        self.assertIn("测试文本", content)

    def test_payload_truncates_long_input(self):
        payload = summarizer.build_payload("字" * 30000, "grok-4.7", 5)
        content = payload["messages"][0]["content"]
        self.assertLess(len(content), 21000)


class TestSummarize(unittest.TestCase):
    def test_summarize_calls_api(self):
        fake_response = MagicMock()
        fake_response.read.return_value = json.dumps(
            {"choices": [{"message": {"content": "摘要\n- 要点一"}}]}
        ).encode("utf-8")
        fake_response.__enter__ = MagicMock(return_value=fake_response)
        fake_response.__exit__ = MagicMock(return_value=False)

        with patch.dict(os.environ, {"XAI_API_KEY": "test-key"}), patch(
            "summarizer.urllib.request.urlopen", return_value=fake_response
        ) as mock_open:
            result = summarizer.summarize("一段中文文本", "grok-4.7")

        self.assertEqual(result, "摘要\n- 要点一")
        request = mock_open.call_args[0][0]
        self.assertEqual(request.full_url, summarizer.API_URL)
        self.assertEqual(request.headers["Authorization"], "Bearer test-key")

    def test_summarize_requires_api_key(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(SystemExit):
                summarizer.summarize("文本", "grok-4.7")


class TestFormat(unittest.TestCase):
    def test_markdown_format(self):
        self.assertEqual(
            summarizer.format_output("摘要", "markdown"), "## 摘要\n\n摘要\n"
        )

    def test_text_format(self):
        self.assertEqual(summarizer.format_output("摘要", "text"), "摘要")


if __name__ == "__main__":
    unittest.main()
