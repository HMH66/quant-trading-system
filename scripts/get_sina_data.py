#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""快速获取股票数据 - 修复版"""
import requests
import json
import sys

sys.stdout.reconfigure(encoding='utf-8')

def safe_int(x):
    try:
        return int(float(x))
    except:
        return 0

def safe_float(x):
    try:
        return float(x)
    except:
        return 0.0

def get_sina_quote(code):
    """获取新浪实时行情"""
    try:
        if code.startswith('56'):
            qcode = f'sh{code}'
        elif code.startswith('6'):
            qcode = f'sh{code}'
        else:
            qcode = f'sz{code}'
        
        url = f'https://hq.sinajs.cn/list={qcode}'
        headers = {
            'Referer': 'https://finance.sina.com.cn',
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        resp = requests.get(url, headers=headers, timeout=8)
        content = resp.text
        
        if content and '=' in content:
            parts = content.split('=')
            if len(parts) > 1:
                data = parts[1].strip('";\n\r').split(',')
                if len(data) > 30:
                    return {
                        'name': data[0],
                        'open': safe_float(data[1]),
                        'close': safe_float(data[2]),
                        'high': safe_float(data[3]),
                        'low': safe_float(data[4]),
                        'volume': safe_float(data[5])/10000,
                        'amount': safe_float(data[6])/100,
                        'bid1': safe_float(data[7]),
                        'ask1': safe_float(data[8]),
                    }
    except Exception as e:
        print(f"Error {code}: {e}", file=sys.stderr)
    return None

def get_index():
    """获取上证指数"""
    try:
        url = 'https://hq.sinajs.cn/list=s_sh000001'
        headers = {
            'Referer': 'https://finance.sina.com.cn',
            'User-Agent': 'Mozilla/5.0'
        }
        resp = requests.get(url, headers=headers, timeout=8)
        content = resp.text
        
        if content and '=' in content:
            data = content.split('=')[1].strip('";\n').split(',')
            if len(data) > 10:
                return {
                    'open': safe_float(data[1]),
                    'close': safe_float(data[2]),
                    'high': safe_float(data[3]),
                    'low': safe_float(data[4]),
                    'volume': safe_float(data[5])/100000000,
                }
    except Exception as e:
        print(f"Error index: {e}", file=sys.stderr)
    return None

if __name__ == '__main__':
    positions = [
        ('002639', '雪人集团', 20.60, 100),
        ('002195', '岩山科技', 10.00, 100),
        ('563230', '卫星ETF', 1.575, 1000)
    ]
    
    print("=== 个股行情 ===")
    for code, name, cost, qty in positions:
        quote = get_sina_quote(code)
        if quote:
            pct = ((quote['close'] - quote['open']) / quote['open'] * 100) if quote['open'] else 0
            profit = (quote['close'] - cost) * qty
            profit_pct = (quote['close'] - cost) / cost * 100
            print(f"名称: {quote['name']}")
            print(f"代码: {code}")
            print(f"现价: {quote['close']:.2f}")
            print(f"涨跌幅: {pct:+.2f}%")
            print(f"开盘: {quote['open']:.2f}")
            print(f"最高: {quote['high']:.2f}")
            print(f"最低: {quote['low']:.2f}")
            print(f"成交量: {quote['volume']:.2f}万")
            print(f"成交额: {quote['amount']:.2f}亿")
            print(f"卖一: {quote['ask1']:.2f}")
            print(f"买一: {quote['bid1']:.2f}")
            print(f"成本: {cost:.2f}")
            print(f"盈亏: {profit:+.2f} ({profit_pct:+.2f}%)")
            print("---")
        else:
            print(f"{name}({code}): 获取失败")
    
    print("\n=== 大盘行情 ===")
    idx = get_index()
    if idx:
        pct = ((idx['close'] - idx['open']) / idx['open'] * 100) if idx['open'] else 0
        print(f"上证指数: {idx['close']:.2f} ({pct:+.2f}%)")
        print(f"开盘: {idx['open']:.2f}, 最高: {idx['high']:.2f}, 最低: {idx['low']:.2f}")
        print(f"成交量: {idx['volume']:.2f}亿")
    else:
        print("获取失败")
