#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
增量学习任务 - 集成 Telegram 消息格式化工具
"""

import sys
import os
import json
import requests
from datetime import datetime

# 添加格式化工具路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from telegram_formatter import TelegramFormatter, create_formatter

# 配置
BOT_TOKEN = "8233014199:AAGBweym3TxtBG-N1KGehyRXb3AdPqo_9Yg"
GROUP_ID = "-5211971914"  # MemoryIncrementalLearning


def send_telegram_message(text: str, parse_mode: str = "MarkdownV2"):
    """发送 Telegram 消息"""
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    data = {
        "chat_id": GROUP_ID,
        "text": text,
        "parse_mode": parse_mode
    }
    
    response = requests.post(url, json=data)
    return response.json()


def get_learning_results() -> dict:
    """获取增量学习结果（模拟数据，实际从会话分析）"""
    return {
        "execution_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "execution_count": 10,
        "duration": "2分34秒",
        "tokens_used": "84.6k",
        "learnings": [
            {
                "category": "模型配置",
                "content": "已统一使用 MiniMax M2.1 模型",
                "impact": "提高任务成功率"
            },
            {
                "category": "群组配置",
                "content": "完成 4 个 Telegram 群组配置",
                "impact": "实现分类推送"
            },
            {
                "category": "系统优化",
                "content": "禁用 model-monitor-and-switch 任务",
                "impact": "避免自动切换模型"
            }
        ],
        "memory_updates": [
            {"file": "MEMORY.md", "changes": "添加 Telegram 群组配置"},
            {"file": "memory/2026-02-17.md", "changes": "记录重大配置变更"},
            {"file": "telegram_group_config.json", "changes": "版本更新至 v1.5"}
        ],
        "stats": {
            "会话分析": "15 条对话",
            "问题识别": "3 个新问题",
            "解决方案": "2 个已解决",
            "知识更新": "5 条新知识"
        },
        "suggestions": [
            {"item": "建议充值 MiniMax API", "priority": "🔴 高"},
            {"item": "建议验证定时任务配置", "priority": "🟡 中"},
            {"item": "建议优化消息格式", "priority": "🟢 低"}
        ]
    }


def format_learning_report() -> str:
    """格式化增量学习报告"""
    fmt = create_formatter("markdown")
    results = get_learning_results()
    
    # 构建报告
    report = fmt.rich_report(
        title="🧠 增量学习与记忆更新报告",
        sections={
            "执行概况": fmt.callout(
                f"第 {results['execution_count']} 次执行 | 用时 {results['duration']} | 消耗 {results['tokens_used']}",
                emoji=fmt.emoji("brain"),
                title="执行信息"
            ),
            "核心学习": format_learnings(fmt, results["learnings"]),
            "统计摘要": fmt.table(
                ["统计项", "数值"],
                [[k, v] for k, v in results["stats"].items()]
            ),
            "记忆更新": format_memory_updates(fmt, results["memory_updates"]),
            "改进建议": format_suggestions(fmt, results["suggestions"]),
            "footer": fmt.callout(
                f"⏰ 执行时间: {results['execution_time']}",
                emoji=fmt.emoji("clock")
            )
        }
    )
    
    return report


def format_learnings(fmt: TelegramFormatter, learnings: list) -> str:
    """格式化学习内容"""
    if not learnings:
        return "暂无新学习内容"
    
    content = ""
    for i, item in enumerate(learnings, 1):
        content += f"{i}. *{item['category']}*\n"
        content += fmt.quote(item['content'])
        content += f"\n   📊 影响: {item['impact']}\n\n"
    
    return content.strip()


def format_memory_updates(fmt: TelegramFormatter, updates: list) -> str:
    """格式化记忆更新"""
    if not updates:
        return "无记忆更新"
    
    rows = [[u["file"], u["changes"]] for u in updates]
    return fmt.table(
        ["文件", "变更内容"],
        rows
    )


def format_suggestions(fmt: TelegramFormatter, suggestions: list) -> str:
    """格式化建议"""
    return fmt.task_list([
        {
            "title": s["item"],
            "status": "pending",
            "priority": "high" if "🔴" in s["priority"] else "medium" if "🟠" in s["priority"] else "low"
        }
        for s in suggestions
    ])


def main():
    """主函数"""
    print("=" * 60)
    print("🧠 增量学习任务执行中...")
    print("=" * 60)
    print()
    
    try:
        # 生成报告
        print("📝 生成增量学习报告...")
        report = format_learning_report()
        print("✅ 报告生成完成")
        print()
        
        # 打印预览
        print("📊 报告预览：")
        print("-" * 60)
        print(report[:500] + "..." if len(report) > 500 else report)
        print("-" * 60)
        print()
        
        # 发送到 Telegram
        print(f"📤 发送到群组 {GROUP_ID}...")
        result = send_telegram_message(report)
        
        if result.get("ok"):
            print("✅ 发送成功！")
            print(f"   消息ID: {result['result']['message_id']}")
        else:
            print(f"❌ 发送失败: {result}")
        
    except Exception as e:
        print(f"❌ 错误: {e}")
        import traceback
        traceback.print_exc()
    
    print()
    print("=" * 60)
    print("🧠 任务执行完成")
    print("=" * 60)


if __name__ == "__main__":
    main()
