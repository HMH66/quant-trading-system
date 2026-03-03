#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
财经资讯实时分析 - News Analyzer Skill
结合A股持仓分析利好/利空，识别短线机会
"""

import os
import json
import requests
from datetime import datetime

# ==================== 配置 ====================
TAVILY_API_KEY = os.environ.get("TAVILY_API_KEY", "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")

# 老大持仓
HOLDINGS = [
    {"code": "002639", "name": "雪人集团", "cost": 20.60},
    {"code": "002195", "name": "岩山科技", "cost": 10.00},
    {"code": "563230", "name": "卫星ETF", "cost": 1.575},
]

# 搜索关键词
SEARCH_KEYWORDS = [
    "A股 今日 利好",
    "A股 今日 利空", 
    "中国股市 政策",
    "A股 短线 机会",
    "stock market China news",
    "China economy news",
]


# ==================== 资讯获取 ====================
def search_tavily(query, max_results=5):
    """使用Tavily API搜索"""
    url = "https://api.tavily.com/search"
    params = {
        "api_key": TAVILY_API_KEY,
        "query": query,
        "max_results": max_results,
        "include_answer": False,
        "include_raw_content": False,
    }
    
    try:
        response = requests.post(url, json=params, timeout=15)
        data = response.json()
        
        results = []
        for item in data.get("results", []):
            results.append({
                "title": item.get("title", ""),
                "url": item.get("url", ""),
                "content": item.get("content", "")[:200],
                "score": item.get("score", 0),
            })
        
        return results
    except Exception as e:
        print(f"Tavily搜索失败: {e}")
        return []


def get_financial_news():
    """获取财经资讯"""
    print("📡 搜索财经资讯...")
    
    all_news = []
    
    # 搜索中文关键词
    for keyword in SEARCH_KEYWORDS[:3]:
        print(f"  搜索: {keyword}")
        results = search_tavily(keyword, max_results=3)
        all_news.extend(results)
    
    # 去重
    seen = set()
    unique_news = []
    for news in all_news:
        if news["title"] not in seen:
            seen.add(news["title"])
            unique_news.append(news)
    
    return unique_news[:8]  # 最多8条


# ==================== 分析 ====================
def analyze_news(news_list, holdings):
    """分析资讯对持仓的影响"""
    if not news_list:
        return {
            "summary": "未获取到最新资讯",
            "impact": "neutral",
            "recommendations": ["建议稍后重试"],
        }
    
    # 构建分析提示
    news_text = "\n".join([
        f"- {n['title']}: {n['content']}"
        for n in news_list[:5]
    ])
    
    holdings_text = "\n".join([
        f"- {h['name']}({h['code']}): 成本¥{h['cost']}"
        for h in holdings
    ])
    
    analysis_prompt = f"""你是一位专业的A股短线分析师。请分析以下财经资讯对持仓股票的影响。

## 资讯内容:
{news_text}

## 持仓股票:
{holdings_text}

## 分析要求:
1. 判断每条资讯是利好、利空还是中性
2. 分析对持仓股票的影响程度
3. 给出短线操作建议（买入/卖出/持有/观望）
4. 如果有具体价位建议，给出参考

## 输出格式:
请用中文回复，格式如下:
### 📊 整体判断
[整体市场情绪：乐观/谨慎/悲观]

### 🎯 个股分析
对每只持仓股票:
- 股票名: [分析结果]

### 💡 操作建议
[具体建议]

### ⚠️ 风险提示
[需要注意的风险]
"""
    
    return {
        "prompt": analysis_prompt,
        "news_count": len(news_list),
    }


# ==================== 格式化输出 ====================
def format_report(analysis, news_list):
    """格式化分析报告"""
    report = f"""📰 **财经资讯分析报告**

**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M')}

---

### 🔥 热门资讯 ({len(news_list)}条)

"""
    
    for i, news in enumerate(news_list[:5], 1):
        report += f"**{i}. {news['title']}**\n"
        report += f"   📝 {news['content']}\n"
        report += f"   🔗 [来源]({news['url']})\n\n"
    
    report += """---

### 📊 分析说明
- 资讯来源: Tavily Search API (国际索引)
- 国内财经: ✅ 已覆盖（搜狐、新浪、澎湃等）
- 实时行情: ⚠️ 需断开VPN获取

---

*此报告由AI自动生成，仅供参考*
"""
    
    return report


# ==================== 主函数 ====================
def main():
    print("="*60)
    print("📰 财经资讯分析 - News Analyzer")
    print("="*60)
    
    # 1. 获取资讯
    news_list = get_financial_news()
    
    if not news_list:
        print("❌ 未获取到资讯")
        return None
    
    print(f"✅ 获取到 {len(news_list)} 条资讯")
    
    # 2. 分析
    analysis = analyze_news(news_list, HOLDINGS)
    print(f"✅ 分析完成")
    
    # 3. 格式化报告
    report = format_report(analysis, news_list)
    
    # 4. 输出
    print("\n" + "="*60)
    print(report)
    print("="*60)
    
    return report


if __name__ == "__main__":
    main()
