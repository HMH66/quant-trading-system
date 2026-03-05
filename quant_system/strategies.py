#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
量化交易系统 - 策略模板
用户可以在这里编写自己的交易策略
"""

import pandas as pd
import numpy as np


# ============ 策略基类 ============

class Strategy:
    """策略基类"""
    
    def __init__(self, name="Base Strategy"):
        self.name = name
        self.positions = {}  # 持仓
    
    def generate_signal(self, date, symbol, data, quote=None):
        """
        生成交易信号
        @param date: 当前日期
        @param symbol: 股票代码
        @param data: 历史数据 DataFrame
        @param quote: 实时行情 dict
        @return: 'buy'/'sell'/'hold'
        """
        return 'hold'
    
    def on_bar(self, date, symbol, data):
        """
        每次K线回调
        @param date: 当前日期
        @param symbol: 股票代码
        @param data: 历史数据 DataFrame
        """
        pass


# ============ 策略1: 均线交叉策略 ============

class MAOverlayStrategy(Strategy):
    """均线交叉策略"""
    
    def __init__(self, fast=5, slow=20):
        super().__init__("MA Overlay")
        self.fast = fast
        self.slow = slow
    
    def generate_signal(self, date, symbol, data, quote=None):
        # 获取历史数据
        hist = data[data['date'] < date].tail(self.slow + 5)
        
        if len(hist) < self.slow:
            return 'hold'
        
        # 计算均线
        ma_fast = hist['close'].tail(self.fast).mean()
        ma_slow = hist['close'].tail(self.slow).mean()
        
        # 前一时刻均线
        ma_fast_prev = hist['close'].tail(self.fast + 1).iloc[:-1].mean()
        ma_slow_prev = hist['close'].tail(self.slow + 1).iloc[:-1].mean()
        
        # 金叉买入
        if ma_fast_prev <= ma_slow_prev and ma_fast > ma_slow:
            return 'buy'
        
        # 死叉卖出
        if ma_fast_prev >= ma_slow_prev and ma_fast < ma_slow:
            return 'sell'
        
        return 'hold'


# ============ 策略2: 缠论策略 ============

class ChanTheoryStrategy(Strategy):
    """缠论策略"""
    
    def __init__(self):
        super().__init__("Chan Theory")
    
    def generate_signal(self, date, symbol, data, quote=None):
        hist = data[data['date'] < date].tail(30)
        
        if len(hist) < 30:
            return 'hold'
        
        # 识别底分型
        highs = hist['high'].tolist()
        lows = hist['low'].tolist()
        
        # 底分型
        bottom_count = 0
        for i in range(1, len(hist) - 1):
            if lows[i] < lows[i-1] and lows[i] < lows[i+1]:
                bottom_count += 1
        
        # 顶分型
        top_count = 0
        for i in range(1, len(hist) - 1):
            if highs[i] > highs[i-1] and highs[i] > highs[i+1]:
                top_count += 1
        
        # 底分型 + 前面有顶分型 = 可能的一买
        if bottom_count >= 1 and top_count >= 1:
            return 'buy'
        
        # 顶分型 = 卖出信号
        if top_count >= 2:
            return 'sell'
        
        return 'hold'


# ============ 策略3: 动量策略 ============

class MomentumStrategy(Strategy):
    """动量策略"""
    
    def __init__(self, lookback=20, threshold=5):
        super().__init__("Momentum")
        self.lookback = lookback
        self.threshold = threshold
    
    def generate_signal(self, date, symbol, data, quote=None):
        hist = data[data['date'] < date].tail(self.lookback + 5)
        
        if len(hist) < self.lookback:
            return 'hold'
        
        # 计算涨幅
        recent = hist['close'].tail(5).iloc[-1]
        old = hist['close'].iloc[0]
        change_pct = (recent - old) / old * 100
        
        # 涨幅超过阈值且放量
        if change_pct > self.threshold:
            # 检查成交量
            recent_vol = hist['volume'].tail(5).mean()
            old_vol = hist['volume'].iloc[:-5].mean()
            
            if recent_vol > old_vol * 1.3:
                return 'buy'
        
        # 跌幅超过阈值
        if change_pct < -self.threshold:
            return 'sell'
        
        return 'hold'


# ============ 策略4: 突破策略 ============

class BreakoutStrategy(Strategy):
    """突破策略"""
    
    def __init__(self, lookback=20):
        super().__init__("Breakout")
        self.lookback = lookback
    
    def generate_signal(self, date, symbol, data, quote=None):
        hist = data[data['date'] < date].tail(self.lookback + 5)
        
        if len(hist) < self.lookback:
            return 'hold'
        
        # 20日高点
        high_20 = hist['high'].tail(self.lookback).max()
        current_price = hist['close'].iloc[-1]
        
        # 突破20日高点
        if current_price > high_20:
            return 'buy'
        
        # 跌破10日低点
        low_10 = hist['low'].tail(10).min()
        if current_price < low_10:
            return 'sell'
        
        return 'hold'


# ============ 策略5: 多因子综合策略 ============

class MultiFactorStrategy(Strategy):
    """多因子综合策略"""
    
    def __init__(self):
        super().__init__("Multi Factor")
    
    def generate_signal(self, date, symbol, data, quote=None):
        hist = data[data['date'] < date].tail(60)
        
        if len(hist) < 30:
            return 'hold'
        
        score = 0
        
        # 因子1: 均线多头
        ma5 = hist['close'].tail(5).mean()
        ma10 = hist['close'].tail(10).mean()
        ma20 = hist['close'].tail(20).mean()
        
        if ma5 > ma10 > ma20:
            score += 1
        
        # 因子2: 缩量回调
        recent_vol = hist['volume'].tail(5).mean()
        avg_vol = hist['volume'].tail(20).mean()
        
        if recent_vol < avg_vol * 0.7:
            score += 1
        
        # 因子3: 底分型
        lows = hist['low'].tail(5).tolist()
        if len(lows) >= 3:
            if lows[-2] < lows[-3] and lows[-2] < lows[-1]:
                score += 1
        
        # 因子4: RSI超卖
        delta = hist['close'].diff()
        gain = delta.where(delta > 0, 0).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        
        if rsi.iloc[-1] < 30:
            score += 1
        
        # 综合打分
        if score >= 3:
            return 'buy'
        elif score <= 0:
            return 'sell'
        
        return 'hold'


# ============ 策略工厂 ============

def get_strategy(strategy_name):
    """
    获取策略实例
    @param strategy_name: 策略名称
    @return: Strategy 实例
    """
    strategies = {
        'ma': MAOverlayStrategy,
        'ma_overlay': MAOverlayStrategy,
        'chan': ChanTheoryStrategy,
        'chan_theory': ChanTheoryStrategy,
        'momentum': MomentumStrategy,
        'breakout': BreakoutStrategy,
        'multifactor': MultiFactorStrategy,
        'multi_factor': MultiFactorStrategy,
    }
    
    strategy_class = strategies.get(strategy_name.lower())
    
    if strategy_class:
        return strategy_class()
    
    return None


# ============ 主函数 ============

if __name__ == "__main__":
    # 测试策略
    print("策略模板测试")
    print("可用策略: ma, chan, momentum, breakout, multifactor")
    
    strategy = get_strategy('ma')
    print(f"当前策略: {strategy.name if strategy else 'None'}")
