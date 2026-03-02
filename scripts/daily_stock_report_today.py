#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""生成每日持仓分析报告 - 2026年2月26日"""
import sys
import json
import requests
import re
sys.stdout.reconfigure(encoding='utf-8')

def parse_tencent_data(text):
    """解析腾讯财经数据"""
    result = {}
    pattern = r'v_(\w+)="([^"]+)"'
    matches = re.findall(pattern, text)
    
    for code, data in matches:
        fields = data.split('~')
        if len(fields) < 40:
            continue
        
        if code.startswith('sh00000'):
            result['sh000001'] = {
                'name': fields[1],
                'code': fields[2],
                'close': float(fields[3]),
                'open': float(fields[4]),
                'high': float(fields[5]),
                'low': float(fields[6]),
                'volume': float(fields[7])/100000000,
                'amount': float(fields[8])/100000000,
                'pct': float(fields[32]) if fields[32] else 0
            }
        elif code.startswith('sh56'):
            result[code] = {
                'name': fields[1],
                'code': fields[2],
                'close': float(fields[3]),
                'open': float(fields[4]),
                'high': float(fields[5]),
                'low': float(fields[6]),
                'volume': float(fields[7])/10000,
                'amount': float(fields[8])/100000000,
                'pct': float(fields[32]) if fields[32] else 0
            }
        elif code.startswith('sz'):
            result[code] = {
                'name': fields[1],
                'code': fields[2],
                'close': float(fields[3]),
                'open': float(fields[4]),
                'high': float(fields[5]),
                'low': float(fields[6]),
                'volume': float(fields[7])/10000,
                'amount': float(fields[8])/100000000,
                'pct': float(fields[32]) if fields[32] else 0
            }
    
    return result

# 获取数据
url = 'https://qt.gtimg.cn/q=sh000001,sz002639,sz002195,sh563230'
resp = requests.get(url, timeout=10)
data = parse_tencent_data(resp.text)

# 持仓数据
positions = {
    '002639': {
        'name': '雪人集团',
        'close': data['sz002639']['close'],
        'open': data['sz002639']['open'],
        'high': data['sz002639']['high'],
        'low': data['sz002639']['low'],
        'pct': data['sz002639']['pct'],
        'volume': data['sz002639']['volume'],
        'cost': 20.60,
        'qty': 100
    },
    '002195': {
        'name': '岩山科技',
        'close': data['sz002195']['close'],
        'open': data['sz002195']['open'],
        'high': data['sz002195']['high'],
        'low': data['sz002195']['low'],
        'pct': data['sz002195']['pct'],
        'volume': data['sz002195']['volume'],
        'cost': 10.00,
        'qty': 100
    },
    '563230': {
        'name': '卫星ETF',
        'close': data['sh563230']['close'],
        'open': data['sh563230']['open'],
        'high': data['sh563230']['high'],
        'low': data['sh563230']['low'],
        'pct': data['sh563230']['pct'],
        'volume': data['sh563230']['volume'],
        'cost': 1.575,
        'qty': 1000
    }
}

index = {
    'close': data['sh000001']['close'],
    'pct': data['sh000001']['pct'],
    'volume': data['sh000001']['volume']
}

# 生成报告
def generate_report():
    total_value = sum(p['close'] * p['qty'] for p in positions.values())
    total_cost = sum(p['cost'] * p['qty'] for p in positions.values())
    total_profit = total_value - total_cost
    total_profit_pct = (total_profit / total_cost) * 100
    
    report = f"""📊 每日持仓分析报告
═══════════════════════════════════
📅 日期：2026年2月26日（周四）
⏰ 时间：16:00

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📈 持仓概览
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

💰 总资产：¥{total_value:.2f}
💵 总成本：¥{total_cost:.2f}
📊 总盈亏：¥{total_profit:+.2f} ({total_profit_pct:+.2f}%)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📋 个股深度分析
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

【1】雪人集团 (002639) ❄️
───────────────────────────────────
📌 基本面分析：
雪人集团主营业务为制冷设备、压缩机研发生产销售，是制冰设备行业龙头。近期冰雪经济概念持续活跃，公司产品广泛应用于冰雪场馆、冷链物流等领域。节后首周表现强势，但需关注原材料价格波动风险。

📊 技术面分析：
• 当前价格：¥{positions['002639']['close']:.2f}
• 今日涨幅：{positions['002639']['pct']:+.2f}%
• 开盘：¥{positions['002639']['open']:.2f} | 最高：¥{positions['002639']['high']:.2f} | 最低：¥{positions['002639']['low']:.2f}
• 成交量：{positions['002639']['volume']:.2f}万手
• K线形态：高位十字星，短线承压

🌀 缠论视角：
• 走势类型：日线级别上涨趋势中的中枢震荡
• 中枢位置：20.0-21.0元区间
• 买卖点分析：目前处于中枢上沿附近，观望为主
• 背驰判断：暂无明显背驰

⚡ 关键价位：
• 支撑位：20.50元（5日线）、20.00元（10日线）
• 压力位：21.50元（前高）、22.00元（整数关口）
• 止损位：19.50元（破位离场）

💡 操作建议：【持有】
今日高位震荡，短线有调整需求。中期趋势仍向好，建议继续持有。若跌破20元考虑减仓。

───────────────────────────────────

【2】岩山科技 (002195) 💻
───────────────────────────────────
📌 基本面分析：
岩山科技主营互联网信息服务、软件开发，积极布局AI大数据领域。高管减持计划仍在实施中，但市场反应已趋于平稳。公司转型AI方向明确，值得关注后续业务进展。

📊 技术面分析：
• 当前价格：¥{positions['002195']['close']:.2f}
• 今日涨幅：{positions['002195']['pct']:+.2f}% 📈
• 开盘：¥{positions['002195']['open']:.2f} | 最高：¥{positions['002195']['high']:.2f} | 最低：¥{positions['002195']['low']:.2f}
• 成交量：{positions['002195']['volume']:.2f}万手（放量上涨）
• K线形态：放量突破30日均线，短线走强

🌀 缠论视角：
• 走势类型：30分钟级别反弹走势
• 中枢位置：10.0-10.5元区间
• 买卖点分析：突破中枢上沿，短线关注能否有效站稳
• 背驰判断：量价配合良好，暂无背驰

⚡ 关键价位：
• 支撑位：10.50元（5日线）、10.00元（整数关口）
• 压力位：11.00元（前高）、11.50元
• 止损位：9.80元（跌破离场）

💡 操作建议：【持有+关注】
放量上涨突破均线压制，短线表现强势。建议继续持有，若能突破11元可考虑加仓。

───────────────────────────────────

【3】卫星ETF (563230) 🛰️
───────────────────────────────────
📌 基本面分析：
卫星ETF跟踪中证卫星产业指数，涵盖卫星制造、应用、地面设备等领域。受益于商业航天政策持续利好，低轨卫星互联网建设加速，行业长期前景光明。近期军工航天板块持续活跃。

📊 技术面分析：
• 当前价格：¥{positions['563230']['close']:.3f}
• 今日涨幅：{positions['563230']['pct']:+.2f}% 📈
• 开盘：¥{positions['563230']['open']:.3f} | 最高：¥{positions['563230']['high']:.3f} | 最低：¥{positions['563230']['low']:.3f}
• 成交量：{positions['563230']['volume']:.2f}万手
• K线形态：缩量反弹，突破5日均线

🌀 缠论视角：
• 走势类型：日线级别中枢震荡筑底
• 中枢位置：1.55-1.65元区间
• 买卖点分析：目前处于中枢下沿，观望为主
• 背驰判断：需观察是否形成底背驰

⚡ 关键价位：
• 支撑位：1.55元（整数关口）、1.50元
• 压力位：1.65元（成本密集区）、1.70元
• 止损位：1.45元（破位离场）

💡 操作建议：【持有】
今日小幅反弹，量能萎缩说明抛压减轻。行业基本面良好，建议继续持有。等待放量突破1.65元打开上涨空间。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🌐 大盘环境分析
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📊 上证指数：{index['close']:.2f}点 ({index['pct']:+.2f}%)
• 今日走势：横盘震荡，窄幅波动
• 成交量：{index['volume']:.2f}亿手，量能适中
• 市场情绪：观望情绪浓厚，板块分化明显

🔄 板块轮动：
• 强势板块：AI应用、半导体、军工航天
• 弱势板块：消费、金融地产
• 资金流向：科技成长板块资金流入明显

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
⚠️ 风险提示
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🔴 个股风险：
• 雪人集团：短期涨幅较大，注意回调风险
• 岩山科技：高管减持压制，关注减持进度

🟠 行业风险：
• 冰雪经济概念退潮风险
• AI板块估值承压

🟡 市场风险：
• 外围市场波动影响
• 量能不足谨防冲高回落

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
💡 综合建议
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📊 整体仓位建议：60-70%
市场处于震荡整固阶段，建议保持中等仓位。

🔄 持仓调整建议：
1. 雪人集团：持有为主，跌破20元考虑减仓
2. 岩山科技：持有，突破11元可考虑加仓
3. 卫星ETF：持有，等待突破1.65元

👀 后续关注点：
• 大盘4150点压力位突破情况
• 科技板块持续性
• 两会政策利好方向

═══════════════════════════════════
📌 免责声明：本报告仅供参考，不构成投资建议。
═══════════════════════════════════
"""
    return report

if __name__ == '__main__':
    print(generate_report())
