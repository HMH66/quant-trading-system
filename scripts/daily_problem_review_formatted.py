#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
每日问题回顾与自主修复任务 - 集成 Telegram 消息格式化工具
"""

import sys
import os
import json
import requests
from datetime import datetime, timedelta

# 添加格式化工具路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from telegram_formatter import TelegramFormatter, create_formatter

# 配置
BOT_TOKEN = "8233014199:AAGBweym3TxtBG-N1KGehyRXb3AdPqo_9Yg"
GROUP_ID = "-5101037594"  # DailyProblemReviewAndFix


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


def get_daily_status() -> dict:
    """获取今日状态（模拟数据，实际可从日志读取）"""
    return {
        "date": datetime.now().strftime("%Y-%m-%d"),
        "total_tasks": 8,
        "completed_tasks": 6,
        "failed_tasks": 1,
        "pending_tasks": 1,
        "issues": [
            {
                "severity": "🔴 严重",
                "title": "MiniMax API 额度耗尽",
                "description": "API 使用量达到 2056 次上限",
                "impact": "增量学习任务失败",
                "solution": "等待老大充值",
                "status": "待处理"
            },
            {
                "severity": "🟠 一般",
                "title": "daily-stock-report 缺少模型配置",
                "description": "任务未指定 MiniMax",
                "impact": "明日开市后仍会失败",
                "solution": "添加 model 配置",
                "status": "待处理"
            }
        ],
        "resolved_issues": [
            {
                "title": "daily-hot-topics 模型配置",
                "description": "已添加 MiniMax 模型",
                "result": "✅ 已修复"
            },
            {
                "title": "Telegram 群组配置",
                "description": "四个群组全部配置完成",
                "result": "✅ 已完成"
            }
        ],
        "api_status": {
            "MiniMax M2.1": {"status": "⚠️ 额度用尽", "note": "2056/2056"},
            "Kimi K2.5": {"status": "❌ 不可用", "note": "配额耗尽"},
            "Qwen Coder": {"status": "❌ 不可用", "note": "额度用尽"},
            "GLM-4.7": {"status": "❌ 不可用", "note": "余额不足"}
        },
        "tomorrow_todos": [
            {"task": "通知老大充值 MiniMax API", "priority": "🔴 最高"},
            {"task": "修复 daily-stock-report 模型配置", "priority": "🔴 高"},
            {"task": "监控 API 恢复情况", "priority": "🟠 中"},
            {"task": "准备 2月25日 A 股开市", "priority": "🟡 常规"}
        ],
        "stats": {
            "API 成功率": ("100%", "✅"),
            "任务完成率": ("75%", "🟡"),
            "响应时间": ("120ms", "✅"),
            "错误率": ("0%", "✅")
        }
    }


def format_problem_review_report() -> str:
    """格式化问题回顾报告"""
    fmt = create_formatter("markdown")
    status = get_daily_status()
    
    # 构建报告
    report = fmt.rich_report(
        title="🔧 每日问题回顾与自主修复报告",
        sections={
            "概览": fmt.callout(
                f"📅 {status['date']} | 完成 {status['completed_tasks']}/{status['total_tasks']} 任务",
                emoji=fmt.emoji("task"),
                title="今日概况"
            ),
            "任务进度": fmt.progress_bar(status["completed_tasks"], status["total_tasks"]),
            "发现问题": format_issues(fmt, status["issues"]),
            "已解决问题": fmt.table(
                ["问题", "处理结果"],
                [[issue["title"], issue["result"]] for issue in status["resolved_issues"]]
            ) if status["resolved_issues"] else "无",
            "API 状态": format_api_status(fmt, status["api_status"]),
            "明日待办": format_todo_list(fmt, status["tomorrow_todos"]),
            "关键指标": fmt.table(
                ["指标", "数值", "状态"],
                [[k, v[0], v[1]] for k, v in status["stats"].items()]
            ),
            "footer": fmt.callout(
                f"⏰ 报告生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
                emoji=fmt.emoji("clock")
            )
        }
    )
    
    return report


def format_issues(fmt: TelegramFormatter, issues: list) -> str:
    """格式化问题列表"""
    if not issues:
        return "✅ 今日无发现问题"
    
    content = ""
    for i, issue in enumerate(issues, 1):
        content += f"{i}. {issue['severity']} *{issue['title']}*\n"
        content += fmt.quote(issue['description'])
        content += f"\n   📍 影响: {issue['impact']}\n"
        content += f"   🔧 方案: {issue['solution']}\n"
        content += f"   📊 状态: {issue['status']}\n\n"
    
    return content.strip()


def format_api_status(fmt: TelegramFormatter, api_status: dict) -> str:
    """格式化 API 状态"""
    rows = []
    for api, info in api_status.items():
        rows.append([api, info["status"], info["note"]])
    
    return fmt.table(
        ["API", "状态", "备注"],
        rows
    )


def format_todo_list(fmt: TelegramFormatter, todos: list) -> str:
    """格式化待办列表"""
    return fmt.task_list([
        {
            "title": todo["task"],
            "status": "pending",
            "priority": "high" if "🔴" in todo["priority"] else "medium" if "🟠" in todo["priority"] else "low"
        }
        for todo in todos
    ])


def main():
    """主函数"""
    print("=" * 60)
    print("🔧 每日问题回顾任务执行中...")
    print("=" * 60)
    print()
    
    try:
        # 生成报告
        print("📝 生成问题回顾报告...")
        report = format_problem_review_report()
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
    print("🔧 任务执行完成")
    print("=" * 60)


if __name__ == "__main__":
    main()
