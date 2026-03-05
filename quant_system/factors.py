#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
量化交易系统 - 因子计算模块
功能：计算各类因子得分
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# ============ 缠论因子 ============

def calc_fraction(klines):
    """
    计算分型因子
    @param klines: K线数据 list
    @return: dict
    """
    if not klines or len(klines) < 5:
        return {'score': 0, 'type': None}
    
    highs = [k.get('最高') or k.get('high', 0) for k in klines[-5:]]
    lows = [k.get('最低') or k.get('low', 0) for k in klines[-5:]]
    
    # 顶分型
    for i in range(1, len(klines) - 1):
        if highs[i] > highs[i-1] and highs[i] > highs[i+1]:
            return {'score': 5, 'type': '顶分型', 'position': '高位'}
    
    # 底分型
    for i in range(1, len(klines) - 1):
        if lows[i] < lows[i-1] and lows[i] < lows[i+1]:
            return {'score': 15, 'type': '底分型', 'position': '低位'}
    
    return {'score': 0, 'type': None}


def calc_brush(klines):
    """
    计算笔方向因子
    @param klines: K线数据
    @return: dict
    """
    if not klines or len(klines) < 5:
        return {'score': 0, 'direction': None}
    
    closes = [k.get('收盘') or k.get('close', 0) for k in klines[-5:]]
    
    if closes[-1] > closes[0]:
        return {'score': 10, 'direction': '向上', 'strength': '强势'}
    elif closes[-1] < closes[0]:
        return {'score': -5, 'direction': '向下', 'strength': '弱势'}
    
    return {'score': 0, 'direction': '横盘'}


def calc_center(klines, current_price):
    """
    计算中枢因子
    @param klines: K线数据
    @param current_price: 当前价格
    @return: dict
    """
    if not klines or len(klines) < 20:
        return {'score': 0, 'exists': False}
    
    # 取中间1/3区域
    start = len(klines) // 3
    end = len(klines) * 2 // 3
    mid = klines[start:end]
    
    highs = [k.get('最高') or k.get('high', 0) for k in mid]
    lows = [k.get('最低') or k.get('low', 0) for k in mid]
    
    center_high = min(highs)
    center_low = max(lows)
    
    if center_high > center_low:
        # 计算价格与中枢的位置关系
        if current_price < center_low:
            # 股价在中枢下方，有反弹空间
            score = 5
            position = '中枢下方'
        elif current_price > center_high:
            # 股价突破中枢，可能继续上涨
            score = 5
            position = '中枢上方'
        else:
            # 股价在中枢内
            score = 0
            position = '中枢内'
        
        return {
            'score': score,
            'exists': True,
            'high': center_high,
            'low': center_low,
            'position': position
        }
    
    return {'score': 0, 'exists': False}


def calc_divergence(klines):
    """
    计算背驰因子
    @param klines: K线数据
    @return: dict
    """
    if not klines or len(klines) < 30:
        return {'score': 0, 'type': None}
    
    recent = klines[-10:]
    previous = klines[-20:-10]
    
    # 价格
    recent_high = max([k.get('最高') or k.get('high', 0) for k in recent])
    previous_high = max([k.get('最高') or k.get('high', 0) for k in previous])
    recent_low = min([k.get('最低') or k.get('low', 0) for k in recent])
    previous_low = min([k.get('最低') or k.get('low', 0) for k in previous])
    
    # 成交量
    recent_vol = sum([k.get('成交量') or k.get('volume', 0) for k in recent])
    previous_vol = sum([k.get('成交量') or k.get('volume', 0) for k in previous])
    
    vol_ratio = recent_vol / previous_vol if previous_vol > 0 else 1
    
    # 顶背驰：价格上涨但成交量不配合
    if recent_high > previous_high and vol_ratio < 1.2:
        return {'score': -10, 'type': '顶背驰', 'signal': '⚠️'}
    
    # 底背驰：价格下跌但成交量萎缩
    if recent_low < previous_low and vol_ratio < 1.2:
        return {'score': 10, 'type': '底背驰', 'signal': '📈'}
    
    return {'score': 0, 'type': None}


# ============ 技术因子 ============

def calc_ma(klines):
    """
    计算均线因子
    @param klines: K线数据
    @return: dict
    """
    if not klines or len(klines) < 20:
        return {'score': 0, 'pattern': None}
    
    closes = [k.get('收盘') or k.get('close', 0) for k in klines]
    
    ma5 = sum(closes[-5:]) / 5
    ma10 = sum(closes[-10:]) / 10
    ma20 = sum(closes[-20:]) / 20
    
    # 多头排列
    if ma5 > ma10 > ma20:
        return {'score': 25, 'pattern': '多头排列', 'ma5': ma5, 'ma10': ma10, 'ma20': ma20}
    # 空头排列
    elif ma5 < ma10 < ma20:
        return {'score': -15, 'pattern': '空头排列'}
    # 均线缠绕
    else:
        return {'score': 0, 'pattern': '缠绕'}


def calc_macd(klines):
    """
    计算MACD因子
    @param klines: K线数据
    @return: dict
    """
    if not klines or len(klines) < 35:
        return {'score': 0, 'signal': None}
    
    closes = [k.get('收盘') or k.get('close', 0) for k in klines]
    s = pd.Series(closes)
    
    # 计算 EMA
    ema12 = s.ewm(span=12).mean()
    ema26 = s.ewm(span=26).mean()
    dif = ema12 - ema26
    dea = dif.ewm(span=9).mean()
    macd = (dif - dea) * 2
    
    # 当前值
    current_dif = dif.iloc[-1]
    current_dea = dea.iloc[-1]
    current_macd = macd.iloc[-1]
    
    # 前一值
    prev_dif = dif.iloc[-2]
    prev_dea = dea.iloc[-2]
    
    # 金叉：DIF从下往上穿过DEA
    if prev_dif < prev_dea and current_dif > current_dea:
        return {'score': 20, 'signal': '金叉', 'dif': current_dif, 'dea': current_dea}
    
    # 死叉：DIF从上往下穿过DEA
    elif prev_dif > prev_dea and current_dif < current_dea:
        return {'score': -15, 'signal': '死叉'}
    
    # DIF和DEA都在0轴上方
    elif current_dif > 0 and current_dea > 0:
        return {'score': 10, 'signal': '多头'}
    
    return {'score': 0, 'signal': '观望'}


def calc_rsi(klines):
    """
    计算RSI因子
    @param klines: K线数据
    @return: dict
    """
    if not klines or len(klines) < 15:
        return {'score': 0, 'zone': None}
    
    closes = [k.get('收盘') or k.get('close', 0) for k in klines]
    delta = pd.Series(closes).diff()
    
    gain = delta.where(delta > 0, 0).rolling(window=14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
    
    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))
    current_rsi = rsi.iloc[-1]
    
    # 超卖区域，可能反弹
    if current_rsi < 30:
        return {'score': 15, 'zone': '超卖', 'value': current_rsi}
    # 超买区域，可能回调
    elif current_rsi > 70:
        return {'score': -10, 'zone': '超买', 'value': current_rsi}
    # 健康区域
    elif 40 < current_rsi < 60:
        return {'score': 5, 'zone': '中性', 'value': current_rsi}
    
    return {'score': 0, 'zone': '正常', 'value': current_rsi}


def calc_volume_price(klines):
    """
    计算量价配合因子
    @param klines: K线数据
    @return: dict
    """
    if not klines or len(klines) < 10:
        return {'score': 0, 'pattern': None}
    
    recent = klines[-5:]
    prev = klines[-10:-5]
    
    # 成交量
    recent_vol = sum([k.get('成交量') or k.get('volume', 0) for k in recent])
    prev_vol = sum([k.get('成交量') or k.get('volume', 0) for k in prev])
    
    # 价格
    recent_close = recent[-1].get('收盘') or recent[-1].get('close', 0)
    prev_close = prev[-1].get('收盘') or prev[-1].get('close', 0)
    
    vol_ratio = recent_vol / prev_vol if prev_vol > 0 else 1
    price_change = (recent_close - prev_close) / prev_close * 100 if prev_close > 0 else 0
    
    # 量价齐升
    if vol_ratio > 1.3 and price_change > 3:
        return {'score': 20, 'pattern': '量价齐升', 'vol_ratio': vol_ratio}
    
    # 放量上涨
    if vol_ratio > 1.5 and price_change > 0:
        return {'score': 15, 'pattern': '放量上涨', 'vol_ratio': vol_ratio}
    
    # 缩量下跌（可能见底）
    if vol_ratio < 0.7 and price_change < -3:
        return {'score': 10, 'pattern': '缩量下跌', 'vol_ratio': vol_ratio}
    
    # 放量下跌
    if vol_ratio > 1.3 and price_change < -3:
        return {'score': -10, 'pattern': '放量下跌', 'vol_ratio': vol_ratio}
    
    return {'score': 0, 'pattern': '一般'}


def calc_breakout(klines):
    """
    计算突破因子
    @param klines: K线数据
    @return: dict
    """
    if not klines or len(klines) < 20:
        return {'score': 0, 'type': None}
    
    highs = [k.get('最高') or k.get('high', 0) for k in klines[-20:]]
    lows = [k.get('最低') or k.get('low', 0) for k in klines[-20:]]
    
    current_price = klines[-1].get('收盘') or klines[-1].get('close', 0)
    
    # 20日新高
    if current_price == max(highs):
        return {'score': 15, 'type': '20日新高'}
    
    # 20日新低
    if current_price == min(lows):
        return {'score': -10, 'type': '20日新低'}
    
    # 平台突破
    recent_high = max(highs[-5:])
    if current_price > recent_high * 1.02:
        return {'score': 15, 'type': '平台突破'}
    
    return {'score': 0, 'type': None}


# ============ 资金因子 ============

def calc_money_flow(money_flow_data):
    """
    计算资金流向因子
    @param money_flow_data: 资金流向数据 dict
    @return: dict
    """
    if not money_flow_data or 'error' in money_flow_data:
        return {'score': 0, 'flow': '不确定'}
    
    try:
        net_main = money_flow_data.get('net_inflow_main', 0)
        main_ratio = money_flow_data.get('main_ratio', 0)
        
        # 主力净流入
        if net_main > 100000000:  # 1亿以上
            return {'score': 15, 'flow': '强净流入', 'amount': net_main}
        elif net_main > 50000000:  # 5000万以上
            return {'score': 10, 'flow': '净流入', 'amount': net_main}
        elif net_main > 0:
            return {'score': 5, 'flow': '小幅净流入', 'amount': net_main}
        elif net_main > -50000000:
            return {'score': 0, 'flow': '小幅净流出', 'amount': net_main}
        else:
            return {'score': -10, 'flow': '净流出', 'amount': net_main}
            
    except:
        return {'score': 0, 'flow': '数据异常'}


def calc_north_money(north_data):
    """
    计算北向资金因子
    @param north_data: 北向资金数据
    @return: dict
    """
    if not north_data or 'error' in north_data:
        return {'score': 0, 'flow': '不确定'}
    
    try:
        inflow = north_data.get('inflow', 0)
        
        if inflow > 500000000:  # 5亿
            return {'score': 15, 'flow': '大幅买入'}
        elif inflow > 100000000:
            return {'score': 10, 'flow': '净买入'}
        elif inflow > 0:
            return {'score': 5, 'flow': '小幅买入'}
        elif inflow > -100000000:
            return {'score': 0, 'flow': '小幅卖出'}
        else:
            return {'score': -10, 'flow': '净卖出'}
            
    except:
        return {'score': 0, 'flow': '数据异常'}


# ============ 热点因子 ============

def calc_concept_hot(concepts, hot_concepts):
    """
    计算概念热点因子
    @param concepts: 股票所属概念 list
    @param hot_concepts: 热门概念 list
    @return: dict
    """
    if not concepts or not hot_concepts:
        return {'score': 5, 'hot': False}
    
    hot_names = [h.get('板块名称', '') for h in hot_concepts]
    match = [c for c in concepts if c in hot_names]
    
    if len(match) >= 2:
        return {'score': 10, 'hot': True, 'matches': match}
    elif len(match) == 1:
        return {'score': 7, 'hot': True, 'matches': match}
    
    return {'score': 3, 'hot': False}


# ============ 综合评分 ============

def calc_all_factors(quote_data, klines, money_flow_data, north_data, hot_concepts):
    """
    计算所有因子综合得分
    @param quote_data: 实时行情 dict
    @param klines: K线数据 list
    @param money_flow_data: 资金流向 dict
    @param north_data: 北向资金 dict
    @param hot_concepts: 热门概念 list
    @return: dict 综合评分结果
    """
    if not klines or len(klines) < 20:
        return {'error': '数据不足', 'total_score': 0}
    
    current_price = quote_data.get('price', 0) if quote_data else 0
    
    # 缠论因子 (30分)
    fraction = calc_fraction(klines)
    brush = calc_brush(klines)
    center = calc_center(klines, current_price)
    divergence = calc_divergence(klines)
    
    chan_score = fraction['score'] + brush['score'] + center['score'] + divergence['score']
    
    # 技术因子 (25分)
    ma = calc_ma(klines)
    macd = calc_macd(klines)
    rsi = calc_rsi(klines)
    volume_price = calc_volume_price(klines)
    breakout = calc_breakout(klines)
    
    tech_score = (ma['score'] + macd['score'] + rsi['score'] + 
                  volume_price['score'] + breakout['score'])
    
    # 资金因子 (15分)
    money = calc_money_flow(money_flow_data)
    north = calc_north_money(north_data) if north_data else {'score': 0}
    
    money_score = money['score'] + north['score']
    
    # 热点因子 (10分)
    concepts = quote_data.get('concepts', []) if quote_data else []
    concept = calc_concept_hot(concepts, hot_concepts)
    
    # 涨停基因 (10分)
    # 需要另外计算
    
    # 涨跌停因子 (10分)
    zt_score = 0
    if quote_data:
        change = quote_data.get('change', 0)
        if change > 9:
            zt_score = 10  # 涨停基因
        elif change > 7:
            zt_score = 7
        elif change > 5:
            zt_score = 5
    
    # 总分
    total_score = chan_score + tech_score + money_score + concept['score'] + zt_score
    
    # 评级
    if total_score >= 80:
        rating = '🔥极高'
    elif total_score >= 65:
        rating = '⭐高'
    elif total_score >= 50:
        rating = '📊中'
    else:
        rating = '⏳低'
    
    return {
        'total_score': total_score,
        'rating': rating,
        'chan': {
            'score': chan_score,
            'fraction': fraction,
            'brush': brush,
            'center': center,
            'divergence': divergence
        },
        'tech': {
            'score': tech_score,
            'ma': ma,
            'macd': macd,
            'rsi': rsi,
            'volume_price': volume_price,
            'breakout': breakout
        },
        'money': {
            'score': money_score,
            'main': money,
            'north': north
        },
        'concept': {
            'score': concept['score'],
            'hot': concept.get('hot', False),
            'matches': concept.get('matches', [])
        },
        'zt': {
            'score': zt_score
        }
    }


if __name__ == "__main__":
    # 测试
    print("因子计算模块测试")
