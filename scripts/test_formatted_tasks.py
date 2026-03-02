#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
格式化任务测试脚本
测试所有定时任务的格式化功能
"""

import sys
import os
import json

# 添加格式化工具路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# 导入所有格式化任务
from daily_hot_topics_formatted import format_hot_topics_report, send_telegram_message as send_hot
from daily_problem_review_formatted import format_problem_review_report, send_telegram_message as send_problem
from memory_incremental_formatted import format_learning_report, send_telegram_message as send_learning
from midnight_learning_formatted import format_learning_report as format_midnight, send_telegram_message as send_midnight


def test_all_formatters():
    """测试所有格式化功能"""
    print("=" * 70)
    print("🧪 定时任务格式化工具测试")
    print("=" * 70)
    print()
    
    # 测试 1: 每日热点
    print("📰 测试 1: 每日热点报告")
    print("-" * 70)
    try:
        report1 = format_hot_topics_report()
        print(f"✅ 生成成功 ({len(report1)} 字符)")
        print("预览:")
        print(report1[:300] + "..." if len(report1) > 300 else report1)
        print()
    except Exception as e:
        print(f"❌ 错误: {e}")
    
    print()
    
    # 测试 2: 问题回顾
    print("🔧 测试 2: 问题回顾报告")
    print("-" * 70)
    try:
        report2 = format_problem_review_report()
        print(f"✅ 生成成功 ({len(report2)} 字符)")
        print("预览:")
        print(report2[:300] + "..." if len(report2) > 300 else report2)
        print()
    except Exception as e:
        print(f"❌ 错误: {e}")
    
    print()
    
    # 测试 3: 增量学习
    print("🧠 测试 3: 增量学习报告")
    print("-" * 70)
    try:
        report3 = format_learning_report()
        print(f"✅ 生成成功 ({len(report3)} 字符)")
        print("预览:")
        print(report3[:300] + "..." if len(report3) > 300 else report3)
        print()
    except Exception as e:
        print(f"❌ 错误: {e}")
    
    print()
    
    # 测试 4: 午夜学习
    print("🐙 测试 4: 午夜学习报告")
    print("-" * 70)
    try:
        report4 = format_midnight()
        print(f"✅ 生成成功 ({len(report4)} 字符)")
        print("预览:")
        print(report4[:300] + "..." if len(report4) > 300 else report4)
        print()
    except Exception as e:
        print(f"❌ 错误: {e}")
    
    print()
    print("=" * 70)
    print("✅ 所有测试完成")
    print("=" * 70)


def show_usage_guide():
    """显示使用指南"""
    guide = """
🚀 定时任务格式化工具使用指南

📁 脚本文件：
├── daily_hot_topics_formatted.py      # 每日热点任务
├── daily_problem_review_formatted.py   # 问题回顾任务
├── memory_incremental_formatted.py      # 增量学习任务
├── midnight_learning_formatted.py      # 午夜学习任务
├── telegram_formatter.py               # 格式化工具核心
└── telegram_formatter_examples.py       # 使用示例

📖 使用方法：
# 1. 直接运行单个任务
python scripts/daily_hot_topics_formatted.py

# 2. 运行测试
python scripts/test_formatted_tasks.py

# 3. 查看示例
python scripts/telegram_formatter_examples.py

🔧 集成到 cron：
# 更新 cron 任务以使用新脚本
openclaw cron update <task_id> --payload '{"kind": "systemEvent", "text": "python scripts/xxx_formatted.py"}'

📊 格式化功能：
✅ 表格 (Markdown 自动对齐)
✅ 进度条 (ASCII 风格)
✅ 复选框 (Todo 列表)
✅ Emoji 图标 (50+ 常用)
✅ 富文本报告 (多区块组合)
✅ 状态指示器 (成功/失败/警告)
✅ 代码高亮
✅ 引用文本
✅ 链接
✅ 内联键盘

🎨 自定义报告：
from telegram_formatter import create_formatter

fmt = create_formatter("markdown")

# 创建表格
table = fmt.table(headers, rows)

# 创建进度条
progress = fmt.progress_bar(5, 10)

# 创建富文本报告
report = fmt.rich_report(title="报告", sections={...})
"""
    
    print(guide)


def main():
    """主函数"""
    if len(sys.argv) > 1 and sys.argv[1] == "--guide":
        show_usage_guide()
        return
    
    test_all_formatters()


if __name__ == "__main__":
    main()
