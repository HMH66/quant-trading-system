#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Telegram 消息格式化工具
支持 Markdown、表格、进度条、Emoji 等格式
"""

import json
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from enum import Enum


class FormatType(Enum):
    MARKDOWN = "markdown"
    HTML = "html"
    PLAIN = "plain"


@dataclass
class InlineButton:
    """内联按钮"""
    text: str
    callback_data: str


class TelegramFormatter:
    """Telegram 消息格式化器"""
    
    # Emoji 图标库
    EMOJIS = {
        "success": "✅",
        "error": "❌",
        "warning": "⚠️",
        "info": "ℹ️",
        "pending": "⏳",
        "done": "✅",
        "todo": "📋",
        "money": "💰",
        "chart": "📊",
        "news": "📰",
        "learning": "📚",
        "github": "🐙",
        "stock": "📈",
        "crypto": "🪙",
        "task": "🎯",
        "time": "⏰",
        "clock": "🕐",
        "star": "⭐",
        "fire": "🔥",
        "rocket": "🚀",
        "brain": "🧠",
        "gear": "⚙️",
        "wrench": "🔧",
        "computer": "💻",
        "phone": "📱",
        "earth": "🌍",
        "china": "🇨🇳",
        "usa": "🇺🇸",
        "eu": "🇪🇺",
        "up": "⬆️",
        "down": "⬇️",
        "left": "⬅️",
        "right": "➡️",
        "check": "☑️",
        "cross": "☒",
        "bell": "🔔",
        "link": "🔗",
        "file": "📄",
        "folder": "📁",
        "book": "📖",
        "bulb": "💡",
        "target": "🎯",
        "shield": "🛡️",
        "mic": "🎙️",
        "play": "▶️",
        "pause": "⏸️",
        "stop": "⏹️",
        "record": "⏺️",
    }
    
    def __init__(self, format_type: FormatType = FormatType.MARKDOWN):
        self.format_type = format_type
    
    def bold(self, text: str) -> str:
        """粗体"""
        if self.format_type == FormatType.MARKDOWN:
            return f"*{text}*"
        elif self.format_type == FormatType.HTML:
            return f"<b>{text}</b>"
        return text
    
    def italic(self, text: str) -> str:
        """斜体"""
        if self.format_type == FormatType.MARKDOWN:
            return f"_{text}_"
        elif self.format_type == FormatType.HTML:
            return f"<i>{text}</i>"
        return text
    
    def code(self, text: str) -> str:
        """行内代码"""
        if self.format_type == FormatType.MARKDOWN:
            return f"`{text}`"
        elif self.format_type == FormatType.HTML:
            return f"<code>{text}</code>"
        return text
    
    def code_block(self, text: str, language: str = "") -> str:
        """代码块"""
        if self.format_type == FormatType.MARKDOWN:
            if language:
                return f"```{language}\n{text}\n```"
            return f"```\n{text}\n```"
        elif self.format_type == FormatType.HTML:
            return f"<pre>{text}</pre>"
        return text
    
    def link(self, text: str, url: str) -> str:
        """链接"""
        if self.format_type == FormatType.MARKDOWN:
            return f"[{text}]({url})"
        elif self.format_type == FormatType.HTML:
            return f"<a href=\"{url}\">{text}</a>"
        return f"{text} ({url})"
    
    def emoji(self, name: str) -> str:
        """获取 Emoji"""
        return self.EMOJIS.get(name, "")
    
    def header(self, text: str, level: int = 1) -> str:
        """标题"""
        if self.format_type == FormatType.MARKDOWN:
            prefix = "#" * level
            return f"{prefix} {text}\n"
        elif self.format_type == FormatType.HTML:
            tag = f"h{level}"
            return f"<{tag}>{text}</{tag}>"
        return f"{text}\n"
    
    def divider(self) -> str:
        """分隔线"""
        if self.format_type == FormatType.MARKDOWN:
            return "\n---\n"
        elif self.format_type == FormatType.HTML:
            return "<hr/>"
        return "\n" + "="*30 + "\n"
    
    def list_item(self, text: str, bullet: str = "•") -> str:
        """列表项"""
        return f"{bullet} {text}\n"
    
    def numbered_list(self, items: List[str]) -> str:
        """编号列表"""
        result = ""
        for i, item in enumerate(items, 1):
            result += f"{i}. {item}\n"
        return result
    
    def checkboxes(self, items: Dict[str, bool]) -> str:
        """复选框列表"""
        result = ""
        for item, checked in items.items():
            box = "✅" if checked else "⬜"
            result += f"{box} {item}\n"
        return result
    
    def table(self, headers: List[str], rows: List[List[str]], 
              align: List[str] = None) -> str:
        """格式化表格（Markdown）"""
        if not headers or not rows:
            return ""
        
        if align is None:
            align = ["left"] * len(headers)
        
        # 计算每列宽度
        col_widths = []
        for col_idx in range(len(headers)):
            max_width = len(headers[col_idx])
            for row in rows:
                if col_idx < len(row):
                    max_width = max(max_width, len(str(row[col_idx])))
            col_widths.append(max_width + 2)  # 留出边距
        
        # 格式化分隔线
        separator = "|" + "|".join("-" * w for w in col_widths) + "|"
        
        # 格式化表头
        header_row = "|" + "|".join(f" {h.ljust(col_widths[i] - 1)}" 
                                     for i, h in enumerate(headers)) + "|"
        
        # 格式化数据行
        data_rows = []
        for row in rows:
            formatted_row = "|"
            for col_idx, cell in enumerate(row):
                cell_str = str(cell)
                width = col_widths[col_idx]
                if align[col_idx] == "right":
                    formatted_row += f" {cell_str.rjust(width - 1)}|"
                else:
                    formatted_row += f" {cell_str.ljust(width - 1)}|"
            data_rows.append(formatted_row)
        
        return f"{header_row}\n{separator}\n" + "\n".join(data_rows)
    
    def status_indicator(self, status: str) -> str:
        """状态指示器"""
        status_map = {
            "success": ("✅ 成功", "success"),
            "error": ("❌ 错误", "error"),
            "warning": ("⚠️ 警告", "warning"),
            "pending": ("⏳ 待处理", "pending"),
            "running": ("🔄 运行中", "info"),
            "completed": ("✅ 完成", "done"),
            "failed": ("❌ 失败", "error"),
            "active": ("🟢 活跃", "success"),
            "inactive": ("🔴 非活跃", "error"),
        }
        prefix, emoji_name = status_map.get(status.lower(), ("ℹ️ 未知", "info"))
        return f"{prefix}"
    
    def progress_bar(self, current: int, total: int, length: int = 20, 
                     filled_char: str = "█", empty_char: str = "░") -> str:
        """进度条"""
        if total == 0:
            return empty_char * length
        
        filled = int(length * current / total)
        empty = length - filled
        bar = filled_char * filled + empty_char * empty
        percentage = int(100 * current / total)
        return f"[{bar}] {percentage}%"
    
    def callout(self, text: str, emoji: str = "ℹ️", 
                title: str = "") -> str:
        """提示框"""
        if title:
            return f"{emoji} *{title}*\n{text}"
        return f"{emoji} {text}"
    
    def alert(self, text: str, alert_type: str = "info") -> str:
        """警告框"""
        prefixes = {
            "info": ("ℹ️ 信息", "info"),
            "warning": ("⚠️ 警告", "warning"),
            "error": ("❌ 错误", "error"),
            "success": ("✅ 成功", "success"),
            "tip": ("💡 提示", "info"),
        }
        prefix, _ = prefixes.get(alert_type, ("ℹ️", "info"))
        return f"{prefix} {text}"
    
    def stat_card(self, label: str, value: str, 
                  emoji: str = "📊") -> str:
        """统计卡片"""
        return f"{emoji} *{label}*: {value}"
    
    def news_header(self, title: str, source: str = "", 
                    time: str = "") -> str:
        """新闻标题"""
        parts = [self.bold(title)]
        if source:
            parts.append(f"({source})")
        if time:
            parts.append(f"• {time}")
        return " ".join(parts)
    
    def task_list(self, tasks: List[Dict[str, Any]]) -> str:
        """任务列表"""
        result = ""
        for task in tasks:
            status = task.get("status", "pending")
            status_icon = "✅" if status == "done" else "⬜"
            priority = task.get("priority", "")
            priority_icon = "🔴" if priority == "high" else "🟡" if priority == "medium" else "🟢"
            result += f"{status_icon} {priority_icon} {task.get('title', '')}\n"
            if task.get("description"):
                result += f"   📝 {task['description']}\n"
        return result
    
    def code_diff(self, old_code: str, new_code: str) -> str:
        """代码对比"""
        return f"```diff\n- {old_code}\n+ {new_code}\n```"
    
    def quote(self, text: str) -> str:
        """引用"""
        if self.format_type == FormatType.MARKDOWN:
            return f"> {text}"
        return f"«{text}»"
    
    def hide_text(self, text: str, label: str = "详细内容") -> str:
        """折叠文本"""
        return f"{label}: ||{text}||"
    
    def format_message(self, template: str, **kwargs) -> str:
        """格式化消息模板"""
        return template.format(**kwargs)
    
    def create_inline_keyboard(self, buttons: List[List[InlineButton]]) -> Dict:
        """创建内联键盘"""
        return {
            "inline_keyboard": [
                [{"text": btn.text, "callback_data": btn.callback_data} 
                 for btn in row]
                for row in buttons
            ]
        }
    
    def rich_report(self, title: str, sections: List[Dict[str, str]], 
                    footer: str = "") -> str:
        """生成富文本报告"""
        parts = []
        
        # 标题
        parts.append(self.header(title, 1))
        
        # 摘要
        if "summary" in sections:
            parts.append(self.callout(
                sections["summary"], 
                emoji=self.emoji("info"),
                title="摘要"
            ))
            parts.append("\n")
        
        # 主体内容
        for section_name, content in sections.items():
            if section_name not in ["summary", "footer"]:
                parts.append(self.header(section_name, 2))
                parts.append(content)
                parts.append("\n")
        
        # 统计
        if "stats" in sections:
            parts.append(self.header("统计", 2))
            parts.append(sections["stats"])
            parts.append("\n")
        
        # 底部
        if footer:
            parts.append(self.divider())
            parts.append(footer)
        
        return "".join(parts)
    
    def format_summary_table(self, data: List[Dict], 
                            key_labels: Dict[str, str] = None) -> str:
        """格式化摘要表格"""
        if not data:
            return ""
        
        if key_labels is None:
            key_labels = {}
        
        # 获取所有键
        all_keys = set()
        for item in data:
            all_keys.update(item.keys())
        
        headers = [key_labels.get(k, k) for k in all_keys]
        rows = []
        for item in data:
            row = [str(item.get(k, "")) for k in all_keys]
            rows.append(row)
        
        return self.table(headers, rows)


# 便捷函数
def create_formatter(format_type: str = "markdown") -> TelegramFormatter:
    """创建格式化器"""
    fmt_type = FormatType(format_type.lower())
    return TelegramFormatter(fmt_type)


def format_status(status: str) -> str:
    """格式化状态"""
    formatter = create_formatter()
    return formatter.status_indicator(status)


def format_table(headers: List[str], rows: List[List[str]]) -> str:
    """快速格式化表格"""
    formatter = create_formatter()
    return formatter.table(headers, rows)


def format_progress(current: int, total: int) -> str:
    """快速格式化进度条"""
    formatter = create_formatter()
    return formatter.progress_bar(current, total)


def format_checkboxes(items: Dict[str, bool]) -> str:
    """快速格式化复选框"""
    formatter = create_formatter()
    return formatter.checkboxes(items)


# 示例用法
if __name__ == "__main__":
    # 创建格式化器
    fmt = create_formatter("markdown")
    
    # 示例报告
    report = fmt.rich_report(
        title="📊 每日报告",
        sections={
            "summary": "今日系统运行正常，所有任务完成",
            "stats": fmt.table(
                ["指标", "数值"],
                [["完成任务", "5"], ["错误", "0"], ["警告", "1"]]
            ),
            "详情": fmt.progress_bar(5, 10),
            "footer": "Generated by Telegram Formatter"
        }
    )
    
    print(report)
    
    # 示例表格
    print("\n" + "="*50 + "\n")
    table = fmt.table(
        ["股票代码", "价格", "涨跌幅"],
        [
            ["002639", "¥20.6", "+1.2%"],
            ["002195", "¥10.0", "-0.5%"],
            ["563230", "¥1.575", "+3.2%"]
        ]
    )
    print(table)
