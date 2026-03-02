#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
午夜学习任务 - 集成 Telegram 消息格式化工具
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
GROUP_ID = "-5121003526"  # DailyMidnightLearning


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


def get_github_learning() -> dict:
    """获取 GitHub 学习内容（模拟数据，实际可接入 GitHub API）"""
    return {
        "date": datetime.now().strftime("%Y-%m-%d"),
        "time": "00:00",
        "categories": [
            {
                "name": "AI & 机器学习",
                "icon": "🤖",
                "projects": [
                    {
                        "name": "openai/openai-python",
                        "description": "OpenAI Python 官方库",
                        "stars": "⭐ 15.2k",
                        "trending": "⬆️ 今日趋势"
                    },
                    {
                        "name": "langchain-ai/langchain",
                        "description": "LLM 应用开发框架",
                        "stars": "⭐ 8.3k",
                        "trending": "➡️ 稳定"
                    }
                ]
            },
            {
                "name": "开发工具",
                "icon": "🛠️",
                "projects": [
                    {
                        "name": "nvidea/k8s-dra-driver",
                        "description": "Kubernetes GPU 驱动",
                        "stars": "⭐ 2.1k",
                        "trending": "⬆️ 增长中"
                    },
                    {
                        "name": "oven-sh/bun",
                        "description": "JavaScript 运行时",
                        "stars": "⭐ 45.6k",
                        "trending": "🔥 热门"
                    }
                ]
            },
            {
                "name": "自动化脚本",
                "icon": "📜",
                "projects": [
                    {
                        "name": "homebrew/homebrew-core",
                        "description": "Homebrew 核心仓库",
                        "stars": "⭐ 12.8k",
                        "trending": "➡️ 稳定"
                    }
                ]
            }
        ],
        "summary": {
            "total_projects": 5,
            "total_stars": "84.0k",
            "new_discoveries": 3
        }
    }


def format_learning_report() -> str:
    """格式化学习报告"""
    fmt = create_formatter("markdown")
    learning = get_github_learning()
    
    # 构建报告
    report = fmt.rich_report(
        title=f"🐙 GitHub 今日学习报告",
        sections={
            "概览": fmt.callout(
                f"📅 {learning['date']} | 发现 {learning['summary']['total_projects']} 个项目 | ⭐ {learning['summary']['total_stars']}",
                emoji=fmt.emoji("github"),
                title="今日发现"
            ),
            "项目详情": format_projects(fmt, learning["categories"]),
            "footer": fmt.callout(
                f"⏰ 学习时间: {learning['date']} {learning['time']} | 探索 {learning['summary']['new_discoveries']} 个新项目",
                emoji=fmt.emoji("clock")
            )
        }
    )
    
    return report


def format_projects(fmt: TelegramFormatter, categories: list) -> str:
    """格式化项目列表"""
    content = ""
    
    for category in categories:
        content += fmt.header(f"{category['icon']} {category['name']}", 3)
        content += "\n"
        
        for project in category["projects"]:
            content += f"📦 *{project['name']}*\n"
            content += fmt.quote(project['description'])
            content += f"\n   {project['stars']} | {project['trending']}\n\n"
    
    return content.strip()


def main():
    """主函数"""
    print("=" * 60)
    print("🐙 午夜学习任务执行中...")
    print("=" * 60)
    print()
    
    try:
        # 生成报告
        print("📝 生成学习报告...")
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
    print("🐙 任务执行完成")
    print("=" * 60)


if __name__ == "__main__":
    main()
