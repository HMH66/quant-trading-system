#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
量化交易系统 - 回测模块
功能：基于历史数据回测策略表现
"""

import json
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

# ============ 配置 ============

class BacktestConfig:
    """回测配置"""
    # 初始资金
    INITIAL_CAPITAL = 100000
    
    # 手续费 (%)
    COMMISSION = 0.0003
    
    # 印花税 (%)
    STAMP_DUTY = 0.001
    
    # 滑点 (%)
    SLIPPAGE = 0.001
    
    # 止损线 (%)
    STOP_LOSS = -7
    
    # 止盈线 (%)
    STOP_PROFIT = 15


# ============ 回测引擎 ============

class BacktestEngine:
    """回测引擎"""
    
    def __init__(self, config=None):
        self.config = config or BacktestConfig()
        self.positions = {}  # 持仓
        self.orders = []     # 订单记录
        self.trades = []     # 成交记录
        self.capital = self.config.INITIAL_CAPITAL
        self.initial_capital = self.config.INITIAL_CAPITAL
        
    def reset(self):
        """重置回测状态"""
        self.positions = {}
        self.orders = []
        self.trades = []
        self.capital = self.config.INITIAL_CAPITAL
    
    def buy(self, symbol, price, quantity, date):
        """买入"""
        cost = price * quantity * (1 + self.config.COMMISSION + self.config.SLIPPAGE)
        
        if cost > self.capital:
            return False
        
        self.capital -= cost
        
        if symbol not in self.positions:
            self.positions[symbol] = {
                'quantity': 0,
                'cost': 0,
                'buy_price': 0
            }
        
        pos = self.positions[symbol]
        pos['quantity'] += quantity
        pos['cost'] += cost
        pos['buy_price'] = price
        pos['buy_date'] = date
        
        self.orders.append({
            'date': date,
            'symbol': symbol,
            'action': 'buy',
            'price': price,
            'quantity': quantity,
            'cost': cost
        })
        
        return True
    
    def sell(self, symbol, price, quantity, date):
        """卖出"""
        if symbol not in self.positions or self.positions[symbol]['quantity'] < quantity:
            return False
        
        revenue = price * quantity * (1 - self.config.COMMISSION - self.config.SLIPPAGE - self.config.STAMP_DUTY)
        
        self.capital += revenue
        
        pos = self.positions[symbol]
        pos['quantity'] -= quantity
        pos['cost'] -= pos['cost'] / (pos['quantity'] + quantity) * quantity
        
        if pos['quantity'] == 0:
            del self.positions[symbol]
        
        self.orders.append({
            'date': date,
            'symbol': symbol,
            'action': 'sell',
            'price': price,
            'quantity': quantity,
            'revenue': revenue
        })
        
        # 记录交易
        self.trades.append({
            'date': date,
            'symbol': symbol,
            'buy_price': pos.get('buy_price', 0),
            'sell_price': price,
            'quantity': quantity,
            'profit': revenue - price * quantity
        })
        
        return True
    
    def close_position(self, symbol, price, date):
        """清仓"""
        if symbol in self.positions:
            quantity = self.positions[symbol]['quantity']
            return self.sell(symbol, price, quantity, date)
        return False
    
    def get_position_value(self, price_dict):
        """获取持仓市值"""
        value = 0
        for symbol, pos in self.positions.items():
            if symbol in price_dict:
                value += pos['quantity'] * price_dict[symbol]
        return value
    
    def get_total_value(self, price_dict):
        """获取总资产"""
        return self.capital + self.get_position_value(price_dict)


# ============ 策略回测 ============

class StrategyBacktest:
    """策略回测"""
    
    def __init__(self, engine=None):
        self.engine = engine or BacktestEngine()
        self.daily_values = []  # 每日资产记录
    
    def run(self, data, signal_func, start_date=None, end_date=None):
        """
        运行回测
        @param data: dict {symbol: DataFrame} 历史数据
        @param signal_func: 信号生成函数 (date, symbol, data) -> 'buy'/'sell'/'hold'
        @param start_date: 开始日期
        @param end_date: 结束日期
        @return: dict 回测结果
        """
        self.engine.reset()
        self.daily_values = []
        
        # 获取所有日期
        all_dates = set()
        for symbol, df in data.items():
            if 'date' in df.columns:
                all_dates.update(df['date'].tolist())
        
        all_dates = sorted(list(all_dates))
        
        # 过滤日期范围
        if start_date:
            all_dates = [d for d in all_dates if d >= start_date]
        if end_date:
            all_dates = [d for d in all_dates if d <= end_date]
        
        print(f"回测日期范围: {all_dates[0]} ~ {all_dates[-1]}")
        print(f"回测天数: {len(all_dates)}")
        
        # 逐日回测
        for date in all_dates:
            price_dict = {}
            
            # 获取当日价格
            for symbol, df in data.items():
                if 'date' in df.columns:
                    row = df[df['date'] == date]
                    if not row.empty:
                        price_dict[symbol] = row.iloc[0]['close']
            
            if not price_dict:
                continue
            
            # 检查止损/止盈
            for symbol in list(self.engine.positions.keys()):
                if symbol in price_dict:
                    pos = self.engine.positions[symbol]
                    current_price = price_dict[symbol]
                    buy_price = pos.get('buy_price', 0)
                    
                    if buy_price > 0:
                        pnl_pct = (current_price - buy_price) / buy_price * 100
                        
                        # 止损
                        if pnl_pct <= self.engine.config.STOP_LOSS:
                            print(f"{date} 止损 {symbol}: {pnl_pct:.2f}%")
                            self.engine.close_position(symbol, current_price, date)
                        
                        # 止盈
                        elif pnl_pct >= self.engine.config.STOP_PROFIT:
                            print(f"{date} 止盈 {symbol}: {pnl_pct:.2f}%")
                            self.engine.close_position(symbol, current_price, date)
            
            # 生成交易信号
            for symbol in data.keys():
                if symbol not in price_dict:
                    continue
                
                signal = signal_func(date, symbol, data)
                
                if signal == 'buy' and symbol not in self.engine.positions:
                    # 买入 50% 仓位
                    available_capital = self.engine.capital * 0.5
                    quantity = int(available_capital / price_dict[symbol] / 100) * 100
                    if quantity > 0:
                        self.engine.buy(symbol, price_dict[symbol], quantity, date)
                        print(f"{date} 买入 {symbol}: {price_dict[symbol]} x {quantity}")
                
                elif signal == 'sell' and symbol in self.engine.positions:
                    self.engine.close_position(symbol, price_dict[symbol], date)
                    print(f"{date} 卖出 {symbol}: {price_dict[symbol]}")
            
            # 记录每日资产
            total_value = self.engine.get_total_value(price_dict)
            self.daily_values.append({
                'date': date,
                'total_value': total_value,
                'capital': self.engine.capital,
                'position_value': total_value - self.engine.capital
            })
        
        # 最终清仓
        for symbol in list(self.engine.positions.keys()):
            if symbol in price_dict:
                self.engine.close_position(symbol, price_dict[symbol], all_dates[-1])
        
        return self.calculate_metrics()
    
    def calculate_metrics(self):
        """计算回测指标"""
        if not self.daily_values:
            return {}
        
        df = pd.DataFrame(self.daily_values)
        
        # 收益率
        df['return'] = df['total_value'].pct_change()
        
        # 总收益率
        total_return = (df['total_value'].iloc[-1] - self.initial_capital) / self.initial_capital * 100
        
        # 年化收益率
        days = len(df)
        annual_return = total_return * 250 / days if days > 0 else 0
        
        # 夏普比率
        if df['return'].std() > 0:
            sharpe = df['return'].mean() / df['return'].std() * np.sqrt(250)
        else:
            sharpe = 0
        
        # 最大回撤
        df['cummax'] = df['total_value'].cummax()
        df['drawdown'] = (df['total_value'] - df['cummax']) / df['cummax'] * 100
        max_drawdown = df['drawdown'].min()
        
        # 胜率
        if self.engine.trades:
            wins = sum(1 for t in self.engine.trades if t['profit'] > 0)
            win_rate = wins / len(self.engine.trades) * 100
        else:
            win_rate = 0
        
        # 盈亏比
        if self.engine.trades:
            profits = [t['profit'] for t in self.engine.trades if t['profit'] > 0]
            losses = [abs(t['profit']) for t in self.engine.trades if t['profit'] < 0]
            avg_profit = np.mean(profits) if profits else 0
            avg_loss = np.mean(losses) if losses else 1
            profit_loss_ratio = avg_profit / avg_loss if avg_loss > 0 else 0
        else:
            profit_loss_ratio = 0
        
        return {
            'total_return': total_return,
            'annual_return': annual_return,
            'sharpe_ratio': sharpe,
            'max_drawdown': max_drawdown,
            'win_rate': win_rate,
            'profit_loss_ratio': profit_loss_ratio,
            'total_trades': len(self.engine.trades),
            'winning_trades': sum(1 for t in self.engine.trades if t['profit'] > 0),
            'losing_trades': sum(1 for t in self.engine.trades if t['profit'] <= 0),
            'final_value': df['total_value'].iloc[-1],
            'daily_values': self.daily_values
        }
    
    def generate_report(self, metrics):
        """生成回测报告"""
        report = f"""
╔══════════════════════════════════════════════════════════════╗
║                    量化策略回测报告                          ║
╚══════════════════════════════════════════════════════════════╝

📊 收益概览
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  总收益率:     {metrics['total_return']:>10.2f}%
  年化收益率:   {metrics['annual_return']:>10.2f}%
  最终资产:     ¥{metrics['final_value']:>10,.2f}

📈 风险指标
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  夏普比率:     {metrics['sharpe_ratio']:>10.2f}
  最大回撤:     {metrics['max_drawdown']:>10.2f}%

🎯 交易统计
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  总交易次数:   {metrics['total_trades']:>10}
  盈利次数:     {metrics['winning_trades']:>10}
  亏损次数:     {metrics['losing_trades']:>10}
  胜率:         {metrics['win_rate']:>10.2f}%
  盈亏比:       {metrics['profit_loss_ratio']:>10.2f}

"""
        return report
    
    def plot_results(self, metrics, filename='backtest_result.png'):
        """绘制回测结果图表"""
        if not metrics.get('daily_values'):
            return
        
        df = pd.DataFrame(metrics['daily_values'])
        
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))
        fig.suptitle('Backtest Results', fontsize=16)
        
        # 资产曲线
        ax1 = axes[0, 0]
        ax1.plot(df['date'], df['total_value'], 'b-', linewidth=1)
        ax1.axhline(y=self.initial_capital, color='gray', linestyle='--', alpha=0.5)
        ax1.set_title('Portfolio Value')
        ax1.set_xlabel('Date')
        ax1.set_ylabel('Value')
        ax1.grid(True, alpha=0.3)
        
        # 回撤曲线
        ax2 = axes[0, 1]
        df['cummax'] = df['total_value'].cummax()
        df['drawdown'] = (df['total_value'] - df['cummax']) / df['cummax'] * 100
        ax2.fill_between(df['date'], df['drawdown'], 0, alpha=0.3, color='red')
        ax2.set_title('Drawdown')
        ax2.set_xlabel('Date')
        ax2.set_ylabel('Drawdown (%)')
        ax2.grid(True, alpha=0.3)
        
        # 日收益率分布
        ax3 = axes[1, 0]
        df['return'] = df['total_value'].pct_change()
        ax3.hist(df['return'].dropna(), bins=50, alpha=0.7, color='blue')
        ax3.axvline(x=0, color='red', linestyle='--')
        ax3.set_title('Daily Return Distribution')
        ax3.set_xlabel('Return')
        ax3.set_ylabel('Frequency')
        ax3.grid(True, alpha=0.3)
        
        # 收益统计
        ax4 = axes[1, 1]
        stats_text = f"""
Total Return: {metrics['total_return']:.2f}%
Annual Return: {metrics['annual_return']:.2f}%
Sharpe Ratio: {metrics['sharpe_ratio']:.2f}
Max Drawdown: {metrics['max_drawdown']:.2f}%
Win Rate: {metrics['win_rate']:.2f}%
Total Trades: {metrics['total_trades']}
        """
        ax4.text(0.1, 0.5, stats_text, fontsize=12, verticalalignment='center',
                fontfamily='monospace', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
        ax4.axis('off')
        
        plt.tight_layout()
        plt.savefig(filename, dpi=100, bbox_inches='tight')
        plt.close()
        
        print(f"\n图表已保存: {filename}")


# ============ 示例策略 ============

def sample_signal_func(date, symbol, data):
    """
    示例信号函数：简单均线策略
    - 5日均线上穿20日均线 -> 买入
    - 5日均线下穿20日均线 -> 卖出
    """
    if symbol not in data:
        return 'hold'
    
    df = data[symbol]
    
    # 获取当日之前的数据
    hist = df[df['date'] < date].tail(25)
    
    if len(hist) < 25:
        return 'hold'
    
    # 计算均线
    ma5 = hist['close'].tail(5).mean()
    ma20 = hist['close'].tail(20).mean()
    
    # 前一天均线
    ma5_prev = hist['close'].tail(6).iloc[:-1].mean()
    ma20_prev = hist['close'].tail(21).iloc[:-1].mean()
    
    # 金叉买入
    if ma5_prev <= ma20_prev and ma5 > ma20:
        return 'buy'
    
    # 死叉卖出
    if ma5_prev >= ma20_prev and ma5 < ma20:
        return 'sell'
    
    return 'hold'


# ============ 主函数 ============

def run_backtest(symbols, start_date, end_date):
    """
    运行回测
    @param symbols: 股票代码列表
    @param start_date: 开始日期
    @param end_date: 结束日期
    """
    from data_source import get_daily_kline
    
    print(f"开始回测: {symbols}")
    print(f"日期范围: {start_date} ~ {end_date}")
    
    # 获取历史数据
    data = {}
    for symbol in symbols:
        print(f"获取 {symbol} 数据...")
        df = get_daily_kline(symbol, 250)
        if df is not None and len(df) > 30:
            # 转换日期格式
            if '日期' in df.columns:
                df['date'] = pd.to_datetime(df['日期']).dt.strftime('%Y-%m-%d')
                df['close'] = df['收盘']
            data[symbol] = df
    
    if not data:
        print("获取数据失败")
        return
    
    # 运行回测
    engine = BacktestEngine()
    backtest = StrategyBacktest(engine)
    
    metrics = backtest.run(data, sample_signal_func, start_date, end_date)
    
    # 生成报告
    report = backtest.generate_report(metrics)
    print(report)
    
    # 绘制图表
    backtest.plot_results(metrics)
    
    return metrics


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) >= 4:
        symbols = sys.argv[1].split(',')
        start_date = sys.argv[2]
        end_date = sys.argv[3]
        run_backtest(symbols, start_date, end_date)
    else:
        # 默认回测
        run_backtest(['002639'], '2025-01-01', '2025-12-31')
