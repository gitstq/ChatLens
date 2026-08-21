#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ChatLens 单元测试"""

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from chatlens import (
    Message, Conversation, ConversationParser, Analyzer, Exporter,
    estimate_tokens, parse_timestamp, safe_filename, SUPPORTED_PLATFORMS,
)


class TestUtils(unittest.TestCase):
    """工具函数测试"""

    def test_estimate_tokens_chinese(self):
        tokens = estimate_tokens("你好世界，这是一个测试")
        self.assertGreater(tokens, 0)

    def test_estimate_tokens_english(self):
        tokens = estimate_tokens("Hello world, this is a test")
        self.assertGreater(tokens, 0)

    def test_estimate_tokens_empty(self):
        self.assertEqual(estimate_tokens(""), 0)
        self.assertEqual(estimate_tokens(None), 0)

    def test_parse_timestamp_unix(self):
        ts = parse_timestamp(1755667200)
        self.assertIsNotNone(ts)

    def test_parse_timestamp_iso(self):
        ts = parse_timestamp("2026-08-20T12:00:00Z")
        self.assertIsNotNone(ts)

    def test_parse_timestamp_none(self):
        ts = parse_timestamp(None)
        self.assertIsNotNone(ts)

    def test_safe_filename(self):
        self.assertEqual(safe_filename("hello world"), "hello_world")
        self.assertEqual(safe_filename("a/b\\c:d"), "a_b_c_d")
        self.assertEqual(safe_filename(""), "conversation")


class TestMessage(unittest.TestCase):
    """Message 模型测试"""

    def test_create_message(self):
        msg = Message("user", "Hello", 1755667200, "gpt-4")
        self.assertEqual(msg.role, "user")
        self.assertEqual(msg.content, "Hello")
        self.assertEqual(msg.model, "gpt-4")
        self.assertGreater(msg.tokens, 0)

    def test_message_to_dict(self):
        msg = Message("assistant", "Hi there")
        d = msg.to_dict()
        self.assertIn("role", d)
        self.assertIn("content", d)
        self.assertIn("tokens", d)


class TestConversation(unittest.TestCase):
    """Conversation 模型测试"""

    def _make_conversation(self):
        conv = Conversation("test1", "测试对话", "chatgpt")
        conv.add_message(Message("user", "你好", 1755667200))
        conv.add_message(Message("assistant", "你好！有什么可以帮你的？", 1755667300))
        return conv

    def test_conversation_properties(self):
        conv = self._make_conversation()
        self.assertEqual(len(conv.messages), 2)
        self.assertEqual(len(conv.user_messages), 1)
        self.assertEqual(len(conv.assistant_messages), 1)
        self.assertGreater(conv.total_tokens, 0)
        self.assertEqual(conv.duration_seconds, 100)

    def test_conversation_to_dict(self):
        conv = self._make_conversation()
        d = conv.to_dict()
        self.assertEqual(d["id"], "test1")
        self.assertEqual(d["title"], "测试对话")
        self.assertEqual(d["message_count"], 2)
        self.assertIn("messages", d)


class TestConversationParser(unittest.TestCase):
    """解析器测试"""

    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()

    def tearDown(self):
        import shutil
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def _write_file(self, name, content):
        path = os.path.join(self.tmpdir, name)
        Path(path).write_text(content, encoding="utf-8")
        return path

    def test_parse_generic_json(self):
        data = [{
            "title": "测试对话",
            "id": "conv1",
            "messages": [
                {"role": "user", "content": "你好"},
                {"role": "assistant", "content": "你好！"},
            ]
        }]
        path = self._write_file("test.json", json.dumps(data, ensure_ascii=False))
        convs = ConversationParser.parse(path, "generic_json")
        self.assertEqual(len(convs), 1)
        self.assertEqual(len(convs[0].messages), 2)

    def test_parse_markdown(self):
        md = """# 测试

**用户**: 你好

**助手**: 你好！有什么可以帮你的？

**用户**: 谢谢
"""
        path = self._write_file("test.md", md)
        convs = ConversationParser.parse(path, "generic_markdown")
        self.assertGreaterEqual(len(convs), 1)
        self.assertGreater(len(convs[0].messages), 0)

    def test_parse_chatgpt_format(self):
        data = [{
            "id": "chatgpt_001",
            "title": "ChatGPT 测试",
            "create_time": 1755667200,
            "mapping": {
                "m1": {
                    "message": {
                        "author": {"role": "user", "metadata": {}},
                        "content": {"content_type": "text", "parts": ["Hello"]},
                        "create_time": 1755667200
                    }
                },
                "m2": {
                    "message": {
                        "author": {"role": "assistant", "metadata": {"model_slug": "gpt-4"}},
                        "content": {"content_type": "text", "parts": ["Hi!"]},
                        "create_time": 1755667300
                    }
                }
            }
        }]
        path = self._write_file("chatgpt.json", json.dumps(data))
        convs = ConversationParser.parse(path, "chatgpt")
        self.assertEqual(len(convs), 1)
        self.assertEqual(len(convs[0].messages), 2)

    def test_parse_file_not_found(self):
        with self.assertRaises(FileNotFoundError):
            ConversationParser.parse("/nonexistent/file.json")

    def test_auto_detect_platform(self):
        data = [{"title": "test", "messages": [{"role": "user", "content": "hi"}]}]
        path = self._write_file("chatgpt_export.json", json.dumps(data))
        convs = ConversationParser.parse(path, "auto")
        self.assertGreater(len(convs), 0)


class TestAnalyzer(unittest.TestCase):
    """分析引擎测试"""

    def _make_conversations(self):
        conv1 = Conversation("c1", "对话一", "chatgpt")
        conv1.add_message(Message("user", "Python 异步编程", 1755667200))
        conv1.add_message(Message("assistant", "async/await 是 Python 异步编程", 1755667300))
        conv1.add_message(Message("user", "谢谢", 1755667400))

        conv2 = Conversation("c2", "对话二", "claude")
        conv2.add_message(Message("user", "React Hooks", 1755753600))
        conv2.add_message(Message("assistant", "useEffect 依赖数组", 1755753700))

        return [conv1, conv2]

    def test_full_report(self):
        analyzer = Analyzer(self._make_conversations())
        report = analyzer.full_report()
        self.assertIn("overview", report)
        self.assertIn("platform_distribution", report)
        self.assertIn("token_analysis", report)
        self.assertIn("time_analysis", report)
        self.assertIn("keyword_analysis", report)
        self.assertIn("conversation_insights", report)

    def test_overview(self):
        analyzer = Analyzer(self._make_conversations())
        ov = analyzer._overview()
        self.assertEqual(ov["conversation_count"], 2)
        self.assertEqual(ov["total_messages"], 5)
        self.assertEqual(ov["user_messages"], 3)
        self.assertEqual(ov["assistant_messages"], 2)

    def test_platform_distribution(self):
        analyzer = Analyzer(self._make_conversations())
        dist = analyzer._platform_distribution()
        self.assertEqual(len(dist), 2)

    def test_keyword_analysis(self):
        analyzer = Analyzer(self._make_conversations())
        keywords = analyzer._keyword_analysis(top_n=10)
        self.assertIsInstance(keywords, list)
        self.assertLessEqual(len(keywords), 10)

    def test_empty_conversations(self):
        analyzer = Analyzer([])
        report = analyzer.full_report()
        self.assertEqual(report["overview"]["conversation_count"], 0)


class TestExporter(unittest.TestCase):
    """导出器测试"""

    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()
        self.conv = Conversation("c1", "测试导出", "chatgpt")
        self.conv.add_message(Message("user", "你好", 1755667200))
        self.conv.add_message(Message("assistant", "你好！", 1755667300))
        self.conversations = [self.conv]
        self.analysis = Analyzer(self.conversations).full_report()

    def tearDown(self):
        import shutil
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def test_export_json(self):
        path = os.path.join(self.tmpdir, "test.json")
        Exporter.to_json(self.conversations, path)
        self.assertTrue(os.path.exists(path))
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        self.assertEqual(len(data), 1)

    def test_export_markdown(self):
        path = os.path.join(self.tmpdir, "test.md")
        Exporter.to_markdown(self.conversations, path)
        self.assertTrue(os.path.exists(path))
        content = Path(path).read_text(encoding="utf-8")
        self.assertIn("测试导出", content)

    def test_export_csv(self):
        path = os.path.join(self.tmpdir, "test.csv")
        Exporter.to_csv(self.conversations, path)
        self.assertTrue(os.path.exists(path))
        content = Path(path).read_text(encoding="utf-8-sig")
        self.assertIn("对话ID", content)

    def test_export_html_report(self):
        path = os.path.join(self.tmpdir, "test.html")
        Exporter.to_html_report(self.conversations, self.analysis, path)
        self.assertTrue(os.path.exists(path))
        content = Path(path).read_text(encoding="utf-8")
        self.assertIn("ChatLens", content)
        self.assertIn("<html", content)


class TestSupportedPlatforms(unittest.TestCase):
    """平台支持测试"""

    def test_platforms_not_empty(self):
        self.assertGreater(len(SUPPORTED_PLATFORMS), 0)

    def test_major_platforms_present(self):
        for p in ["chatgpt", "claude", "gemini", "deepseek", "doubao", "kimi"]:
            self.assertIn(p, SUPPORTED_PLATFORMS)


if __name__ == "__main__":
    unittest.main(verbosity=2)
