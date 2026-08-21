#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ChatLens - AI对话记录智能分析与导出工具
Local-first AI conversation analysis, visualization & export toolkit.
"""

import argparse
import base64
import csv
import hashlib
import html
import io
import json
import os
import re
import sys
import threading
import time
import urllib.parse
import webbrowser
from collections import Counter, defaultdict
from datetime import datetime, timezone
from http.server import HTTPServer, BaseHTTPRequestHandler
from pathlib import Path

__version__ = "1.0.0"
__author__ = "ChatLens Team"

# ---------------------------------------------------------------------------
# 常量与工具函数
# ---------------------------------------------------------------------------

SUPPORTED_PLATFORMS = [
    "chatgpt", "claude", "gemini", "deepseek",
    "doubao", "kimi", "tongyi", "generic_json", "generic_markdown",
]

PLATFORM_LABELS = {
    "chatgpt": "ChatGPT",
    "claude": "Claude",
    "gemini": "Gemini",
    "deepseek": "DeepSeek",
    "doubao": "豆包",
    "kimi": "Kimi",
    "tongyi": "通义千问",
    "generic_json": "通用JSON",
    "generic_markdown": "通用Markdown",
}

STOP_WORDS = set("""
的 了 和 是 在 我 有 与 也 就 不 人 都 一 一个 上 中 大 为 及 着 或 一个
没有 我们 你们 他们 她们 它们 这个 那个 这些 那些 什么 怎么 如何 为什么
可以 可能 因为 所以 但是 然而 而且 并且 或者 如果 虽然 尽管 还是 已经
正在 将要 曾经 一直 总是 经常 有时 偶尔 从来 永远 几乎 大概 大约 也许
the a an and or but if then else when while for of to in on at by with from
is are was were be been being have has had do does did will would shall should
may might can could must this that these those i you he she it we they me him
her us them my your his its our their what which who whom how why where when
not no yes so than too very just also only even still already yet ever never
about into over after before between through during without within along across
""".split())


def estimate_tokens(text: str) -> int:
    """粗略估算 token 数：中文约 1.5 字/token，英文约 4 字符/token。"""
    if not text:
        return 0
    chinese = len(re.findall(r'[\u4e00-\u9fff]', text))
    other = len(text) - chinese
    return int(chinese / 1.5 + other / 4) + 1


def safe_filename(name: str) -> str:
    return re.sub(r'[^\w\-\.]+', '_', name).strip('_')[:80] or "conversation"


def parse_timestamp(ts) -> datetime:
    """兼容多种时间戳格式。"""
    if ts is None:
        return datetime.now(timezone.utc)
    if isinstance(ts, (int, float)):
        if ts > 1e12:
            ts = ts / 1000
        return datetime.fromtimestamp(ts, tz=timezone.utc)
    if isinstance(ts, str):
        for fmt in ("%Y-%m-%dT%H:%M:%S.%fZ", "%Y-%m-%dT%H:%M:%SZ",
                    "%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S%z",
                    "%Y/%m/%d %H:%M:%S"):
            try:
                dt = datetime.strptime(ts, fmt)
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=timezone.utc)
                return dt
            except ValueError:
                continue
        try:
            return datetime.fromisoformat(ts.replace('Z', '+00:00'))
        except (ValueError, AttributeError):
            pass
    return datetime.now(timezone.utc)


# ---------------------------------------------------------------------------
# 对话数据模型
# ---------------------------------------------------------------------------

class Message:
    def __init__(self, role: str, content: str, timestamp=None, model: str = ""):
        self.role = role.lower()
        self.content = content or ""
        self.timestamp = parse_timestamp(timestamp)
        self.model = model or ""
        self.tokens = estimate_tokens(self.content)

    def to_dict(self):
        return {
            "role": self.role,
            "content": self.content,
            "timestamp": self.timestamp.isoformat(),
            "model": self.model,
            "tokens": self.tokens,
        }


class Conversation:
    def __init__(self, conv_id: str = "", title: str = "", platform: str = "generic",
                 messages=None, created_at=None, updated_at=None, model: str = ""):
        self.id = conv_id or hashlib.md5(f"{title}{time.time()}".encode()).hexdigest()[:12]
        self.title = title or "未命名对话"
        self.platform = platform
        self.messages = messages or []
        self.created_at = parse_timestamp(created_at)
        self.updated_at = parse_timestamp(updated_at)
        self.model = model

    def add_message(self, msg: Message):
        self.messages.append(msg)
        if msg.timestamp < self.created_at or self.created_at is None:
            self.created_at = msg.timestamp
        self.updated_at = msg.timestamp

    @property
    def user_messages(self):
        return [m for m in self.messages if m.role == "user"]

    @property
    def assistant_messages(self):
        return [m for m in self.messages if m.role in ("assistant", "model")]

    @property
    def total_tokens(self):
        return sum(m.tokens for m in self.messages)

    @property
    def duration_seconds(self):
        if len(self.messages) < 2:
            return 0
        return int((self.messages[-1].timestamp - self.messages[0].timestamp).total_seconds())

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "platform": self.platform,
            "model": self.model,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "message_count": len(self.messages),
            "total_tokens": self.total_tokens,
            "duration_seconds": self.duration_seconds,
            "messages": [m.to_dict() for m in self.messages],
        }


# ---------------------------------------------------------------------------
# 多平台解析器
# ---------------------------------------------------------------------------

class ConversationParser:
    """将各平台导出数据解析为统一 Conversation 对象。"""

    @staticmethod
    def parse(file_path: str, platform: str = "") -> list:
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"文件不存在: {file_path}")

        text = path.read_text(encoding="utf-8", errors="replace")
        ext = path.suffix.lower()

        # 自动检测平台
        if not platform or platform == "auto":
            platform = ConversationParser._detect_platform(text, ext, path.name)

        parser_map = {
            "chatgpt": ConversationParser._parse_chatgpt,
            "claude": ConversationParser._parse_claude,
            "gemini": ConversationParser._parse_gemini,
            "deepseek": ConversationParser._parse_deepseek,
            "doubao": ConversationParser._parse_doubao,
            "kimi": ConversationParser._parse_kimi,
            "tongyi": ConversationParser._parse_tongyi,
            "generic_json": ConversationParser._parse_generic_json,
            "generic_markdown": ConversationParser._parse_generic_markdown,
        }
        parser = parser_map.get(platform, ConversationParser._parse_generic_json)
        try:
            result = parser(text, path.name)
        except Exception:
            result = []
        # 回退机制：特定平台解析失败时，尝试通用解析器
        if not result and platform not in ("generic_json", "generic_markdown"):
            fallback = ConversationParser._parse_generic_markdown if ext == ".md" else ConversationParser._parse_generic_json
            try:
                result = fallback(text, path.name)
            except Exception:
                result = []
        return result

    @staticmethod
    def _detect_platform(text: str, ext: str, filename: str) -> str:
        name_lower = filename.lower()
        if "chatgpt" in name_lower or "openai" in name_lower:
            return "chatgpt"
        if "claude" in name_lower or "anthropic" in name_lower:
            return "claude"
        if "gemini" in name_lower or "google" in name_lower:
            return "gemini"
        if "deepseek" in name_lower:
            return "deepseek"
        if "doubao" in name_lower or "豆包" in filename:
            return "doubao"
        if "kimi" in name_lower or "moonshot" in name_lower:
            return "kimi"
        if "tongyi" in name_lower or "qwen" in name_lower or "通义" in filename:
            return "tongyi"
        if ext == ".md":
            return "generic_markdown"
        # 尝试从内容检测
        try:
            data = json.loads(text)
            if isinstance(data, list) and data:
                first = data[0]
                if "mapping" in first or "current_node" in first:
                    return "chatgpt"
                if "chat_messages" in first or "conversation_id" in first:
                    return "generic_json"
            if isinstance(data, dict):
                if "conversations" in data:
                    return "generic_json"
        except (json.JSONDecodeError, TypeError):
            pass
        return "generic_json" if ext == ".json" else "generic_markdown"

    @staticmethod
    def _parse_chatgpt(text: str, filename: str) -> list:
        data = json.loads(text)
        if isinstance(data, dict):
            data = [data]
        conversations = []
        for item in data:
            title = item.get("title", "ChatGPT 对话")
            conv_id = item.get("id", "")
            created = item.get("create_time")
            updated = item.get("update_time")
            messages = []
            mapping = item.get("mapping", {})
            # 构建节点链
            nodes = {}
            for nid, node in mapping.items():
                if node and node.get("message"):
                    msg = node["message"]
                    role = msg.get("author", {}).get("role", "")
                    content_parts = msg.get("content", {}).get("parts", [])
                    content = ""
                    for part in content_parts:
                        if isinstance(part, str):
                            content += part
                        elif isinstance(part, dict) and "text" in part:
                            content += part["text"]
                    if role in ("user", "assistant", "system") and content.strip():
                        ts = msg.get("create_time")
                        model = msg.get("author", {}).get("metadata", {}).get("model_slug", "")
                        messages.append(Message(role, content.strip(), ts, model))
            # 按时间排序
            messages.sort(key=lambda m: m.timestamp)
            if messages:
                conv = Conversation(conv_id, title, "chatgpt", messages, created, updated)
                conversations.append(conv)
        return conversations

    @staticmethod
    def _parse_claude(text: str, filename: str) -> list:
        data = json.loads(text)
        if isinstance(data, dict):
            data = data.get("conversations", [data])
        conversations = []
        for item in data:
            title = item.get("name", item.get("title", "Claude 对话"))
            conv_id = item.get("uuid", item.get("id", ""))
            created = item.get("created_at", item.get("created"))
            updated = item.get("updated_at", item.get("updated"))
            chat_messages = item.get("chat_messages", item.get("messages", []))
            messages = []
            for cm in chat_messages:
                role = cm.get("sender", cm.get("role", ""))
                if role == "human":
                    role = "user"
                elif role == "assistant":
                    role = "assistant"
                content = cm.get("text", cm.get("content", ""))
                if isinstance(content, list):
                    content = "".join(c.get("text", "") if isinstance(c, dict) else str(c) for c in content)
                ts = cm.get("created_at", cm.get("timestamp"))
                model = cm.get("model", "")
                if role in ("user", "assistant") and str(content).strip():
                    messages.append(Message(role, str(content).strip(), ts, model))
            messages.sort(key=lambda m: m.timestamp)
            if messages:
                conv = Conversation(conv_id, title, "claude", messages, created, updated)
                conversations.append(conv)
        return conversations

    @staticmethod
    def _parse_gemini(text: str, filename: str) -> list:
        data = json.loads(text)
        if isinstance(data, dict):
            data = data.get("chats", [data])
        conversations = []
        for item in data:
            title = item.get("title", item.get("name", "Gemini 对话"))
            conv_id = item.get("id", "")
            messages = []
            for msg in item.get("messages", []):
                role = msg.get("role", "")
                if role == "model":
                    role = "assistant"
                content = msg.get("content", msg.get("text", ""))
                if isinstance(content, list):
                    content = "".join(c.get("text", "") if isinstance(c, dict) else str(c) for c in content)
                ts = msg.get("timestamp", msg.get("create_time"))
                if role in ("user", "assistant") and str(content).strip():
                    messages.append(Message(role, str(content).strip(), ts))
            if messages:
                conv = Conversation(conv_id, title, "gemini", messages)
                conversations.append(conv)
        return conversations

    @staticmethod
    def _parse_deepseek(text: str, filename: str) -> list:
        return ConversationParser._parse_generic_json(text, filename, "deepseek")

    @staticmethod
    def _parse_doubao(text: str, filename: str) -> list:
        return ConversationParser._parse_generic_json(text, filename, "doubao")

    @staticmethod
    def _parse_kimi(text: str, filename: str) -> list:
        return ConversationParser._parse_generic_json(text, filename, "kimi")

    @staticmethod
    def _parse_tongyi(text: str, filename: str) -> list:
        return ConversationParser._parse_generic_json(text, filename, "tongyi")

    @staticmethod
    def _parse_generic_json(text: str, filename: str, platform: str = "generic") -> list:
        data = json.loads(text)
        conversations = []

        def extract_messages_from_list(msgs, default_platform):
            result = []
            for m in msgs:
                if not isinstance(m, dict):
                    continue
                role = m.get("role", m.get("sender", "")).lower()
                if role in ("human", "user"):
                    role = "user"
                elif role in ("assistant", "model", "bot", "ai"):
                    role = "assistant"
                content = m.get("content", m.get("text", m.get("message", "")))
                if isinstance(content, list):
                    parts = []
                    for c in content:
                        if isinstance(c, dict):
                            parts.append(c.get("text", ""))
                        else:
                            parts.append(str(c))
                    content = "".join(parts)
                ts = m.get("timestamp", m.get("created_at", m.get("time", m.get("create_time"))))
                model = m.get("model", "")
                if role in ("user", "assistant", "system") and str(content).strip():
                    result.append(Message(role, str(content).strip(), ts, model))
            return result

        # 格式1: 对话列表
        if isinstance(data, list):
            for i, item in enumerate(data):
                if not isinstance(item, dict):
                    continue
                title = item.get("title", item.get("name", f"对话 {i+1}"))
                conv_id = str(item.get("id", item.get("conversation_id", f"conv_{i}")))
                created = item.get("created_at", item.get("create_time", item.get("created")))
                updated = item.get("updated_at", item.get("update_time"))
                model = item.get("model", "")
                msgs_raw = item.get("messages", item.get("chat_messages", item.get("conversation", [])))
                msgs = extract_messages_from_list(msgs_raw, platform)
                msgs.sort(key=lambda m: m.timestamp)
                if msgs:
                    conversations.append(Conversation(conv_id, title, platform, msgs, created, updated, model))
        # 格式2: 单对话
        elif isinstance(data, dict):
            if "conversations" in data and isinstance(data["conversations"], list):
                for i, item in enumerate(data["conversations"]):
                    title = item.get("title", item.get("name", f"对话 {i+1}"))
                    conv_id = str(item.get("id", f"conv_{i}"))
                    msgs = extract_messages_from_list(item.get("messages", []), platform)
                    msgs.sort(key=lambda m: m.timestamp)
                    if msgs:
                        conversations.append(Conversation(conv_id, title, platform, msgs))
            else:
                title = data.get("title", data.get("name", filename))
                conv_id = str(data.get("id", "conv_0"))
                created = data.get("created_at", data.get("create_time"))
                updated = data.get("updated_at", data.get("update_time"))
                model = data.get("model", "")
                msgs = extract_messages_from_list(data.get("messages", []), platform)
                msgs.sort(key=lambda m: m.timestamp)
                if msgs:
                    conversations.append(Conversation(conv_id, title, platform, msgs, created, updated, model))
        return conversations

    @staticmethod
    def _parse_generic_markdown(text: str, filename: str) -> list:
        """解析 Markdown 格式的对话记录。
        支持格式: **用户**: ... / **助手**: ... / Human: ... / Assistant: ...
        """
        conversations = []
        messages = []
        current_role = None
        current_content = []
        lines = text.split('\n')

        role_patterns = [
            (r'^\s*#{0,3}\s*\*\*(用户|user|human|我)\*\*[:：]?\s*(.*)', 'user'),
            (r'^\s*#{0,3}\s*\*\*(助手|assistant|ai|bot|模型)\*\*[:：]?\s*(.*)', 'assistant'),
            (r'^\s*(用户|user|human)[:：]\s*(.*)', 'user'),
            (r'^\s*(助手|assistant|ai|bot)[:：]\s*(.*)', 'assistant'),
        ]

        for line in lines:
            matched = False
            for pattern, role in role_patterns:
                m = re.match(pattern, line, re.IGNORECASE)
                if m:
                    if current_role and current_content:
                        messages.append(Message(current_role, '\n'.join(current_content).strip()))
                    current_role = role
                    current_content = [m.group(2)] if m.group(2) else []
                    matched = True
                    break
            if not matched and current_role:
                current_content.append(line)

        if current_role and current_content:
            messages.append(Message(current_role, '\n'.join(current_content).strip()))

        if messages:
            title = Path(filename).stem
            conversations.append(Conversation("", title, "generic_markdown", messages))
        return conversations


# ---------------------------------------------------------------------------
# 分析引擎
# ---------------------------------------------------------------------------

class Analyzer:
    """对话分析引擎，生成统计指标和洞察。"""

    def __init__(self, conversations: list):
        self.conversations = conversations

    def full_report(self) -> dict:
        return {
            "overview": self._overview(),
            "platform_distribution": self._platform_distribution(),
            "token_analysis": self._token_analysis(),
            "time_analysis": self._time_analysis(),
            "keyword_analysis": self._keyword_analysis(),
            "conversation_insights": self._conversation_insights(),
            "model_distribution": self._model_distribution(),
        }

    def _overview(self):
        total_msgs = sum(len(c.messages) for c in self.conversations)
        total_tokens = sum(c.total_tokens for c in self.conversations)
        total_user = sum(len(c.user_messages) for c in self.conversations)
        total_assistant = sum(len(c.assistant_messages) for c in self.conversations)
        return {
            "conversation_count": len(self.conversations),
            "total_messages": total_msgs,
            "total_tokens": total_tokens,
            "user_messages": total_user,
            "assistant_messages": total_assistant,
            "avg_messages_per_conv": round(total_msgs / len(self.conversations), 1) if self.conversations else 0,
            "avg_tokens_per_conv": round(total_tokens / len(self.conversations), 1) if self.conversations else 0,
        }

    def _platform_distribution(self):
        counter = Counter(c.platform for c in self.conversations)
        return [{"platform": PLATFORM_LABELS.get(p, p), "count": c, "tokens": sum(
            conv.total_tokens for conv in self.conversations if conv.platform == p
        )} for p, c in counter.most_common()]

    def _token_analysis(self):
        if not self.conversations:
            return {}
        token_list = [c.total_tokens for c in self.conversations]
        sorted_tokens = sorted(token_list)
        n = len(sorted_tokens)
        return {
            "total": sum(token_list),
            "average": round(sum(token_list) / n, 1),
            "median": sorted_tokens[n // 2] if n % 2 else (sorted_tokens[n // 2 - 1] + sorted_tokens[n // 2]) // 2,
            "max": max(token_list),
            "min": min(token_list),
            "p95": sorted_tokens[int(n * 0.95)] if n > 1 else max(token_list),
            "user_tokens": sum(m.tokens for c in self.conversations for m in c.user_messages),
            "assistant_tokens": sum(m.tokens for c in self.conversations for m in c.assistant_messages),
        }

    def _time_analysis(self):
        if not self.conversations:
            return {}
        hour_counter = Counter()
        weekday_counter = Counter()
        date_counter = Counter()
        durations = []
        for c in self.conversations:
            for m in c.messages:
                hour_counter[m.timestamp.hour] += 1
                weekday_counter[m.timestamp.weekday()] += 1
                date_counter[m.timestamp.strftime("%Y-%m-%d")] += 1
            if c.duration_seconds > 0:
                durations.append(c.duration_seconds)

        weekday_names = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
        return {
            "hourly_distribution": [{"hour": h, "count": hour_counter.get(h, 0)} for h in range(24)],
            "weekday_distribution": [{"day": weekday_names[d], "count": weekday_counter.get(d, 0)} for d in range(7)],
            "daily_distribution": [{"date": d, "count": c} for d, c in sorted(date_counter.items())],
            "avg_duration_seconds": round(sum(durations) / len(durations), 1) if durations else 0,
            "max_duration_seconds": max(durations) if durations else 0,
            "total_duration_seconds": sum(durations),
            "active_days": len(date_counter),
        }

    def _keyword_analysis(self, top_n: int = 50):
        all_text = " ".join(m.content for c in self.conversations for m in c.messages)
        # 中文分词（简易版：按标点和空格切分，提取2-4字词组）
        words = []
        # 英文单词
        words.extend(re.findall(r'[a-zA-Z]{3,}', all_text.lower()))
        # 中文词组（2-4字）
        chinese_chars = re.findall(r'[\u4e00-\u9fff]+', all_text)
        for seg in chinese_chars:
            for length in (2, 3, 4):
                for i in range(len(seg) - length + 1):
                    w = seg[i:i + length]
                    if w not in STOP_WORDS:
                        words.append(w)

        counter = Counter(w for w in words if w not in STOP_WORDS and len(w) >= 2)
        return [{"word": w, "count": c} for w, c in counter.most_common(top_n)]

    def _conversation_insights(self):
        if not self.conversations:
            return []
        sorted_by_tokens = sorted(self.conversations, key=lambda c: c.total_tokens, reverse=True)
        sorted_by_messages = sorted(self.conversations, key=lambda c: len(c.messages), reverse=True)
        insights = []
        if sorted_by_tokens:
            top = sorted_by_tokens[0]
            insights.append({
                "type": "longest_conversation",
                "title": "Token 消耗最多的对话",
                "value": top.title,
                "detail": f"共 {top.total_tokens} tokens, {len(top.messages)} 条消息",
            })
        if sorted_by_messages:
            top = sorted_by_messages[0]
            insights.append({
                "type": "most_messages",
                "title": "消息数最多的对话",
                "value": top.title,
                "detail": f"共 {len(top.messages)} 条消息",
            })
        # 平均回复长度
        assistant_msgs = [m for c in self.conversations for m in c.assistant_messages]
        if assistant_msgs:
            avg_len = sum(len(m.content) for m in assistant_msgs) / len(assistant_msgs)
            insights.append({
                "type": "avg_reply_length",
                "title": "AI 平均回复长度",
                "value": f"{int(avg_len)} 字符",
                "detail": f"基于 {len(assistant_msgs)} 条 AI 回复统计",
            })
        # 提问频率
        user_msgs = [m for c in self.conversations for m in c.user_messages]
        if user_msgs and assistant_msgs:
            ratio = len(assistant_msgs) / len(user_msgs)
            insights.append({
                "type": "reply_ratio",
                "title": "问答比",
                "value": f"{ratio:.2f}",
                "detail": f"每 {len(user_msgs)} 个提问获得 {len(assistant_msgs)} 条回复",
            })
        return insights

    def _model_distribution(self):
        counter = Counter()
        for c in self.conversations:
            if c.model:
                counter[c.model] += 1
            for m in c.messages:
                if m.model:
                    counter[m.model] += 1
        if not counter:
            return []
        return [{"model": m, "count": c} for m, c in counter.most_common(20)]


# ---------------------------------------------------------------------------
# 导出器
# ---------------------------------------------------------------------------

class Exporter:
    """多格式导出器。"""

    @staticmethod
    def to_json(conversations: list, output_path: str):
        data = [c.to_dict() for c in conversations]
        Path(output_path).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        return output_path

    @staticmethod
    def to_markdown(conversations: list, output_path: str):
        lines = ["# AI 对话记录导出\n", f"> 导出时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n",
                 f"> 对话数量: {len(conversations)}\n", "---\n"]
        for i, conv in enumerate(conversations, 1):
            lines.append(f"\n## {i}. {html.escape(conv.title)}\n")
            lines.append(f"- **平台**: {PLATFORM_LABELS.get(conv.platform, conv.platform)}")
            lines.append(f"- **消息数**: {len(conv.messages)}")
            lines.append(f"- **Token 估算**: {conv.total_tokens}")
            lines.append(f"- **创建时间**: {conv.created_at.strftime('%Y-%m-%d %H:%M:%S')}\n")
            for msg in conv.messages:
                role_label = "🧑 用户" if msg.role == "user" else "🤖 助手" if msg.role == "assistant" else f"⚙️ {msg.role}"
                lines.append(f"\n### {role_label}\n")
                lines.append(msg.content)
                lines.append("")
            lines.append("\n---\n")
        Path(output_path).write_text('\n'.join(lines), encoding="utf-8")
        return output_path

    @staticmethod
    def to_csv(conversations: list, output_path: str):
        with open(output_path, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.writer(f)
            writer.writerow(["对话ID", "对话标题", "平台", "消息序号", "角色", "内容", "时间", "Token估算", "模型"])
            for conv in conversations:
                for idx, msg in enumerate(conv.messages, 1):
                    writer.writerow([
                        conv.id, conv.title,
                        PLATFORM_LABELS.get(conv.platform, conv.platform),
                        idx, msg.role, msg.content,
                        msg.timestamp.strftime('%Y-%m-%d %H:%M:%S'),
                        msg.tokens, msg.model,
                    ])
        return output_path

    @staticmethod
    def to_html_report(conversations: list, analysis: dict, output_path: str):
        """生成美观的独立 HTML 分析报告。"""
        conversations_data = json.dumps([
            {"id": c.id, "title": c.title, "platform": PLATFORM_LABELS.get(c.platform, c.platform),
             "message_count": len(c.messages), "total_tokens": c.total_tokens,
             "created_at": c.created_at.strftime('%Y-%m-%d %H:%M'),
             "messages": [m.to_dict() for m in c.messages]}
            for c in conversations
        ], ensure_ascii=False)
        replacements = {
            "__CHATLENS_TITLE__": "ChatLens 对话分析报告",
            "__CHATLENS_GENERATED_AT__": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            "__CHATLENS_VERSION__": __version__,
            "__CHATLENS_OVERVIEW_JSON__": json.dumps(analysis.get("overview", {}), ensure_ascii=False),
            "__CHATLENS_PLATFORM_JSON__": json.dumps(analysis.get("platform_distribution", []), ensure_ascii=False),
            "__CHATLENS_TOKEN_JSON__": json.dumps(analysis.get("token_analysis", {}), ensure_ascii=False),
            "__CHATLENS_TIME_JSON__": json.dumps(analysis.get("time_analysis", {}), ensure_ascii=False),
            "__CHATLENS_KEYWORD_JSON__": json.dumps(analysis.get("keyword_analysis", []), ensure_ascii=False),
            "__CHATLENS_INSIGHTS_JSON__": json.dumps(analysis.get("conversation_insights", []), ensure_ascii=False),
            "__CHATLENS_MODEL_JSON__": json.dumps(analysis.get("model_distribution", []), ensure_ascii=False),
            "__CHATLENS_CONVERSATIONS_JSON__": conversations_data,
        }
        html_content = HTML_TEMPLATE
        for key, value in replacements.items():
            html_content = html_content.replace(key, value)
        Path(output_path).write_text(html_content, encoding="utf-8")
        return output_path


# ---------------------------------------------------------------------------
# HTML 报告模板（内嵌 CSS + JS，零外部依赖）
# ---------------------------------------------------------------------------

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>__CHATLENS_TITLE__</title>
<style>
:root {{
  --bg: #0f1117; --card: #1a1d27; --border: #2a2d3a; --text: #e4e6f0;
  --muted: #8b8fa3; --accent: #6c8cff; --accent2: #a78bfa; --green: #4ade80;
  --orange: #fb923c; --red: #f87171; --yellow: #facc15;
}}
* {{ margin:0; padding:0; box-sizing:border-box; }}
body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Microsoft YaHei', sans-serif;
  background: var(--bg); color: var(--text); line-height:1.6; }}
.container {{ max-width:1200px; margin:0 auto; padding:24px; }}
header {{ text-align:center; padding:40px 0 32px; border-bottom:1px solid var(--border); margin-bottom:32px; }}
header h1 {{ font-size:2.2em; background:linear-gradient(135deg,var(--accent),var(--accent2)); -webkit-background-clip:text; -webkit-text-fill-color:transparent; }}
header .meta {{ color:var(--muted); margin-top:8px; font-size:0.9em; }}
.stats-grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(180px,1fr)); gap:16px; margin-bottom:32px; }}
.stat-card {{ background:var(--card); border:1px solid var(--border); border-radius:12px; padding:20px; text-align:center; }}
.stat-card .value {{ font-size:2em; font-weight:700; color:var(--accent); }}
.stat-card .label {{ color:var(--muted); font-size:0.85em; margin-top:4px; }}
.section {{ background:var(--card); border:1px solid var(--border); border-radius:12px; padding:24px; margin-bottom:24px; }}
.section h2 {{ font-size:1.3em; margin-bottom:16px; display:flex; align-items:center; gap:8px; }}
.bar-chart {{ display:flex; flex-direction:column; gap:8px; }}
.bar-row {{ display:flex; align-items:center; gap:12px; }}
.bar-label {{ width:100px; text-align:right; color:var(--muted); font-size:0.85em; flex-shrink:0; }}
.bar-track {{ flex:1; height:24px; background:var(--bg); border-radius:6px; overflow:hidden; }}
.bar-fill {{ height:100%; background:linear-gradient(90deg,var(--accent),var(--accent2)); border-radius:6px; transition:width .6s; display:flex; align-items:center; padding-left:8px; font-size:0.75em; color:#fff; min-width:30px; }}
.insight-list {{ display:grid; gap:12px; }}
.insight-item {{ background:var(--bg); border-left:3px solid var(--accent); padding:12px 16px; border-radius:0 8px 8px 0; }}
.insight-item .it-title {{ color:var(--muted); font-size:0.8em; }}
.insight-item .it-value {{ font-size:1.1em; font-weight:600; margin:2px 0; }}
.insight-item .it-detail {{ color:var(--muted); font-size:0.85em; }}
.word-cloud {{ display:flex; flex-wrap:wrap; gap:8px; justify-content:center; padding:16px; }}
.word-tag {{ padding:4px 12px; border-radius:20px; background:var(--bg); border:1px solid var(--border); font-size:0.9em; }}
.conv-list {{ display:flex; flex-direction:column; gap:8px; }}
.conv-item {{ background:var(--bg); border:1px solid var(--border); border-radius:8px; padding:16px; cursor:pointer; transition:border-color .2s; }}
.conv-item:hover {{ border-color:var(--accent); }}
.conv-item .conv-title {{ font-weight:600; margin-bottom:4px; }}
.conv-item .conv-meta {{ color:var(--muted); font-size:0.8em; display:flex; gap:16px; flex-wrap:wrap; }}
.conv-detail {{ display:none; margin-top:12px; padding-top:12px; border-top:1px solid var(--border); }}
.conv-detail.open {{ display:block; }}
.msg {{ margin-bottom:12px; }}
.msg-role {{ font-size:0.8em; font-weight:600; margin-bottom:4px; }}
.msg-role.user {{ color:var(--green); }}
.msg-role.assistant {{ color:var(--accent); }}
.msg-content {{ background:var(--card); padding:10px 14px; border-radius:8px; font-size:0.9em; white-space:pre-wrap; word-break:break-word; max-height:300px; overflow-y:auto; }}
footer {{ text-align:center; padding:32px 0; color:var(--muted); font-size:0.85em; border-top:1px solid var(--border); margin-top:32px; }}
.tabs {{ display:flex; gap:8px; margin-bottom:16px; flex-wrap:wrap; }}
.tab {{ padding:6px 16px; border-radius:6px; background:var(--bg); border:1px solid var(--border); cursor:pointer; font-size:0.85em; }}
.tab.active {{ background:var(--accent); border-color:var(--accent); color:#fff; }}
@media(max-width:640px) {{ .stats-grid {{ grid-template-columns:repeat(2,1fr); }} header h1 {{ font-size:1.6em; }} }}
</style>
</head>
<body>
<div class="container">
<header>
  <h1>🔍 ChatLens 对话分析报告</h1>
  <div class="meta">生成时间: __CHATLENS_GENERATED_AT__ · ChatLens v__CHATLENS_VERSION__</div>
</header>

<div class="stats-grid" id="overviewStats"></div>

<div class="section">
  <h2>💡 关键洞察</h2>
  <div class="insight-list" id="insights"></div>
</div>

<div class="section">
  <h2>📊 平台分布</h2>
  <div class="bar-chart" id="platformChart"></div>
</div>

<div class="section">
  <h2>⏰ 活跃时间分析</h2>
  <div class="tabs">
    <div class="tab active" data-tab="hourly">按小时</div>
    <div class="tab" data-tab="weekday">按星期</div>
    <div class="tab" data-tab="daily">按日期</div>
  </div>
  <div class="bar-chart" id="timeChart"></div>
</div>

<div class="section">
  <h2>🔤 高频关键词</h2>
  <div class="word-cloud" id="wordCloud"></div>
</div>

<div class="section">
  <h2>🤖 模型分布</h2>
  <div class="bar-chart" id="modelChart"></div>
</div>

<div class="section">
  <h2>📝 对话列表 <span style="font-size:0.7em;color:var(--muted);font-weight:normal;">点击展开详情</span></h2>
  <div class="conv-list" id="convList"></div>
</div>

<footer>
  <p>由 ChatLens v__CHATLENS_VERSION__ 生成 · 本地离线分析 · 数据不上传</p>
</footer>
</div>

<script>
const overview = __CHATLENS_OVERVIEW_JSON__;
const platforms = __CHATLENS_PLATFORM_JSON__;
const tokens = __CHATLENS_TOKEN_JSON__;
const timeData = __CHATLENS_TIME_JSON__;
const keywords = __CHATLENS_KEYWORD_JSON__;
const insights = __CHATLENS_INSIGHTS_JSON__;
const models = __CHATLENS_MODEL_JSON__;
const conversations = __CHATLENS_CONVERSATIONS_JSON__;

// Overview stats
const statDefs = [
  ['对话数', overview.conversation_count],
  ['总消息数', overview.total_messages],
  ['总Token估算', overview.total_tokens],
  ['用户提问', overview.user_messages],
  ['AI回复', overview.assistant_messages],
  ['平均消息/对话', overview.avg_messages_per_conv],
  ['平均Token/对话', overview.avg_tokens_per_conv],
  ['平均回复时长(s)', timeData.avg_duration_seconds || 0],
];
document.getElementById('overviewStats').innerHTML = statDefs.map(([l,v]) =>
  `<div class="stat-card"><div class="value">${v}</div><div class="label">${l}</div></div>`
).join('');

// Insights
document.getElementById('insights').innerHTML = insights.map(i =>
  `<div class="insight-item"><div class="it-title">${i.title}</div><div class="it-value">${i.value}</div><div class="it-detail">${i.detail}</div></div>`
).join('');

// Platform chart
function renderBarChart(containerId, data, labelKey, valueKey, maxVal) {{
  const max = maxVal || Math.max(...data.map(d => d[valueKey]), 1);
  document.getElementById(containerId).innerHTML = data.map(d =>
    `<div class="bar-row"><div class="bar-label">${d[labelKey]}</div><div class="bar-track"><div class="bar-fill" style="width:${(d[valueKey]/max*100).toFixed(1)}%">${d[valueKey]}</div></div></div>`
  ).join('');
}}
renderBarChart('platformChart', platforms, 'platform', 'count');

// Time chart
let currentTimeTab = 'hourly';
function renderTimeChart() {{
  let data = [];
  if (currentTimeTab === 'hourly') {{
    data = timeData.hourly_distribution.map(d => ({{label: d.hour + '时', count: d.count}}));
  }} else if (currentTimeTab === 'weekday') {{
    data = timeData.weekday_distribution.map(d => ({{label: d.day, count: d.count}}));
  }} else {{
    data = (timeData.daily_distribution || []).slice(-30).map(d => ({{label: d.date.slice(5), count: d.count}}));
  }}
  renderBarChart('timeChart', data, 'label', 'count');
}}
renderTimeChart();
document.querySelectorAll('.tab').forEach(tab => {{
  tab.addEventListener('click', () => {{
    document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
    tab.classList.add('active');
    currentTimeTab = tab.dataset.tab;
    renderTimeChart();
  }});
}});

// Word cloud
const maxCount = Math.max(...keywords.map(k => k.count), 1);
document.getElementById('wordCloud').innerHTML = keywords.map(k => {{
  const size = 0.8 + (k.count / maxCount) * 1.2;
  const opacity = 0.5 + (k.count / maxCount) * 0.5;
  return `<span class="word-tag" style="font-size:${size}em;opacity:${opacity}">${{k.word}} <small style="color:var(--muted)">${{k.count}}</small></span>`;
}}).join('');

// Model chart
if (models.length) {{
  renderBarChart('modelChart', models, 'model', 'count');
}} else {{
  document.getElementById('modelChart').innerHTML = '<p style="color:var(--muted)">未检测到模型信息</p>';
}}

// Conversation list
document.getElementById('convList').innerHTML = conversations.map((c, i) =>
  `<div class="conv-item" onclick="toggleConv(${i})">
    <div class="conv-title">${{i+1}}. ${{c.title}}</div>
    <div class="conv-meta"><span>📱 ${{c.platform}}</span><span>💬 ${{c.message_count}} 条</span><span>🔢 ${{c.total_tokens}} tokens</span><span>🕐 ${{c.created_at}}</span></div>
    <div class="conv-detail" id="conv-${{i}}">${{c.messages.map(m =>
      `<div class="msg"><div class="msg-role ${{m.role}}">${{m.role === 'user' ? '🧑 用户' : m.role === 'assistant' ? '🤖 助手' : m.role}}</div><div class="msg-content">${{m.content}}</div></div>`
    ).join('')}}</div>
  </div>`
).join('');

function toggleConv(i) {{
  document.getElementById('conv-' + i).classList.toggle('open');
}}
</script>
</body>
</html>"""


# ---------------------------------------------------------------------------
# Web 服务器（本地 UI）
# ---------------------------------------------------------------------------

class ChatLensHandler(BaseHTTPRequestHandler):
    conversations_store = []
    analysis_store = None

    def _send_json(self, data, status=200):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def _send_html(self, html_content, status=200):
        body = html_content.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        if path == "/" or path == "/index.html":
            self._send_html(WEB_UI)
        elif path == "/api/conversations":
            self._send_json([c.to_dict() for c in self.conversations_store])
        elif path == "/api/analysis":
            if self.analysis_store is None:
                self.analysis_store = Analyzer(self.conversations_store).full_report()
            self._send_json(self.analysis_store)
        elif path == "/api/overview":
            if self.analysis_store is None:
                self.analysis_store = Analyzer(self.conversations_store).full_report()
            self._send_json(self.analysis_store.get("overview", {}))
        elif path == "/api/platforms":
            self._send_json(SUPPORTED_PLATFORMS)
        else:
            self._send_json({"error": "Not found"}, 404)

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        content_length = int(self.headers.get("Content-Length", 0))

        if path == "/api/upload":
            # 接收文件上传（base64 编码）
            try:
                body = json.loads(self.rfile.read(content_length).decode("utf-8"))
                filename = body.get("filename", "upload.json")
                content_b64 = body.get("content", "")
                platform = body.get("platform", "auto")
                file_bytes = base64.b64decode(content_b64)
                # 保存临时文件
                tmp_path = Path("/tmp") / f"chatlens_{int(time.time())}_{safe_filename(filename)}"
                tmp_path.write_bytes(file_bytes)
                convs = ConversationParser.parse(str(tmp_path), platform)
                self.conversations_store.extend(convs)
                self.analysis_store = None  # 重置分析
                tmp_path.unlink(missing_ok=True)
                self._send_json({"success": True, "parsed": len(convs), "total": len(self.conversations_store)})
            except Exception as e:
                self._send_json({"success": False, "error": str(e)}, 400)
        elif path == "/api/export":
            try:
                body = json.loads(self.rfile.read(content_length).decode("utf-8"))
                fmt = body.get("format", "html")
                if not self.conversations_store:
                    self._send_json({"success": False, "error": "没有可导出的对话数据"}, 400)
                    return
                analysis = Analyzer(self.conversations_store).full_report()
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                if fmt == "html":
                    out = f"/tmp/chatlens_report_{timestamp}.html"
                    Exporter.to_html_report(self.conversations_store, analysis, out)
                elif fmt == "markdown":
                    out = f"/tmp/chatlens_export_{timestamp}.md"
                    Exporter.to_markdown(self.conversations_store, out)
                elif fmt == "json":
                    out = f"/tmp/chatlens_export_{timestamp}.json"
                    Exporter.to_json(self.conversations_store, out)
                elif fmt == "csv":
                    out = f"/tmp/chatlens_export_{timestamp}.csv"
                    Exporter.to_csv(self.conversations_store, out)
                else:
                    self._send_json({"success": False, "error": f"不支持的格式: {fmt}"}, 400)
                    return
                with open(out, "rb") as f:
                    file_data = base64.b64encode(f.read()).decode("utf-8")
                self._send_json({"success": True, "filename": Path(out).name, "content": file_data, "format": fmt})
                Path(out).unlink(missing_ok=True)
            except Exception as e:
                self._send_json({"success": False, "error": str(e)}, 400)
        elif path == "/api/clear":
            self.conversations_store = []
            self.analysis_store = None
            self._send_json({"success": True})
        else:
            self._send_json({"error": "Not found"}, 404)

    def log_message(self, format, *args):
        pass  # 静默日志


# ---------------------------------------------------------------------------
# Web UI 模板
# ---------------------------------------------------------------------------

WEB_UI = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>ChatLens - AI对话智能分析</title>
<style>
:root {{
  --bg: #0f1117; --card: #1a1d27; --border: #2a2d3a; --text: #e4e6f0;
  --muted: #8b8fa3; --accent: #6c8cff; --accent2: #a78bfa; --green: #4ade80;
  --orange: #fb923c; --red: #f87171;
}}
* {{ margin:0; padding:0; box-sizing:border-box; }}
body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Microsoft YaHei', sans-serif;
  background: var(--bg); color: var(--text); min-height:100vh; }}
.container {{ max-width:1400px; margin:0 auto; padding:20px; }}
header {{ display:flex; justify-content:space-between; align-items:center; padding:16px 0; border-bottom:1px solid var(--border); margin-bottom:24px; flex-wrap:wrap; gap:12px; }}
.logo {{ font-size:1.5em; font-weight:700; background:linear-gradient(135deg,var(--accent),var(--accent2)); -webkit-background-clip:text; -webkit-text-fill-color:transparent; }}
.logo span {{ font-size:0.6em; color:var(--muted); -webkit-text-fill-color:var(--muted); margin-left:8px; }}
.actions {{ display:flex; gap:8px; flex-wrap:wrap; }}
.btn {{ padding:8px 18px; border-radius:8px; border:1px solid var(--border); background:var(--card); color:var(--text); cursor:pointer; font-size:0.9em; transition:all .2s; }}
.btn:hover {{ border-color:var(--accent); }}
.btn.primary {{ background:var(--accent); border-color:var(--accent); color:#fff; }}
.btn.primary:hover {{ background:#5a7aee; }}
.btn:disabled {{ opacity:0.5; cursor:not-allowed; }}
.upload-zone {{ border:2px dashed var(--border); border-radius:12px; padding:48px; text-align:center; cursor:pointer; transition:all .2s; margin-bottom:24px; }}
.upload-zone:hover, .upload-zone.dragover {{ border-color:var(--accent); background:rgba(108,140,255,0.05); }}
.upload-zone .icon {{ font-size:3em; margin-bottom:12px; }}
.upload-zone .hint {{ color:var(--muted); font-size:0.9em; }}
.platform-select {{ margin-top:12px; }}
.platform-select select {{ padding:6px 12px; border-radius:6px; background:var(--card); border:1px solid var(--border); color:var(--text); }}
.stats-grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(160px,1fr)); gap:12px; margin-bottom:24px; }}
.stat-card {{ background:var(--card); border:1px solid var(--border); border-radius:10px; padding:16px; text-align:center; }}
.stat-card .value {{ font-size:1.8em; font-weight:700; color:var(--accent); }}
.stat-card .label {{ color:var(--muted); font-size:0.8em; margin-top:4px; }}
.grid-2 {{ display:grid; grid-template-columns:1fr 1fr; gap:16px; margin-bottom:24px; }}
@media(max-width:900px) {{ .grid-2 {{ grid-template-columns:1fr; }} }}
.panel {{ background:var(--card); border:1px solid var(--border); border-radius:12px; padding:20px; }}
.panel h3 {{ margin-bottom:14px; font-size:1.1em; display:flex; align-items:center; gap:6px; }}
.bar-row {{ display:flex; align-items:center; gap:10px; margin-bottom:6px; }}
.bar-label {{ width:90px; text-align:right; color:var(--muted); font-size:0.8em; flex-shrink:0; }}
.bar-track {{ flex:1; height:20px; background:var(--bg); border-radius:4px; overflow:hidden; }}
.bar-fill {{ height:100%; background:linear-gradient(90deg,var(--accent),var(--accent2)); border-radius:4px; display:flex; align-items:center; padding-left:6px; font-size:0.7em; color:#fff; min-width:24px; }}
.word-cloud {{ display:flex; flex-wrap:wrap; gap:6px; justify-content:center; padding:8px; }}
.word-tag {{ padding:3px 10px; border-radius:16px; background:var(--bg); border:1px solid var(--border); font-size:0.85em; }}
.insight-item {{ background:var(--bg); border-left:3px solid var(--accent); padding:10px 14px; border-radius:0 8px 8px 0; margin-bottom:8px; }}
.insight-item .it-title {{ color:var(--muted); font-size:0.75em; }}
.insight-item .it-value {{ font-weight:600; margin:2px 0; }}
.insight-item .it-detail {{ color:var(--muted); font-size:0.8em; }}
.conv-table {{ width:100%; border-collapse:collapse; font-size:0.85em; }}
.conv-table th, .conv-table td {{ padding:8px 12px; text-align:left; border-bottom:1px solid var(--border); }}
.conv-table th {{ color:var(--muted); font-weight:500; font-size:0.8em; }}
.conv-table tr:hover {{ background:rgba(108,140,255,0.05); }}
.empty-state {{ text-align:center; padding:60px 20px; color:var(--muted); }}
.empty-state .icon {{ font-size:4em; margin-bottom:16px; }}
.toast {{ position:fixed; bottom:24px; right:24px; padding:12px 20px; border-radius:8px; background:var(--card); border:1px solid var(--border); box-shadow:0 4px 20px rgba(0,0,0,0.3); z-index:1000; opacity:0; transform:translateY(20px); transition:all .3s; }}
.toast.show {{ opacity:1; transform:translateY(0); }}
.toast.success {{ border-left:3px solid var(--green); }}
.toast.error {{ border-left:3px solid var(--red); }}
.loading {{ display:inline-block; width:16px; height:16px; border:2px solid var(--border); border-top-color:var(--accent); border-radius:50%; animation:spin .8s linear infinite; }}
@keyframes spin {{ to {{ transform:rotate(360deg); }} }}
</style>
</head>
<body>
<div class="container">
<header>
  <div class="logo">🔍 ChatLens <span>v1.0.0</span></div>
  <div class="actions">
    <button class="btn" onclick="clearAll()">🗑️ 清空</button>
    <button class="btn" onclick="exportData('html')" disabled id="btnHtml">📄 导出HTML报告</button>
    <button class="btn" onclick="exportData('markdown')" disabled id="btnMd">📝 导出Markdown</button>
    <button class="btn" onclick="exportData('json')" disabled id="btnJson">📋 导出JSON</button>
    <button class="btn" onclick="exportData('csv')" disabled id="btnCsv">📊 导出CSV</button>
  </div>
</header>

<div class="upload-zone" id="uploadZone" onclick="document.getElementById('fileInput').click()">
  <div class="icon">📁</div>
  <div><strong>拖拽文件到此处</strong> 或 <strong>点击选择文件</strong></div>
  <div class="hint">支持 JSON / Markdown 格式 · ChatGPT / Claude / Gemini / DeepSeek / 豆包 / Kimi / 通义千问</div>
  <div class="platform-select">
    <select id="platformSelect">
      <option value="auto">🔄 自动检测平台</option>
      <option value="chatgpt">ChatGPT</option>
      <option value="claude">Claude</option>
      <option value="gemini">Gemini</option>
      <option value="deepseek">DeepSeek</option>
      <option value="doubao">豆包</option>
      <option value="kimi">Kimi</option>
      <option value="tongyi">通义千问</option>
      <option value="generic_json">通用JSON</option>
      <option value="generic_markdown">通用Markdown</option>
    </select>
  </div>
  <input type="file" id="fileInput" accept=".json,.md,.txt" multiple style="display:none" onchange="handleFiles(this.files)">
</div>

<div id="emptyState" class="empty-state">
  <div class="icon">📊</div>
  <h3>暂无数据</h3>
  <p style="margin-top:8px">上传 AI 对话记录文件，开始智能分析</p>
</div>

<div id="dashboard" style="display:none">
  <div class="stats-grid" id="statsGrid"></div>
  <div class="grid-2">
    <div class="panel">
      <h3>📱 平台分布</h3>
      <div id="platformChart"></div>
    </div>
    <div class="panel">
      <h3>💡 关键洞察</h3>
      <div id="insights"></div>
    </div>
  </div>
  <div class="grid-2">
    <div class="panel">
      <h3>⏰ 活跃时段（按小时）</h3>
      <div id="hourlyChart"></div>
    </div>
    <div class="panel">
      <h3>🔤 高频关键词</h3>
      <div class="word-cloud" id="wordCloud"></div>
    </div>
  </div>
  <div class="panel" style="margin-bottom:24px">
    <h3>📝 对话列表</h3>
    <div style="overflow-x:auto">
      <table class="conv-table">
        <thead><tr><th>#</th><th>标题</th><th>平台</th><th>消息数</th><th>Token估算</th><th>创建时间</th></tr></thead>
        <tbody id="convTableBody"></tbody>
      </table>
    </div>
  </div>
</div>
</div>

<div class="toast" id="toast"></div>

<script>
let hasData = false;

const uploadZone = document.getElementById('uploadZone');
uploadZone.addEventListener('dragover', e => {{ e.preventDefault(); uploadZone.classList.add('dragover'); }});
uploadZone.addEventListener('dragleave', () => uploadZone.classList.remove('dragover'));
uploadZone.addEventListener('drop', e => {{ e.preventDefault(); uploadZone.classList.remove('dragover'); handleFiles(e.dataTransfer.files); }});

function showToast(msg, type='success') {{
  const t = document.getElementById('toast');
  t.textContent = msg;
  t.className = 'toast show ' + type;
  setTimeout(() => t.classList.remove('show'), 3000);
}}

async function handleFiles(files) {{
  if (!files || files.length === 0) return;
  const platform = document.getElementById('platformSelect').value;
  for (const file of files) {{
    try {{
      const reader = new FileReader();
      const content = await new Promise((resolve, reject) => {{
        reader.onload = e => resolve(e.target.result);
        reader.onerror = reject;
        reader.readAsDataURL(file);
      }});
      const base64 = content.split(',')[1];
      const resp = await fetch('/api/upload', {{
        method: 'POST',
        headers: {{ 'Content-Type': 'application/json' }},
        body: JSON.stringify({{ filename: file.name, content: base64, platform }})
      }});
      const data = await resp.json();
      if (data.success) {{
        showToast(`已解析 ${{data.parsed}} 个对话，共 ${{data.total}} 个`);
      }} else {{
        showToast(`解析失败: ${{data.error}}`, 'error');
      }}
    }} catch (e) {{
      showToast(`上传错误: ${{e.message}}`, 'error');
    }}
  }}
  await loadDashboard();
}}

async function loadDashboard() {{
  try {{
    const [convResp, analysisResp] = await Promise.all([
      fetch('/api/conversations'),
      fetch('/api/analysis')
    ]);
    const conversations = await convResp.json();
    const analysis = await analysisResp.json();
    if (conversations.length === 0) {{
      document.getElementById('emptyState').style.display = 'block';
      document.getElementById('dashboard').style.display = 'none';
      hasData = false;
      updateExportButtons();
      return;
    }}
    hasData = true;
    updateExportButtons();
    document.getElementById('emptyState').style.display = 'none';
    document.getElementById('dashboard').style.display = 'block';

    const ov = analysis.overview || {{}};
    const stats = [
      ['对话数', ov.conversation_count],
      ['总消息', ov.total_messages],
      ['总Token', ov.total_tokens],
      ['用户提问', ov.user_messages],
      ['AI回复', ov.assistant_messages],
      ['平均消息/对话', ov.avg_messages_per_conv],
    ];
    document.getElementById('statsGrid').innerHTML = stats.map(([l,v]) =>
      `<div class="stat-card"><div class="value">${{v}}</div><div class="label">${{l}}</div></div>`
    ).join('');

    const platforms = analysis.platform_distribution || [];
    const maxP = Math.max(...platforms.map(p => p.count), 1);
    document.getElementById('platformChart').innerHTML = platforms.map(p =>
      `<div class="bar-row"><div class="bar-label">${{p.platform}}</div><div class="bar-track"><div class="bar-fill" style="width:${{(p.count/maxP*100).toFixed(1)}}%">${{p.count}}</div></div></div>`
    ).join('');

    const insights = analysis.conversation_insights || [];
    document.getElementById('insights').innerHTML = insights.map(i =>
      `<div class="insight-item"><div class="it-title">${{i.title}}</div><div class="it-value">${{i.value}}</div><div class="it-detail">${{i.detail}}</div></div>`
    ).join('') || '<p style="color:var(--muted)">暂无洞察数据</p>';

    const hourly = (analysis.time_analysis || {{}}).hourly_distribution || [];
    const maxH = Math.max(...hourly.map(h => h.count), 1);
    document.getElementById('hourlyChart').innerHTML = hourly.map(h =>
      `<div class="bar-row"><div class="bar-label">${{h.hour}}时</div><div class="bar-track"><div class="bar-fill" style="width:${{(h.count/maxH*100).toFixed(1)}}%">${{h.count}}</div></div></div>`
    ).join('');

    const keywords = analysis.keyword_analysis || [];
    const maxK = Math.max(...keywords.map(k => k.count), 1);
    document.getElementById('wordCloud').innerHTML = keywords.slice(0, 40).map(k => {{
      const size = 0.75 + (k.count / maxK);
      return `<span class="word-tag" style="font-size:${{size}}em">${{k.word}} <small style="color:var(--muted)">${{k.count}}</small></span>`;
    }}).join('');

    document.getElementById('convTableBody').innerHTML = conversations.map((c, i) =>
      `<tr><td>${{i+1}}</td><td>${{c.title}}</td><td>${{c.platform}}</td><td>${{c.message_count}}</td><td>${{c.total_tokens}}</td><td>${{c.created_at}}</td></tr>`
    ).join('');
  }} catch (e) {{
    showToast(`加载失败: ${{e.message}}`, 'error');
  }}
}}

function updateExportButtons() {{
  ['btnHtml','btnMd','btnJson','btnCsv'].forEach(id => {{
    document.getElementById(id).disabled = !hasData;
  }});
}}

async function exportData(format) {{
  if (!hasData) return;
  showToast('正在生成导出文件...');
  try {{
    const resp = await fetch('/api/export', {{
      method: 'POST',
      headers: {{ 'Content-Type': 'application/json' }},
      body: JSON.stringify({{ format }})
    }});
    const data = await resp.json();
    if (data.success) {{
      const blob = new Blob([Uint8Array.from(atob(data.content), c => c.charCodeAt(0))], {{ type: getMime(format) }});
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = data.filename;
      a.click();
      URL.revokeObjectURL(url);
      showToast(`已导出 ${{data.filename}}`);
    }} else {{
      showToast(`导出失败: ${{data.error}}`, 'error');
    }}
  }} catch (e) {{
    showToast(`导出错误: ${{e.message}}`, 'error');
  }}
}}

function getMime(format) {{
  return {{ html: 'text/html', markdown: 'text/markdown', json: 'application/json', csv: 'text/csv' }}[format] || 'text/plain';
}}

async function clearAll() {{
  if (!confirm('确定要清空所有已加载的对话数据吗？')) return;
  await fetch('/api/clear', {{ method: 'POST' }});
  showToast('已清空所有数据');
  await loadDashboard();
}}

loadDashboard();
</script>
</body>
</html>"""


# ---------------------------------------------------------------------------
# CLI 入口
# ---------------------------------------------------------------------------

def run_server(host: str = "127.0.0.1", port: int = 8765, open_browser: bool = True):
    """启动本地 Web UI 服务器。"""
    server = HTTPServer((host, port), ChatLensHandler)
    url = f"http://{host}:{port}"
    print(f"\n🔍 ChatLens v{__version__} 已启动")
    print(f"   本地地址: {url}")
    print(f"   按 Ctrl+C 停止服务\n")
    if open_browser:
        threading.Timer(1.0, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n🛑 服务已停止")
        server.server_close()


def analyze_file(file_path: str, platform: str = "auto", output_dir: str = ".",
                 formats: list = None):
    """CLI 模式：分析文件并导出。"""
    if formats is None:
        formats = ["html", "markdown", "json"]
    print(f"📂 正在解析: {file_path}")
    conversations = ConversationParser.parse(file_path, platform)
    if not conversations:
        print("⚠️  未解析到任何对话数据")
        return
    print(f"✅ 解析到 {len(conversations)} 个对话")
    analyzer = Analyzer(conversations)
    report = analyzer.full_report()
    ov = report["overview"]
    print(f"   总消息数: {ov['total_messages']}")
    print(f"   总Token估算: {ov['total_tokens']}")
    platform_str = ", ".join("{}({})".format(p["platform"], p["count"]) for p in report["platform_distribution"])
    print(f"   平台分布: {platform_str}")

    Path(output_dir).mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    exported = []
    for fmt in formats:
        out_path = str(Path(output_dir) / f"chatlens_{fmt}_{timestamp}.{fmt if fmt != 'markdown' else 'md'}")
        if fmt == "html":
            Exporter.to_html_report(conversations, report, out_path)
        elif fmt == "markdown":
            Exporter.to_markdown(conversations, out_path)
        elif fmt == "json":
            Exporter.to_json(conversations, out_path)
        elif fmt == "csv":
            Exporter.to_csv(conversations, out_path)
        exported.append(out_path)
        print(f"📤 已导出: {out_path}")
    print(f"\n🎉 完成！共导出 {len(exported)} 个文件")
    return exported


def main():
    parser = argparse.ArgumentParser(
        description="ChatLens - AI对话记录智能分析与导出工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  chatlens.py                  # 启动 Web UI
  chatlens.py serve --port 9000
  chatlens.py analyze chatgpt_export.json
  chatlens.py analyze claude.json --platform claude --format html,markdown,json,csv
  chatlens.py analyze conv.md --platform generic_markdown -o ./output
        """
    )
    subparsers = parser.add_subparsers(dest="command", help="子命令")

    # serve
    serve_parser = subparsers.add_parser("serve", help="启动 Web UI 服务器")
    serve_parser.add_argument("--host", default="127.0.0.1", help="监听地址 (默认: 127.0.0.1)")
    serve_parser.add_argument("--port", type=int, default=8765, help="监听端口 (默认: 8765)")
    serve_parser.add_argument("--no-browser", action="store_true", help="不自动打开浏览器")

    # analyze
    analyze_parser = subparsers.add_parser("analyze", help="分析对话文件并导出")
    analyze_parser.add_argument("file", help="对话记录文件路径 (JSON/Markdown)")
    analyze_parser.add_argument("--platform", "-p", default="auto",
                                choices=["auto"] + SUPPORTED_PLATFORMS, help="平台类型 (默认: auto)")
    analyze_parser.add_argument("--output", "-o", default=".", help="输出目录 (默认: 当前目录)")
    analyze_parser.add_argument("--format", "-f", default="html,markdown,json",
                                help="导出格式，逗号分隔 (html,markdown,json,csv)")

    # version
    subparsers.add_parser("version", help="显示版本号")

    args = parser.parse_args()

    if args.command == "version" or (not args.command and "--version" in sys.argv):
        print(f"ChatLens v{__version__}")
        return

    if args.command == "serve":
        run_server(args.host, args.port, not args.no_browser)
    elif args.command == "analyze":
        formats = [f.strip() for f in args.format.split(",") if f.strip()]
        analyze_file(args.file, args.platform, args.output, formats)
    else:
        # 默认启动 Web UI
        run_server()


if __name__ == "__main__":
    main()
