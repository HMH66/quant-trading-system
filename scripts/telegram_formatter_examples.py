#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Telegram 消息格式化工具 - 使用示例
"""

import sys
import os

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from telegram_formatter import TelegramFormatter, create_formatter


def example_stock_report():
    """示例：股票持仓报告"""
    fmt = create_formatter("markdown")
    
    report = fmt.rich_report(
        title="📈 每日持仓分析报告",
        sections={
            "摘要": fmt.callout(
                "今日市场震荡整理，卫星ETF表现强势",
                emoji=fmt.emoji("chart"),
                title="市场概况"
            ),
            "持仓统计": fmt.table(
                ["股票代码", "股票名称", "持仓", "当前价格", "涨跌幅", "状态"],
                [
                    ["002639", "雪人集团", "100股", "¥20.6", "+1.2%", "✅ 强势"],
                    ["002195", "岩山科技", "100股", "¥10.0", "-0.5%", "⚠️ 关注"],
                    ["563230", "卫星ETF", "1000股", "¥1.575", "+3.2%", "🚀 突破"]
                ]
            ),
            "技术分析": fmt.callout(
                "卫星ETF突破整理形态，成交量放大，建议继续持有",
                emoji=fmt.emoji("tip"),
                title="操作建议"
            ),
            "风险提示": fmt.callout(
                "岩山科技高管减持，关注支撑位9.5元",
                emoji=fmt.emoji("warning"),
                title="风险"
            ),
            "footer": "📊 缠论技术分析 | 仅供参考，不构成投资建议"
        }
    )
    
    return report


def example_hot_topics():
    """示例：每日热点报告"""
    fmt = create_formatter("markdown")
    
    report = fmt.rich_report(
        title="🔥 每日实时热点",
        sections={
            "科技前沿": fmt.callout(
                "OpenAI 发布新一代 GPT-5 模型，AI 能力大幅提升",
                emoji=fmt.emoji("computer"),
                title="AI 突破"
            ) + "\n\n" +
            fmt.callout(
                "比特币突破 10 万美元整数关口",
                emoji=fmt.emoji("crypto"),
                title="加密货币"
            ),
            "宏观经济": fmt.callout(
                "美联储维持利率不变，市场预期 3 月降息",
                emoji=fmt.emoji("earth"),
                title="美联储决议"
            ),
            "投资机会": fmt.table(
                ["板块", "涨幅", "领涨股", "逻辑"],
                [
                    ["商业航天", "+4.5%", "卫星ETF", "政策利好"],
                    ["AI 芯片", "+3.8%", "寒武纪", "业绩超预期"],
                    ["新能源", "+2.1%", "宁德时代", "估值修复"]
                ]
            ),
            "footer": "⏰ 更新时间: 2026-02-17 10:00"
        }
    )
    
    return report


def example_progress_report():
    """示例：进度报告"""
    fmt = create_formatter("markdown")
    
    report = fmt.header("📊 项目进度报告", 1)
    report += "\n"
    report += fmt.stat_card("总体进度", fmt.progress_bar(7, 10), emoji="🎯")
    report += "\n\n"
    
    report += fmt.header("已完成任务", 2)
    report += fmt.checkboxes({
        "模型配置统一": True,
        "Telegram 群组配置": True,
        "Gateway 重启": True,
        "文档整理": True,
        "技能安装": True,
        "脚本优化": False,
        "Mac Mini 迁移": False,
        "测试验证": False
    })
    report += "\n"
    
    report += fmt.header("关键指标", 2)
    report += fmt.table(
        ["指标", "当前值", "目标值", "状态"],
        [
            ["API 成功率", "100%", "≥99%", "✅"],
            ["响应时间", "120ms", "<200ms", "✅"],
            ["任务完成率", "70%", "≥90%", "⚠️"],
            ["错误率", "0%", "<1%", "✅"]
        ]
    )
    
    return report


def example_task_list():
    """示例：任务列表"""
    fmt = create_formatter("markdown")
    
    report = fmt.header("🎯 今日待办", 1)
    report += "\n"
    report += fmt.task_list([
        {
            "title": "充值 MiniMax API 额度",
            "status": "pending",
            "priority": "high",
            "description": "当前额度已用尽，影响所有任务"
        },
        {
            "title": "修复 daily-stock-report 模型配置",
            "status": "pending",
            "priority": "high",
            "description": "添加 explicit MiniMax model 配置"
        },
        {
            "title": "验证群组推送功能",
            "status": "done",
            "priority": "medium",
            "description": "四个群组已全部配置完成"
        },
        {
            "title": "准备 A 股开市",
            "status": "pending",
            "priority": "medium",
            "description": "2月25日开市，需要更新持仓分析"
        }
    ])
    
    return report


def example_news_format():
    """示例：新闻格式"""
    fmt = create_formatter("markdown")
    
    news = fmt.header("📰 今日财经新闻", 1)
    news += "\n"
    
    news += fmt.news_header(
        title="OpenAI 发布 GPT-5，性能提升 40%",
        source="TechCrunch",
        time="10分钟前"
    )
    news += "\n\n"
    news += fmt.quote("GPT-5 在推理能力和多模态理解方面取得重大突破")
    news += "\n\n"
    
    news += fmt.link("阅读原文 →", "https://example.com/news/123")
    news += "\n"
    
    news += fmt.divider()
    news += "\n"
    
    news += fmt.news_header(
        title="A股春节后开市在即，机构看多春季行情",
        source="财联社",
        time="30分钟前"
    )
    news += "\n\n"
    news += fmt.callout(
        "分析师认为春季行情有望延续，建议关注科技和新能源板块",
        emoji=fmt.emoji("tip")
    )
    
    return news


def main():
    """主函数 - 运行所有示例"""
    print("="*60)
    print("Telegram 消息格式化工具 - 使用示例")
    print("="*60 + "\n")
    
    # 示例 1: 股票报告
    print("📈 示例1: 股票持仓报告")
    print("-"*40)
    print(example_stock_report())
    print("\n" + "="*60 + "\n")
    
    # 示例 2: 热点新闻
    print("🔥 示例2: 每日热点")
    print("-"*40)
    print(example_hot_topics())
    print("\n" + "="*60 + "\n")
    
    # 示例 3: 进度报告
    print("📊 示例3: 项目进度")
    print("-"*40)
    print(example_progress_report())
    print("\n" + "="*60 + "\n")
    
    # 示例 4: 任务列表
    print("🎯 示例4: 任务列表")
    print("-"*40)
    print(example_task_list())
    print("\n" + "="*60 + "\n")
    
    # 示例 5: 新闻格式
    print("📰 示例5: 新闻格式")
    print("-"*40)
    print(example_news_format())


if __name__ == "__main__":
    main()
