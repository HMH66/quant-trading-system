#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""使用AKShare获取股票数据"""
import akshare as ak
import json
import sys

sys.stdout.reconfigure(encoding='utf-8')

def get_realtime_data(symbols):
    """获取实时行情"""
    results = {}
    for symbol in symbols:
        try:
            # 股票宝数据
            if symbol.startswith('56'):
                df = ak.stock_zh_a_spot_em()
                row = df[df['代码'] == symbol]
            else:
                df = ak.stock_zh_a_spot_em()
                row = df[df['代码'] == symbol]
            
            if not row.empty:
                r = row.iloc[0]
                results[symbol] = {
                    'name': r['名称'],
                    'close': float(r['最新价']) if r['最新价'] != '-' else 0,
                    'pct': float(r['涨跌幅']) if r['涨跌幅'] != '-' else 0,
                    'open': float(r['今开']) if r['今开'] != '-' else 0,
                    'high': float(r['最高']) if r['最高'] != '-' else 0,
                    'low': float(r['最低']) if r['最低'] != '-' else 0,
                    'volume': float(r['成交量']) if r['成交量'] != '-' else 0,
                    'amount': float(r['成交额']) if r['成交额'] != '-' else 0,
                }
        except Exception as e:
            print(f"Error {symbol}: {e}", file=sys.stderr)
    return results

if __name__ == '__main__':
    symbols = ['002639', '002195', '563230']
    data = get_realtime_data(symbols)
    print(json.dumps(data, ensure_ascii=False, indent=2))
