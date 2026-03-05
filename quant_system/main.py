#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
量化交易系统 - 主入口
功能：整合数据源、因子计算、信号生成
"""

import json
import sys
from datetime import datetime

# 导入各模块
from data_source import get_stock_data, get_realtime_quote, get_hot_concepts, get_money_flow_hot
from factors import calc_all_factors
from signal import generate_trade_signal, PositionManager, RiskManager


# ============ 配置 ============

class QuantConfig:
    """量化系统配置"""
    
    # 基础配置
    CAPITAL = 100000           # 初始资金 10万
    MAX_POSITIONS = 3          # 最大持仓数
    MAX_SINGLE_POSITION = 0.5  # 单票最大仓位 50%
    
    # 交易参数
    BUY_MIN_SCORE = 65         # 最低买入分数
    STOP_LOSS = -7             # 止损线 %
    STOP_PROFIT = 15            # 止盈线 %
    
    # 选股池
    WATCH_LIST = [
        '002639',  # 雪人集团
        '002195',  # 岩山科技
        '563230',  # 卫星ETF
    ]
    
    # 黑名单
    BLACKLIST = []
    
    # 交易时段
    TRADING_HOURS = {
        'morning': ('09:30', '11:30'),
        'afternoon': ('13:00', '15:00')
    }


# ============ 选股器 ============

class StockPicker:
    """智能选股器"""
    
    def __init__(self, config=None):
        self.config = config or QuantConfig()
        self.pm = PositionManager()
        self.rm = RiskManager()
    
    def scan_and_rank(self, watch_list=None):
        """
        扫描股票池并排序
        @param watch_list: 股票代码列表
        @return: list 按得分排序的股票
        """
        watch_list = watch_list or self.config.WATCH_LIST
        
        results = []
        
        print(f"开始扫描 {len(watch_list)} 只股票...")
        
        for symbol in watch_list:
            try:
                print(f"分析 {symbol}...")
                
                # 获取数据
                quote = get_realtime_quote([symbol])
                if symbol not in quote or 'error' in quote.get(symbol, {}):
                    print(f"  {symbol} 获取行情失败")
                    continue
                
                quote_data = quote[symbol]
                quote_data['symbol'] = symbol
                
                # 获取K线
                from data_source import get_daily_kline
                klines = get_daily_kline(symbol, 60)
                if klines is None or len(klines) < 30:
                    print(f"  {symbol} K线数据不足")
                    continue
                
                klines = klines.to_dict('records')
                
                # 获取资金流向
                from data_source import get_money_flow
                money_flow = get_money_flow(symbol)
                
                # 获取热点概念
                hot = get_hot_concepts(10)
                
                # 计算因子
                factor_result = calc_all_factors(
                    quote_data, klines, money_flow, None, hot
                )
                
                if 'error' not in factor_result:
                    results.append({
                        'symbol': symbol,
                        'name': quote_data.get('name', ''),
                        'price': quote_data.get('price', 0),
                        'change': quote_data.get('change', 0),
                        'score': factor_result.get('total_score', 0),
                        'rating': factor_result.get('rating', '⏳低'),
                        'factor_result': factor_result,
                        'quote_data': quote_data
                    })
                    print(f"  {symbol}: {factor_result.get('total_score', 0)}分 {factor_result.get('rating', '')}")
                
            except Exception as e:
                print(f"  {symbol} 分析出错: {e}")
                continue
        
        # 按得分排序
        results.sort(key=lambda x: x['score'], reverse=True)
        
        return results
    
    def get_buy_signals(self, ranked_stocks):
        """
        从排序股票中筛选买入信号
        @param ranked_stocks: 排序后的股票列表
        @return: list 符合买入条件的股票
        """
        buy_signals = []
        
        current_positions = self.pm.get_position_count()
        
        for stock in ranked_stocks:
            # 检查是否已持仓
            if self.pm.get_position(stock['symbol']):
                continue
            
            # 检查是否还能买入
            if current_positions >= self.config.MAX_POSITIONS:
                break
            
            score = stock['score']
            if score >= self.config.BUY_MIN_SCORE:
                buy_signals.append(stock)
                current_positions += 1
        
        return buy_signals
    
    def generate_report(self, ranked_stocks, buy_signals=None):
        """
        生成选股报告
        @param ranked_stocks: 排序后的股票
        @param buy_signals: 买入信号
        @return: str 报告内容
        """
        report = f"""📊 量化选股报告

生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
━━━━━━━━━━━━━━━━━━━━

🆕 买入信号 ({len(buy_signals) if buy_signals else 0}只):
"""
        
        if buy_signals:
            for i, stock in enumerate(buy_signals[:3], 1):
                report += f"""
{i}. {stock['symbol']} {stock['name']}
   价格: ¥{stock['price']} ({stock['change']:+.2f}%)
   评分: {stock['score']}分 {stock['rating']}
"""
        else:
            report += "\n   (暂无)\n"
        
        report += """
📈 股票池排名:
"""
        
        for i, stock in enumerate(ranked_stocks[:10], 1):
            report += f"""
{i}. {stock['symbol']} {stock['name']} | ¥{stock['price']} | {stock['score']}分 {stock['rating']}
"""
        
        # 持仓状态
        positions = self.pm.get_all_positions()
        report += f"""
📋 当前持仓 ({len(positions)}只):
"""
        
        if positions:
            for pos in positions:
                report += f"""
- {pos['symbol']}: 买入价¥{pos['buy_price']}, 当前¥{pos.get('current_price', '-')}, 盈亏{pos.get('pnl', 0):.1f}%
"""
        else:
            report += "\n   (空仓)\n"
        
        report += f"""
━━━━━━━━━━━━━━━━━━━━

💡 系统状态: {"正常" if not self.rm.rest_until else "休息中"}
"""
        
        return report


# ============ 主函数 ============

def main():
    """主入口"""
    import argparse
    
    parser = argparse.ArgumentParser(description='量化交易系统')
    parser.add_argument('command', choices=['scan', 'analyze', 'signal', 'backtest'],
                        help='命令: scan扫描选股, analyze分析单只, signal信号, backtest回测')
    parser.add_argument('symbol', nargs='?', help='股票代码或股票列表(逗号分隔)')
    parser.add_argument('--watch', action='store_true', help='使用自选股池')
    parser.add_argument('--start', default='2025-01-01', help='回测开始日期')
    parser.add_argument('--end', default='2025-12-31', help='回测结束日期')
    parser.add_argument('--strategy', default='ma', choices=['ma', 'chan', 'momentum', 'breakout', 'multifactor'],
                        help='回测策略')
    
    args = parser.parse_args()
    
    # 回测命令
    if args.command == 'backtest':
        from backtest import run_backtest
        from strategies import get_strategy
        
        symbols = args.symbol.split(',') if args.symbol else ['002639']
        strategy = get_strategy(args.strategy)
        
        print(f"""
╔══════════════════════════════════════════════════════════════╗
║                  量化策略回测系统                           ║
╚══════════════════════════════════════════════════════════════╝

回测股票: {', '.join(symbols)}
日期范围: {args.start} ~ {args.end}
策略: {strategy.name if strategy else '默认'}
初始资金: ¥100,000

""")
        
        run_backtest(symbols, args.start, args.end)
        return
    
    picker = StockPicker()
    
    if args.command == 'scan':
        # 扫描选股
        watch_list = QuantConfig.WATCH_LIST if args.watch else None
        results = picker.scan_and_rank(watch_list)
        
        if results:
            buy_signals = picker.get_buy_signals(results)
            report = picker.generate_report(results, buy_signals)
            print(report)
        else:
            print("未找到符合条件的股票")
    
    elif args.command == 'analyze':
        # 分析单只股票
        if not args.symbol:
            print("请指定股票代码")
            return
        
        results = picker.scan_and_rank([args.symbol])
        
        if results:
            stock = results[0]
            print(f"""
📊 {stock['symbol']} {stock['name']} 分析报告

当前价格: ¥{stock['price']} ({stock['change']:+.2f}%)
综合评分: {stock['score']}分 {stock['rating']}

各维度得分:
- 缠论: {stock['factor_result']['chan']['score']}分
- 技术: {stock['factor_result']['tech']['score']}分
- 资金: {stock['factor_result']['money']['score']}分
- 概念: {stock['factor_result']['concept']['score']}分

建议: {"可买入" if stock['score'] >= 65 else "观望"}
""")
        else:
            print("分析失败")
    
    elif args.command == 'signal':
        # 生成交易信号
        if not args.symbol:
            print("请指定股票代码")
            return
        
        # 简化版信号生成
        results = picker.scan_and_rank([args.symbol])
        
        if results:
            stock = results[0]
            
            # 获取持仓信息
            pos = picker.pm.get_position(args.symbol)
            position = 0.3 if pos else 0
            buy_price = pos['buy_price'] if pos else 0
            holding_days = pos['holding_days'] if pos else 0
            
            signal = generate_trade_signal(
                args.symbol,
                stock['quote_data'],
                stock['factor_result'],
                position=position,
                buy_price=buy_price,
                holding_days=holding_days
            )
            
            print(f"""
🎯 交易信号

股票: {args.symbol}
当前价格: ¥{stock['price']}
综合评分: {stock['score']}分

操作: {signal['action']}
原因: {signal['reason']}
置信度: {signal.get('confidence', 0)*100:.0f}%
""")


if __name__ == "__main__":
    main()
