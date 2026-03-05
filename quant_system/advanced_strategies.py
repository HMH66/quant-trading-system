#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
量化交易系统 - 高级策略库
功能：多种高级交易策略
"""

import pandas as pd
import numpy as np
from collections import deque


# ============ 策略基类 ============

class Strategy:
    """策略基类"""
    
    def __init__(self, name="Base Strategy"):
        self.name = name
        self.params = {}
        self.data_cache = {}
    
    def set_params(self, **params):
        """设置参数"""
        self.params = params
        return self
    
    def prepare_data(self, df):
        """
        预处理数据
        @param df: DataFrame with 'date', 'open', 'high', 'low', 'close', 'volume'
        """
        df = df.copy()
        
        # 基础指标
        df['ma5'] = df['close'].rolling(5).mean()
        df['ma10'] = df['close'].rolling(10).mean()
        df['ma20'] = df['close'].rolling(20).mean()
        df['ma60'] = df['close'].rolling(60).mean()
        
        # 成交量均线
        df['vol_ma5'] = df['volume'].rolling(5).mean()
        df['vol_ma20'] = df['volume'].rolling(20).mean()
        
        # RSI
        delta = df['close'].diff()
        gain = delta.where(delta > 0, 0).rolling(14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(14).mean()
        rs = gain / loss
        df['rsi'] = 100 - (100 / (1 + rs))
        
        # MACD
        ema12 = df['close'].ewm(span=12).mean()
        ema26 = df['close'].ewm(span=26).mean()
        df['macd'] = ema12 - ema26
        df['macd_signal'] = df['macd'].ewm(span=9).mean()
        df['macd_hist'] = df['macd'] - df['macd_signal']
        
        # ATR
        high_low = df['high'] - df['low']
        high_close = abs(df['high'] - df['close'].shift())
        low_close = abs(df['low'] - df['close'].shift())
        ranges = pd.concat([high_low, high_close, low_close], axis=1)
        df['tr'] = ranges.max(axis=1)
        df['atr'] = df['tr'].rolling(14).mean()
        
        # KDJ
        low_n = df['low'].rolling(9).min()
        high_n = df['high'].rolling(9).max()
        df['k'] = 100 * (df['close'] - low_n) / (high_n - low_n)
        df['d'] = df['k'].rolling(3).mean()
        df['j'] = 3 * df['k'] - 2 * df['d']
        
        self.data_cache = df
        return df
    
    def generate_signal(self, date, symbol):
        """生成信号"""
        return 'hold'


# ============ 策略1: 双均线交叉策略 ============

class DualMAStrategy(Strategy):
    """双均线交叉策略"""
    
    def __init__(self, fast=5, slow=20):
        super().__init__("Dual MA")
        self.fast = fast
        self.slow = slow
    
    def generate_signal(self, date, symbol):
        df = self.data_cache
        if df is None or date not in df['date'].values:
            return 'hold'
        
        hist = df[df['date'] < date].tail(self.slow + 5)
        if len(hist) < self.slow + 2:
            return 'hold'
        
        # 计算均线
        ma_fast = hist['close'].rolling(self.fast).mean().iloc[-1]
        ma_slow = hist['close'].rolling(self.slow).mean().iloc[-1]
        ma_fast_prev = hist['close'].rolling(self.fast).mean().iloc[-2]
        ma_slow_prev = hist['close'].rolling(self.slow).mean().iloc[-2]
        
        # 金叉
        if ma_fast_prev <= ma_slow_prev and ma_fast > ma_slow:
            return 'buy'
        
        # 死叉
        if ma_fast_prev >= ma_slow_prev and ma_fast < ma_slow:
            return 'sell'
        
        return 'hold'


# ============ 策略2: 布林带策略 ============

class BollingerStrategy(Strategy):
    """布林带策略"""
    
    def __init__(self, period=20, std_dev=2):
        super().__init__("Bollinger")
        self.period = period
        self.std_dev = std_dev
    
    def generate_signal(self, date, symbol):
        df = self.data_cache
        if df is None or date not in df['date'].values:
            return 'hold'
        
        hist = df[df['date'] < date].tail(self.period + 5)
        if len(hist) < self.period + 2:
            return 'hold'
        
        # 布林带
        ma = hist['close'].rolling(self.period).mean()
        std = hist['close'].rolling(self.period).std()
        upper = ma + std * self.std_dev
        lower = ma - std * self.std_dev
        
        current_price = hist['close'].iloc[-1]
        
        # 突破上轨卖出
        if current_price > upper.iloc[-1]:
            return 'sell'
        
        # 跌破下轨买入
        if current_price < lower.iloc[-1]:
            return 'buy'
        
        # 回到中轨
        if current_price < ma.iloc[-1]:
            return 'buy'
        
        return 'hold'


# ============ 策略3: RSI 策略 ============

class RSIStrategy(Strategy):
    """RSI 策略"""
    
    def __init__(self, period=14, oversold=30, overbought=70):
        super().__init__("RSI")
        self.period = period
        self.oversold = oversold
        self.overbought = overbought
    
    def generate_signal(self, date, symbol):
        df = self.data_cache
        if df is None or date not in df['date'].values:
            return 'hold'
        
        hist = df[df['date'] < date].tail(self.period + 5)
        if len(hist) < self.period + 2:
            return 'hold'
        
        rsi = hist['rsi'].iloc[-1]
        rsi_prev = hist['rsi'].iloc[-2]
        
        # 超卖金叉
        if rsi_prev < self.oversold and rsi > self.oversold:
            return 'buy'
        
        # 超买死叉
        if rsi_prev > self.overbought and rsi < self.overbought:
            return 'sell'
        
        return 'hold'


# ============ 策略4: MACD 策略 ============

class MACDStrategy(Strategy):
    """MACD 策略"""
    
    def __init__(self, fast=12, slow=26, signal=9):
        super().__init__("MACD")
        self.fast = fast
        self.slow = slow
        self.signal = signal
    
    def generate_signal(self, date, symbol):
        df = self.data_cache
        if df is None or date not in df['date'].values:
            return 'hold'
        
        hist = df[df['date'] < date].tail(50)
        if len(hist) < 30:
            return 'hold'
        
        macd = hist['macd'].iloc[-1]
        macd_prev = hist['macd'].iloc[-2]
        signal = hist['macd_signal'].iloc[-1]
        signal_prev = hist['macd_signal'].iloc[-2]
        
        # 金叉
        if macd_prev <= signal_prev and macd > signal:
            return 'buy'
        
        # 死叉
        if macd_prev >= signal_prev and macd < signal:
            return 'sell'
        
        # 零轴位置
        if macd > 0 and signal > 0:
            return 'hold'  # 多头趋势持有
        
        return 'hold'


# ============ 策略5: 突破策略 ============

class BreakoutStrategy(Strategy):
    """突破策略"""
    
    def __init__(self, lookback=20, atr_multiplier=2):
        super().__init__("Breakout")
        self.lookback = lookback
        self.atr_multiplier = atr_multiplier
    
    def generate_signal(self, date, symbol):
        df = self.data_cache
        if df is None or date not in df['date'].values:
            return 'hold'
        
        hist = df[df['date'] < date].tail(self.lookback + 10)
        if len(hist) < self.lookback + 5:
            return 'hold'
        
        # 20日高点
        high_20 = hist['high'].rolling(self.lookback).max().iloc[-1]
        # 20日低点
        low_20 = hist['low'].rolling(self.lookback).min().iloc[-1]
        
        current_price = hist['close'].iloc[-1]
        atr = hist['atr'].iloc[-1]
        
        # 突破20日高点
        if current_price > high_20:
            return 'buy'
        
        # 跌破20日低点
        if current_price < low_20:
            return 'sell'
        
        # ATR止损
        stop_loss = current_price - atr * self.atr_multiplier
        # 这里需要结合持仓成本判断
        
        return 'hold'


# ============ 策略6: 缠论笔策略 ============

class ChanBrushStrategy(Strategy):
    """缠论笔策略"""
    
    def __init__(self):
        super().__init__("Chan Brush")
    
    def generate_signal(self, date, symbol):
        df = self.data_cache
        if df is None or date not in df['date'].values:
            return 'hold'
        
        hist = df[df['date'] < date].tail(50)
        if len(hist) < 30:
            return 'hold'
        
        # 识别分型
        highs = hist['high'].values
        lows = hist['low'].values
        
        # 顶分型
        top_formed = False
        for i in range(2, len(highs) - 2):
            if highs[i] > highs[i-1] and highs[i] > highs[i+1]:
                if highs[i] > highs[i-2] and highs[i] > highs[i+2]:
                    top_formed = True
                    break
        
        # 底分型
        bottom_formed = False
        for i in range(2, len(lows) - 2):
            if lows[i] < lows[i-1] and lows[i] < lows[i+1]:
                if lows[i] < lows[i-2] and lows[i] < lows[i+2]:
                    bottom_formed = True
                    break
        
        # 笔方向
        closes = hist['close'].values
        if closes[-1] > closes[0]:
            direction = 'up'
        else:
            direction = 'down'
        
        # 买入信号：底分型 + 向上笔
        if bottom_formed and direction == 'up':
            return 'buy'
        
        # 卖出信号：顶分型 + 向下笔
        if top_formed and direction == 'down':
            return 'sell'
        
        return 'hold'


# ============ 策略7: 资金流策略 ============

class MoneyFlowStrategy(Strategy):
    """资金流策略"""
    
    def __init__(self, flow_period=5):
        super().__init__("Money Flow")
        self.flow_period = flow_period
    
    def generate_signal(self, date, symbol):
        df = self.data_cache
        if df is None or date not in df['date'].values:
            return 'hold'
        
        hist = df[df['date'] < date].tail(20)
        if len(hist) < 15:
            return 'hold'
        
        # 成交量放大
        recent_vol = hist['volume'].tail(self.flow_period).mean()
        avg_vol = hist['volume'].rolling(20).mean().iloc[-1]
        
        # 价格上涨 + 放量
        price_change = (hist['close'].iloc[-1] - hist['close'].iloc[-5]) / hist['close'].iloc[-5] * 100
        
        if recent_vol > avg_vol * 1.5 and price_change > 3:
            return 'buy'
        
        if recent_vol > avg_vol * 1.5 and price_change < -3:
            return 'sell'
        
        return 'hold'


# ============ 策略8: 多因子策略 ============

class MultiFactorStrategy(Strategy):
    """多因子综合策略"""
    
    def __init__(self, weights=None):
        super().__init__("Multi Factor")
        self.weights = weights or {
            'ma': 0.25,
            'rsi': 0.25,
            'macd': 0.25,
            'volume': 0.25
        }
    
    def generate_signal(self, date, symbol):
        df = self.data_cache
        if df is None or date not in df['date'].values:
            return 'hold'
        
        hist = df[df['date'] < date].tail(30)
        if len(hist) < 25:
            return 'hold'
        
        score = 0
        
        # 均线因子
        ma5 = hist['ma5'].iloc[-1]
        ma20 = hist['ma20'].iloc[-1]
        if ma5 > ma20:
            score += self.weights.get('ma', 0) * 100
        
        # RSI因子
        rsi = hist['rsi'].iloc[-1]
        if 30 < rsi < 70:
            score += self.weights.get('rsi', 0) * 50
        elif rsi < 30:
            score += self.weights.get('rsi', 0) * 100
        
        # MACD因子
        if hist['macd'].iloc[-1] > hist['macd_signal'].iloc[-1]:
            score += self.weights.get('macd', 0) * 100
        
        # 成交量因子
        if hist['volume'].iloc[-1] > hist['vol_ma20'].iloc[-1]:
            score += self.weights.get('volume', 0) * 100
        
        # 信号判断
        if score >= 70:
            return 'buy'
        elif score <= 30:
            return 'sell'
        
        return 'hold'


# ============ 策略9: 网格策略 ============

class GridStrategy(Strategy):
    """网格策略"""
    
    def __init__(self, grid_count=5, grid_pct=0.02):
        super().__init__("Grid")
        self.grid_count = grid_count
        self.grid_pct = grid_pct
        self.grid_levels = []
        self.positions = {}
    
    def initialize_grid(self, base_price):
        """初始化网格"""
        self.grid_levels = []
        for i in range(self.grid_count):
            level = base_price * (1 - self.grid_pct * (self.grid_count // 2 - i))
            self.grid_levels.append(level)
    
    def generate_signal(self, date, symbol):
        return 'hold'  # 网格策略需要结合持仓判断


# ============ 策略工厂 ============

class StrategyFactory:
    """策略工厂"""
    
    _strategies = {
        'dual_ma': DualMAStrategy,
        'ma': DualMAStrategy,
        'bollinger': BollingerStrategy,
        'bb': BollingerStrategy,
        'rsi': RSIStrategy,
        'macd': MACDStrategy,
        'breakout': BreakoutStrategy,
        'chan': ChanBrushStrategy,
        'chan_brush': ChanBrushStrategy,
        'money_flow': MoneyFlowStrategy,
        'flow': MoneyFlowStrategy,
        'multi_factor': MultiFactorStrategy,
        'multifactor': MultiFactorStrategy,
    }
    
    @classmethod
    def create(cls, strategy_name, **params):
        """创建策略"""
        strategy_class = cls._strategies.get(strategy_name.lower())
        
        if strategy_class is None:
            raise ValueError(f"Unknown strategy: {strategy_name}")
        
        return strategy_class(**params)
    
    @classmethod
    def list_strategies(cls):
        """列出所有策略"""
        return list(cls._strategies.keys())
    
    @classmethod
    def get_info(cls, strategy_name):
        """获取策略信息"""
        info = {
            'dual_ma': {'name': '双均线策略', 'params': {'fast': '快线周期', 'slow': '慢线周期'}},
            'bollinger': {'name': '布林带策略', 'params': {'period': '周期', 'std_dev': '标准差倍数'}},
            'rsi': {'name': 'RSI策略', 'params': {'period': 'RSI周期', 'oversold': '超卖值', 'overbought': '超买值'}},
            'macd': {'name': 'MACD策略', 'params': {'fast': '快线', 'slow': '慢线', 'signal': '信号线'}},
            'breakout': {'name': '突破策略', 'params': {'lookback': '回看周期', 'atr_multiplier': 'ATR倍数'}},
            'chan': {'name': '缠论笔策略', 'params': {}},
            'money_flow': {'name': '资金流策略', 'params': {'flow_period': '资金流周期'}},
            'multi_factor': {'name': '多因子策略', 'params': {}},
        }
        return info.get(strategy_name.lower(), {'name': strategy_name, 'params': {}})


# ============ 主函数 ============

if __name__ == "__main__":
    print("策略库测试")
    print("\n可用策略:")
    for s in StrategyFactory.list_strategies():
        info = StrategyFactory.get_info(s)
        print(f"  - {s}: {info['name']}")
