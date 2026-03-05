#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
量化交易系统 - 信号生成与风控模块
功能：根据因子得分生成交易信号，执行风控
"""

import json
from datetime import datetime

# ============ 交易信号 ============

class SignalGenerator:
    """交易信号生成器"""
    
    def __init__(self, config=None):
        self.config = config or self.get_default_config()
    
    def get_default_config(self):
        """默认配置"""
        return {
            # 买入条件
            'buy_min_score': 65,       # 最低买入分数
            'buy_min_chan': 10,        # 最低缠论分数
            'buy_require_buy_point': True,  # 是否要求缠论买点
            
            # 卖出条件
            'stop_loss': -7,           # 止损线 (%)
            'stop_profit': 15,         # 止盈线 (%)
            'trailing_stop': 5,        # 移动止损 (%)
            
            # 仓位
            'max_position': 0.5,       # 最大仓位 50%
            'min_position': 0.3,       # 最小仓位 30%
            
            # 风控
            'max_loss_per_day': -5,    # 单日最大亏损
            'max_loss_continuous': 2,  # 连续亏损次数
            'rest_days': 3,            # 休息天数
        }
    
    def check_buy_signal(self, factor_result, position=0):
        """
        检查是否可以买入
        @param factor_result: 因子计算结果 dict
        @param position: 当前持仓比例 float
        @return: dict {can_buy, reason, confidence}
        """
        if not factor_result or 'error' in factor_result:
            return {'can_buy': False, 'reason': '数据不足', 'confidence': 0}
        
        total_score = factor_result.get('total_score', 0)
        chan_score = factor_result.get('chan', {}).get('score', 0)
        
        # 检查持仓是否已满
        if position >= self.config['max_position']:
            return {'can_buy': False, 'reason': '仓位已满', 'confidence': 0}
        
        # 检查综合分数
        if total_score < self.config['buy_min_score']:
            return {'can_buy': False, 
                    'reason': f'分数不足 ({total_score} < {self.config["buy_min_score"]})', 
                    'confidence': total_score / 100}
        
        # 检查缠论分数
        if self.config['buy_require_buy_point'] and chan_score < self.config['buy_min_chan']:
            return {'can_buy': False, 
                    'reason': f'缠论分数不足 ({chan_score} < {self.config["buy_min_chan"]})', 
                    'confidence': total_score / 100}
        
        # 检查买点信号
        chan = factor_result.get('chan', {})
        divergence = chan.get('divergence', {})
        center = chan.get('center', {})
        fraction = chan.get('fraction', {})
        
        buy_signals = []
        
        # 底背驰
        if divergence.get('type') == '底背驰':
            buy_signals.append('底背驰')
        
        # 底分型
        if fraction.get('type') == '底分型':
            buy_signals.append('底分型')
        
        # 股价在中枢下方
        if center.get('exists') and center.get('position') == '中枢下方':
            buy_signals.append('中枢下方')
        
        # 技术面买入信号
        tech = factor_result.get('tech', {})
        if tech.get('macd', {}).get('signal') == '金叉':
            buy_signals.append('MACD金叉')
        if tech.get('ma', {}).get('pattern') == '多头排列':
            buy_signals.append('均线多头')
        
        # 资金面买入信号
        money = factor_result.get('money', {})
        if money.get('main', {}).get('score', 0) > 5:
            buy_signals.append('主力净流入')
        
        # 综合判断
        if len(buy_signals) >= 2:
            confidence = min(total_score / 100, 1.0)
            return {
                'can_buy': True,
                'reason': f'买入信号: {", ".join(buy_signals)}',
                'confidence': confidence,
                'signals': buy_signals,
                'suggest_position': self._calculate_position(total_score, confidence)
            }
        elif total_score >= 75:
            # 分数很高但信号一般，也可以买入
            return {
                'can_buy': True,
                'reason': f'高分可买: {total_score}分',
                'confidence': total_score / 100,
                'signals': buy_signals,
                'suggest_position': self.config['min_position']
            }
        
        return {'can_buy': False, 'reason': '信号不足', 'confidence': 0}
    
    def check_sell_signal(self, current_price, buy_price, position_pnl, holding_days):
        """
        检查是否需要卖出
        @param current_price: 当前价格 float
        @param buy_price: 买入价格 float
        @param position_pnl: 持仓盈亏比例 (%) float
        @param holding_days: 持仓天数 int
        @return: dict {should_sell, reason, action}
        """
        if current_price <= 0 or buy_price <= 0:
            return {'should_sell': False, 'reason': '价格数据异常'}
        
        # 止损
        if position_pnl <= self.config['stop_loss']:
            return {
                'should_sell': True,
                'reason': f'触发止损 ({position_pnl:.1f}%)',
                'action': '止损'
            }
        
        # 止盈
        if position_pnl >= self.config['stop_profit']:
            return {
                'should_sell': True,
                'reason': f'触发止盈 ({position_pnl:.1f}%)',
                'action': '止盈'
            }
        
        # 移动止损（盈利超过止盈线后）
        if position_pnl >= self.config['stop_profit'] * 0.8:
            trailing_stop = self.config['trailing_stop']
            if position_pnl <= trailing_stop:
                return {
                    'should_sell': True,
                    'reason': f'移动止损触发',
                    'action': '移动止损'
                }
        
        # 持仓过久（超过10天无明显涨幅）
        if holding_days > 10 and position_pnl < 3:
            return {
                'should_sell': True,
                'reason': '持仓过久且无涨幅',
                'action': '调仓'
            }
        
        return {'should_sell': False, 'reason': '持有'}
    
    def _calculate_position(self, score, confidence):
        """计算建议仓位"""
        # 分数越高、信心越足，仓位越大
        base = self.config['min_position']
        max_add = self.config['max_position'] - base
        
        # 分数贡献
        score_factor = (score - 50) / 50  # 50-100 -> 0-1
        score_factor = max(0, min(1, score_factor))
        
        # 信心贡献
        conf_factor = confidence
        
        # 综合仓位
        position = base + max_add * (score_factor * 0.6 + conf_factor * 0.4)
        
        return round(position, 2)
    
    def generate_signal(self, factor_result, quote_data, position=0, buy_price=0, holding_days=0):
        """
        综合生成交易信号
        @param factor_result: 因子结果 dict
        @param quote_data: 实时行情 dict
        @param position: 当前持仓比例
        @param buy_price: 买入价格
        @param holding_days: 持仓天数
        @return: dict 信号结果
        """
        signal = {
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'symbol': quote_data.get('symbol', ''),
            'current_price': quote_data.get('price', 0),
            'action': '观望',
            'reason': '',
            'confidence': 0,
            'position': position
        }
        
        # 如果有持仓，检查卖出
        if position > 0 and buy_price > 0:
            current_price = quote_data.get('price', 0)
            pnl = (current_price - buy_price) / buy_price * 100
            
            sell_signal = self.check_sell_signal(
                current_price, buy_price, pnl, holding_days
            )
            
            if sell_signal['should_sell']:
                signal['action'] = '卖出'
                signal['reason'] = sell_signal['reason']
                signal['sell_price'] = current_price
                signal['pnl'] = pnl
                return signal
        
        # 检查是否可以买入
        if position < self.config['max_position']:
            buy_signal = self.check_buy_signal(factor_result, position)
            
            if buy_signal['can_buy']:
                signal['action'] = '买入'
                signal['reason'] = buy_signal['reason']
                signal['confidence'] = buy_signal.get('confidence', 0)
                signal['suggest_position'] = buy_signal.get('suggest_position', 0)
        
        return signal


# ============ 风控管理 ============

class RiskManager:
    """风控管理器"""
    
    def __init__(self, config=None):
        self.config = config or self.get_default_config()
        self.reset_daily_stats()
    
    def get_default_config(self):
        """默认风控配置"""
        return {
            'max_daily_loss': -5,      # 单日最大亏损 (%)
            'max_positions': 3,         # 最大持仓数
            'min_cash': 10000,          # 最低保留现金
            'blacklist': [],            # 黑名单股票
            'exchange_hours': {         # 交易时段
                'morning_start': '09:30',
                'morning_end': '11:30',
                'afternoon_start': '13:00',
                'afternoon_end': '15:00'
            }
        }
    
    def reset_daily_stats(self):
        """重置每日统计"""
        self.today_pnl = 0
        self.today_trades = 0
        self.today_loss_count = 0
        self.continuous_loss = 0
        self.rest_until = None
    
    def check_trade_allowed(self, symbol, signal):
        """
        检查是否允许交易
        @param symbol: 股票代码
        @param signal: 交易信号 dict
        @return: dict {allowed, reason}
        """
        # 检查黑名单
        if symbol in self.config['blacklist']:
            return {'allowed': False, 'reason': '股票在黑名单中'}
        
        # 检查是否在休息期
        if self.rest_until:
            now = datetime.now()
            if now < self.rest_until:
                return {
                    'allowed': False, 
                    'reason': f'休息期至 {self.rest_until.strftime("%Y-%m-%d %H:%M")}'
                }
        
        # 检查是否在交易时段
        if not self.is_trading_time():
            return {'allowed': False, 'reason': '非交易时段'}
        
        # 检查是否今日亏损过多
        if self.today_pnl <= self.config['max_daily_loss']:
            return {'allowed': False, 'reason': '今日亏损已达上限'}
        
        return {'allowed': True, 'reason': '允许交易'}
    
    def is_trading_time(self):
        """检查是否在交易时段"""
        now = datetime.now()
        current_time = now.strftime('%H:%M')
        
        hm = current_time.split(':')
        minutes = int(hm[0]) * 60 + int(hm[1])
        
        # 上午时段 09:30-11:30
        morning_start = 9*60 + 30
        morning_end = 11*60 + 30
        
        # 下午时段 13:00-15:00
        afternoon_start = 13*60
        afternoon_end = 15*60
        
        if morning_start <= minutes <= morning_end:
            return True
        if afternoon_start <= minutes <= afternoon_end:
            return True
        
        return False
    
    def update_stats(self, pnl):
        """
        更新每日统计
        @param pnl: 盈亏比例 (%)
        """
        self.today_pnl += pnl
        self.today_trades += 1
        
        if pnl < 0:
            self.today_loss_count += 1
            self.continuous_loss += 1
        else:
            self.continuous_loss = 0
    
    def should_rest(self):
        """
        判断是否需要休息
        @return: dict {should_rest, reason, days}
        """
        # 连续亏损
        if self.continuous_loss >= self.config.get('max_continuous_loss', 2):
            return {
                'should_rest': True,
                'reason': f'连续{self.continuous_loss}笔亏损',
                'days': self.config.get('rest_days', 3)
            }
        
        # 今日亏损过多
        if self.today_pnl <= self.config.get('max_daily_loss', -5):
            return {
                'should_rest': True,
                'reason': '今日亏损已达上限',
                'days': 1
            }
        
        return {'should_rest': False}
    
    def trigger_rest(self, days):
        """触发休息期"""
        from datetime import timedelta
        self.rest_until = datetime.now() + timedelta(days=days)
        self.continuous_loss = 0


# ============ 持仓管理 ============

class PositionManager:
    """持仓管理器"""
    
    def __init__(self):
        self.positions = {}  # {symbol: position_info}
    
    def add_position(self, symbol, buy_price, quantity, buy_time=None):
        """添加持仓"""
        self.positions[symbol] = {
            'symbol': symbol,
            'buy_price': buy_price,
            'quantity': quantity,
            'buy_time': buy_time or datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'holding_days': 0,
            'stop_loss_price': buy_price * 0.93,  # 默认7%止损
            'take_profit_price': buy_price * 1.15  # 默认15%止盈
        }
    
    def remove_position(self, symbol):
        """移除持仓"""
        if symbol in self.positions:
            del self.positions[symbol]
    
    def update_position(self, symbol, current_price):
        """更新持仓状态"""
        if symbol not in self.positions:
            return None
        
        pos = self.positions[symbol]
        
        # 计算盈亏
        pos['current_price'] = current_price
        pos['pnl'] = (current_price - pos['buy_price']) / pos['buy_price'] * 100
        pos['pnl_amount'] = (current_price - pos['buy_price']) * pos['quantity']
        
        # 计算持仓天数
        from datetime import datetime
        buy_time = datetime.strptime(pos['buy_time'], '%Y-%m-%d %H:%M:%S')
        pos['holding_days'] = (datetime.now() - buy_time).days
        
        return pos
    
    def get_all_positions(self):
        """获取所有持仓"""
        return list(self.positions.values())
    
    def get_position(self, symbol):
        """获取指定持仓"""
        return self.positions.get(symbol)
    
    def get_total_pnl(self):
        """获取总盈亏"""
        total = 0
        for pos in self.positions.values():
            total += pos.get('pnl_amount', 0)
        return total
    
    def get_position_count(self):
        """获取持仓数量"""
        return len(self.positions)


# ============ 主函数 ============

def generate_trade_signal(symbol, quote_data, klines, money_flow_data, 
                          north_data=None, hot_concepts=None,
                          position=0, buy_price=0, holding_days=0):
    """
    生成交易信号的入口函数
    @param symbol: 股票代码
    @param quote_data: 实时行情
    @param klines: K线数据
    @param money_flow_data: 资金流向
    @param north_data: 北向资金
    @param hot_concepts: 热点概念
    @param position: 当前持仓比例
    @param buy_price: 买入价格
    @param holding_days: 持仓天数
    @return: dict 交易信号
    """
    # 导入因子模块
    from factors import calc_all_factors
    
    # 计算因子得分
    factor_result = calc_all_factors(
        quote_data, klines, money_flow_data, north_data, hot_concepts
    )
    
    # 生成信号
    signal_gen = SignalGenerator()
    signal = signal_gen.generate_signal(
        factor_result, quote_data, position, buy_price, holding_days
    )
    
    # 风控检查
    risk_mgr = RiskManager()
    risk_check = risk_mgr.check_trade_allowed(symbol, signal)
    
    if not risk_check['allowed']:
        signal['action'] = '禁止交易'
        signal['risk_reason'] = risk_check['reason']
    
    return signal


if __name__ == "__main__":
    print("信号生成与风控模块测试")
