#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
量化交易系统 - 模拟交易模块
功能：模拟实盘交易，记录订单、持仓、盈亏
"""

import json
import pandas as pd
from datetime import datetime, timedelta
from enum import Enum


# ============ 交易方向 ============

class Direction(Enum):
    LONG = "long"      # 多头
    SHORT = "short"    # 空头


class OrderStatus(Enum):
    PENDING = "pending"      # 待成交
    FILLED = "filled"       # 已成交
    CANCELLED = "cancelled"  # 已取消
    REJECTED = "rejected"   # 已拒绝


# ============ 订单类 ============

class Order:
    """订单"""
    
    def __init__(self, symbol, direction, quantity, price=0, order_type="limit"):
        self.symbol = symbol
        self.direction = direction
        self.quantity = quantity
        self.price = price  # 0 = 市价单
        self.order_type = order_type
        self.status = OrderStatus.PENDING
        self.create_time = datetime.now()
        self.fill_time = None
        self.fill_price = 0
        self.fee = 0
    
    def to_dict(self):
        return {
            'symbol': self.symbol,
            'direction': self.direction.value,
            'quantity': self.quantity,
            'price': self.price,
            'type': self.order_type,
            'status': self.status.value,
            'create_time': self.create_time.strftime('%Y-%m-%d %H:%M:%S'),
            'fill_time': self.fill_time.strftime('%Y-%m-%d %H:%M:%S') if self.fill_time else None,
            'fill_price': self.fill_price,
            'fee': self.fee
        }


# ============ 持仓类 ============

class Position:
    """持仓"""
    
    def __init__(self, symbol):
        self.symbol = symbol
        self.quantity = 0          # 持仓数量
        self.avg_cost = 0         # 平均成本
        self.total_cost = 0       # 总成本
        self.realized_pnl = 0     # 已实现盈亏
        self.unrealized_pnl = 0   # 未实现盈亏
        self.open_time = None     # 建仓时间
        self.last_update = datetime.now()
    
    def update(self, fill_price, quantity, direction):
        """更新持仓"""
        if direction == Direction.LONG:
            # 买入
            new_cost = fill_price * quantity
            self.total_cost += new_cost
            self.quantity += quantity
            self.avg_cost = self.total_cost / self.quantity if self.quantity > 0 else 0
            
            if not self.open_time:
                self.open_time = datetime.now()
        else:
            # 卖出
            if self.quantity >= quantity:
                # 平仓
                self.realized_pnl += (fill_price - self.avg_cost) * quantity
                self.total_cost -= self.avg_cost * quantity
                self.quantity -= quantity
                
                if self.quantity == 0:
                    self.avg_cost = 0
                    self.open_time = None
        
        self.last_update = datetime.now()
    
    def calc_unrealized_pnl(self, current_price):
        """计算未实现盈亏"""
        if self.quantity > 0:
            self.unrealized_pnl = (current_price - self.avg_cost) * self.quantity
        else:
            self.unrealized_pnl = 0
        return self.unrealized_pnl
    
    def to_dict(self):
        return {
            'symbol': self.symbol,
            'quantity': self.quantity,
            'avg_cost': round(self.avg_cost, 2),
            'total_cost': round(self.total_cost, 2),
            'realized_pnl': round(self.realized_pnl, 2),
            'unrealized_pnl': round(self.unrealized_pnl, 2),
            'open_time': self.open_time.strftime('%Y-%m-%d %H:%M:%S') if self.open_time else None,
            'last_update': self.last_update.strftime('%Y-%m-%d %H:%M:%S')
        }


# ============ 模拟交易引擎 ============

class SimTradeEngine:
    """模拟交易引擎"""
    
    def __init__(self, initial_capital=100000, commission=0.0003, slippage=0.001):
        self.initial_capital = initial_capital
        self.cash = initial_capital
        self.commission = commission
        self.slippage = slippage
        
        self.positions = {}      # 持仓 {symbol: Position}
        self.orders = []        # 订单历史
        self.pending_orders = [] # 待成交订单
        self.trades = []        # 成交记录
        
        self.total_fee = 0      # 总手续费
        self.equity_curve = []  # 权益曲线
    
    def reset(self):
        """重置"""
        self.cash = self.initial_capital
        self.positions = {}
        self.orders = []
        self.pending_orders = []
        self.trades = []
        self.total_fee = 0
        self.equity_curve = []
    
    def get_position(self, symbol):
        """获取持仓"""
        return self.positions.get(symbol)
    
    def get_all_positions(self):
        """获取所有持仓"""
        return list(self.positions.values())
    
    def submit_order(self, symbol, direction, quantity, price=0, order_type="limit"):
        """提交订单"""
        order = Order(symbol, direction, quantity, price, order_type)
        
        # 检查资金
        if direction == Direction.LONG:
            required = price * quantity * (1 + self.commission + self.slippage)
            if required > self.cash:
                order.status = OrderStatus.REJECTED
                self.orders.append(order)
                return order
        
        self.pending_orders.append(order)
        self.orders.append(order)
        return order
    
    def buy(self, symbol, quantity, price=0):
        """买入"""
        return self.submit_order(symbol, Direction.LONG, quantity, price)
    
    def sell(self, symbol, quantity, price=0):
        """卖出"""
        return self.submit_order(symbol, Direction.SHORT, quantity, price)
    
    def cancel_order(self, order):
        """取消订单"""
        if order in self.pending_orders:
            self.pending_orders.remove(order)
            order.status = OrderStatus.CANCELLED
    
    def cancel_all(self):
        """取消所有订单"""
        for order in self.pending_orders:
            order.status = OrderStatus.CANCELLED
        self.pending_orders.clear()
    
    def market_on_open(self, market_data):
        """
        开盘处理（集合竞价）
        @param market_data: dict {symbol: {open, high, low, close, volume}}
        """
        # 处理待成交订单
        filled = []
        
        for order in self.pending_orders[:]:
            if order.symbol not in market_data:
                continue
            
            data = market_data[order.symbol]
            
            # 确定成交价
            if order.price == 0:
                # 市价单
                fill_price = data['open'] * (1 + self.slippage if order.direction == Direction.LONG else 1 - self.slippage)
            else:
                # 限价单
                if order.direction == Direction.LONG and order.price >= data['open']:
                    fill_price = data['open']
                elif order.direction == Direction.SHORT and order.price <= data['open']:
                    fill_price = data['open']
                else:
                    continue  # 未成交
            
            # 计算手续费
            fee = fill_price * order.quantity * self.commission
            order.fee = fee
            self.total_fee += fee
            
            # 更新资金
            if order.direction == Direction.LONG:
                self.cash -= (fill_price * order.quantity + fee)
            else:
                self.cash += (fill_price * order.quantity - fee)
            
            # 更新持仓
            if order.symbol not in self.positions:
                self.positions[order.symbol] = Position(order.symbol)
            
            self.positions[order.symbol].update(fill_price, order.quantity, order.direction)
            
            # 记录成交
            order.status = OrderStatus.FILLED
            order.fill_time = datetime.now()
            order.fill_price = fill_price
            
            self.trades.append({
                'time': order.fill_time,
                'symbol': order.symbol,
                'direction': order.direction.value,
                'quantity': order.quantity,
                'price': fill_price,
                'fee': fee
            })
            
            filled.append(order)
        
        # 移除已成交订单
        for order in filled:
            self.pending_orders.remove(order)
    
    def update_market_value(self, market_data):
        """
        更新市值（收盘后调用）
        @param market_data: dict {symbol: close_price}
        """
        total_value = self.cash
        
        for symbol, pos in self.positions.items():
            if symbol in market_data:
                pos.calc_unrealized_pnl(market_data[symbol])
                total_value += pos.quantity * market_data[symbol]
        
        # 记录权益
        self.equity_curve.append({
            'time': datetime.now(),
            'total_value': total_value,
            'cash': self.cash,
            'position_value': total_value - self.cash
        })
        
        return total_value
    
    def get_equity(self):
        """获取当前权益"""
        return self.cash + sum(p.unrealized_pnl for p in self.positions.values())
    
    def get_stats(self):
        """获取统计信息"""
        total_value = self.get_equity()
        total_return = (total_value - self.initial_capital) / self.initial_capital * 100
        
        return {
            'initial_capital': self.initial_capital,
            'current_value': total_value,
            'cash': self.cash,
            'total_return': total_return,
            'total_fee': self.total_fee,
            'total_trades': len(self.trades),
            'position_count': len([p for p in self.positions.values() if p.quantity > 0])
        }
    
    def generate_report(self):
        """生成交易报告"""
        stats = self.get_stats()
        
        report = f"""
╔══════════════════════════════════════════════════════════════╗
║                      模拟交易报告                          ║
╚══════════════════════════════════════════════════════════════╝

📊 账户概览
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  初始资金:     ¥{stats['initial_capital']:>12,.2f}
  当前权益:     ¥{stats['current_value']:>12,.2f}
  可用现金:     ¥{stats['cash']:>12,.2f}
  总收益率:     {stats['total_return']:>12.2f}%
  手续费合计:   ¥{stats['total_fee']:>12,.2f}

📈 交易统计
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  总交易次数:   {stats['total_trades']:>12}
  当前持仓数:   {stats['position_count']:>12}
"""
        
        # 持仓明细
        if self.positions:
            report += """
📋 持仓明细
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
            for symbol, pos in self.positions.items():
                if pos.quantity > 0:
                    report += f"""
  {symbol}:
    数量: {pos.quantity}    成本: ¥{pos.avg_cost:.2f}
    浮动盈亏: ¥{pos.unrealized_pnl:+.2f}
"""
        
        # 最近成交
        if self.trades:
            report += """
📝 最近成交
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
            for trade in self.trades[-5:]:
                direction = "买入" if trade['direction'] == 'long' else "卖出"
                report += f"  {trade['time'].strftime('%m-%d %H:%M')} {direction} {trade['symbol']} {trade['quantity']}股 @ ¥{trade['price']:.2f}\n"
        
        return report


# ============ 交易信号执行器 ============

class SignalExecutor:
    """交易信号执行器"""
    
    def __init__(self, engine):
        self.engine = engine
    
    def execute_signal(self, symbol, signal, price, quantity=None):
        """
        执行交易信号
        @param signal: 'buy'/'sell'/'hold'
        @param price: 当前价格
        @param quantity: 数量（可选，默认半仓）
        """
        if signal == 'hold':
            return None
        
        # 计算数量
        if quantity is None:
            quantity = int((self.engine.cash * 0.5) / price / 100) * 100
        
        if quantity <= 0:
            return None
        
        if signal == 'buy':
            return self.engine.buy(symbol, quantity, price)
        elif signal == 'sell':
            pos = self.engine.get_position(symbol)
            if pos and pos.quantity > 0:
                return self.engine.sell(symbol, pos.quantity, price)
        
        return None


# ============ 主函数 ============

def run_simulated_trading(symbols, days=30):
    """
    运行模拟交易
    @param symbols: 股票列表
    @param days: 模拟天数
    """
    from data_source import get_daily_kline
    
    print(f"开始模拟交易: {symbols}")
    print(f"模拟天数: {days}")
    
    # 初始化引擎
    engine = SimTradeEngine(initial_capital=100000)
    executor = SignalExecutor(engine)
    
    # 获取历史数据
    data = {}
    for symbol in symbols:
        df = get_daily_kline(symbol, days + 30)
        if df is not None and len(df) > 30:
            df['date'] = pd.to_datetime(df['日期']).dt.strftime('%Y-%m-%d')
            data[symbol] = df
    
    if not data:
        print("获取数据失败")
        return
    
    # 获取所有日期
    all_dates = sorted(set().union(*[set(df['date'].tolist()) for df in data.values()]))
    all_dates = all_dates[-days:]  # 取最后days天
    
    print(f"交易日期: {all_dates[0]} ~ {all_dates[-1]}")
    
    # 简单策略：每日收盘前信号
    for date in all_dates:
        market_data = {}
        
        # 获取当日收盘价
        for symbol, df in data.items():
            row = df[df['date'] == date]
            if not row.empty:
                close = row.iloc[0]['收盘']
                market_data[symbol] = close
        
        if not market_data:
            continue
        
        # 更新持仓市值
        engine.update_market_value(market_data)
        
        # 简单策略：每日平衡
        for symbol in symbols:
            if symbol not in market_data:
                continue
            
            pos = engine.get_position(symbol)
            price = market_data[symbol]
            
            # 如果没有持仓，买入
            if not pos or pos.quantity == 0:
                # 简单买入信号：价格站上5日均线
                df = data[symbol]
                hist = df[df['date'] < date].tail(5)
                if len(hist) >= 5:
                    ma5 = hist['收盘'].mean()
                    if price > ma5:
                        executor.execute_signal(symbol, 'buy', price)
            
            # 如果有持仓，涨幅>15%卖出
            elif pos:
                pnl_pct = (price - pos.avg_cost) / pos.avg_cost * 100
                if pnl_pct > 15:
                    executor.execute_signal(symbol, 'sell', price)
                elif pnl_pct < -7:
                    executor.execute_signal(symbol, 'sell', price)
        
        # 处理订单
        engine.market_on_open({s: {'open': market_data[s], 'high': market_data[s], 'low': market_data[s], 'close': market_data[s], 'volume': 0} for s in market_data})
    
    # 生成报告
    print(engine.generate_report())


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) >= 2:
        symbols = sys.argv[1].split(',')
        run_simulated_trading(symbols)
    else:
        run_simulated_trading(['002639'])
