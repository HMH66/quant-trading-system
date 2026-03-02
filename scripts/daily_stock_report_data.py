#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""获取持仓股票实时数据"""

import requests
import json
import sys
import os

# 设置编码
sys.stdout.reconfigure(encoding='utf-8')

def get_stock_quote(code):
    """获取单只股票行情"""
    try:
        # 尝试新浪财经接口
        if code.startswith('56'):
            # ETF基金
            url = f'https://hq.sinajs.cn/list=sh{code}'
        elif code.startswith('6'):
            url = f'https://hq.sinajs.cn/list=sh{code}'
        else:
            url = f'https://hq.sinajs.cn/list=sz{code}'
        
        headers = {
            'Referer': 'https://finance.sina.com.cn/',
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        resp = requests.get(url, headers=headers, timeout=5)
        content = resp.text
        
        if content and '=' in content:
            data = content.split('=')[1].strip('";\n').split(',')
            if len(data) > 10:
                return {
                    'open': float(data[1]) if data[1] else 0,
                    'close': float(data[2]) if data[2] else 0,
                    'high': float(data[3]) if data[3] else 0,
                    'low': float(data[4]) if data[4] else 0,
                    'volume': float(data[5])/10000 if data[5] else 0,
                    'amount': float(data[6])/10000 if data[6] else 0,
                    'bid1': float(data[7]) if data[7] else 0,
                    'ask1': float(data[8]) if data[8] else 0,
                }
    except Exception as e:
        print(f"Error getting {code}: {e}", file=sys.stderr)
    return None

def get_index_quote():
    """获取上证指数行情"""
    try:
        url = 'https://hq.sinajs.cn/list=s_sh000001'
        headers = {
            'Referer': 'https://finance.sina.com.cn/',
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        resp = requests.get(url, headers=headers, timeout=5)
        content = resp.text
        if content and '=' in content:
            data = content.split('=')[1].strip('";\n').split(',')
            if len(data) > 10:
                return {
                    'open': float(data[1]) if data[1] else 0,
                    'close': float(data[2]) if data[2] else 0,
                    'high': float(data[3]) if data[3] else 0,
                    'low': float(data[4]) if data[4] else 0,
                    'volume': float(data[5])/100000000 if data[5] else 0,
                    'pct': ((float(data[2]) - float(data[1])) / float(data[1]) * 100) if data[1] else 0
                }
    except Exception as e:
        print(f"Error getting index: {e}", file=sys.stderr)
    return None

if __name__ == '__main__':
    # 持仓股票
    positions = [
        ('002639', '雪人集团', 20.6, 100),
        ('002195', '岩山科技', 10.0, 100),
        ('563230', '卫星ETF', 1.575, 1000)
    ]
    
    print("=== 个股行情 ===")
    for code, name, cost, qty in positions:
        quote = get_stock_quote(code)
        if quote:
            pct = ((quote['close'] - quote['open']) / quote['open'] * 100) if quote['open'] else 0
            profit = (quote['close'] - cost) * qty
            profit_pct = (quote['close'] - cost) / cost * 100
            print(f"{name}({code}): 现价={quote['close']:.2f}, 涨跌幅={pct:+.2f}%, 成本={cost:.2f}, 盈亏={profit:+.2f}({profit_pct:+.2f}%)")
            print(f"  开盘={quote['open']:.2f}, 最高={quote['high']:.2f}, 最低={quote['low']:.2f}, 成交量={quote['volume']:.2f}万")
        else:
            print(f"{name}({code}): 获取数据失败")
    
    print("\n=== 大盘行情 ===")
    index = get_index_quote()
    if index:
        print(f"上证指数: 现价={index['close']:.2f}, 涨跌幅={index['pct']:+.2f}%")
        print(f"  开盘={index['open']:.2f}, 最高={index['high']:.2f}, 最低={index['low']:.2f}, 成交量={index['volume']:.2f}亿")
    else:
        print("上证指数: 获取数据失败")
