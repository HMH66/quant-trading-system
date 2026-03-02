#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""使用AKShare获取今日股票数据"""
import sys
import json
import pandas as pd
import akshare as ak
sys.stdout.reconfigure(encoding='utf-8')

# A股股票代码（需要不带后缀）
stocks = ['002639', '002195', '563230']

def get_stock_realtime(symbol):
    """获取个股实时数据"""
    try:
        # 尝试获取实时行情
        df = ak.stock_zh_a_spot_em()
        if symbol.startswith('56'):
            # ETF
            df = ak.stock_zh_a_spot_em()
        
        # 筛选目标股票
        row = df[df['代码'] == symbol]
        if not row.empty:
            row = row.iloc[0]
            return {
                'name': row['名称'],
                'close': float(row['最新价']),
                'open': float(row['今开']),
                'high': float(row['最高']),
                'low': float(row['最低']),
                'volume': float(row['成交量']) / 10000,  # 万手
                'amount': float(row['成交额']) / 100000000,  # 亿元
                'pct': float(row['涨跌幅'])
            }
    except Exception as e:
        print(f"Error getting {symbol}: {e}", file=sys.stderr)
    return None

def get_index_realtime(symbol):
    """获取指数实时数据"""
    try:
        if symbol == '000001':
            df = ak.stock_zh_index_daily(symbol="sh000001")
            if not df.empty:
                latest = df.iloc[-1]
                return {
                    'close': float(latest['close']),
                    'pct': float((latest['close'] - latest['open']) / latest['open'] * 100)
                }
    except Exception as e:
        print(f"Error getting index {symbol}: {e}", file=sys.stderr)
    return None

result = {}

# 获取个股数据
for stock in stocks:
    data = get_stock_realtime(stock)
    if data:
        result[stock] = data

# 获取上证指数
index_data = get_index_realtime('000001')
if index_data:
    result['000001.SH'] = index_data

print(json.dumps(result, ensure_ascii=False, indent=2))
