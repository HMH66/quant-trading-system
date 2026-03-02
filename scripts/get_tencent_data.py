#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""腾讯财经接口获取股票数据 - 完整版"""
import requests
import json
import sys

sys.stdout.reconfigure(encoding='utf-8')

def safe_float(x):
    try:
        return float(x)
    except:
        return 0.0

def get_tencent_quote(code):
    """腾讯财经接口"""
    try:
        if code.startswith('56'):
            qcode = f"sh{code}"
        elif code.startswith('6'):
            qcode = f"sh{code}"
        else:
            qcode = f"sz{code}"
        
        url = f'https://qt.gtimg.cn/q={qcode}'
        headers = {'User-Agent': 'Mozilla/5.0'}
        
        resp = requests.get(url, headers=headers, timeout=8)
        content = resp.text
        
        if content and '~' in content:
            data = content.split('~')
            if len(data) > 40:
                return {
                    'name': data[1],
                    'close': safe_float(data[3]),
                    'open': safe_float(data[4]) if safe_float(data[4]) > 0 else safe_float(data[3]),
                    'high': safe_float(data[33]),
                    'low': safe_float(data[34]),
                    'volume': safe_float(data[6])/10000,
                    'amount': safe_float(data[37])/100000000,
                    'pct': safe_float(data[5]),
                }
    except Exception as e:
        pass
    return None

def get_index_tencent():
    """获取上证指数"""
    try:
        url = 'https://qt.gtimg.cn/q=s_sh000001'
        headers = {'User-Agent': 'Mozilla/5.0'}
        resp = requests.get(url, headers=headers, timeout=8)
        content = resp.text
        
        # 上证指数格式: v_s_sh000001="1~上证指数~000001~4117.41~35.34~0.87~566322249~93861138~~674103.60~ZS~"
        if content and '~' in content:
            # 去掉开头 v_s_ 和引号
            data = content.replace('v_s_sh000001="', '').strip('"~').split('~')
            if len(data) > 6:
                return {
                    'name': data[1],
                    'code': data[2],
                    'close': safe_float(data[3]),
                    'change': safe_float(data[4]),
                    'pct': safe_float(data[5]),
                    'volume': safe_float(data[6])/100000000,
                }
    except Exception as e:
        pass
    return None

if __name__ == '__main__':
    positions = [
        ('002639', '雪人集团', 20.60, 100),
        ('002195', '岩山科技', 10.00, 100),
        ('563230', '卫星ETF', 1.575, 1000)
    ]
    
    print("=== 个股行情 ===")
    stock_data = {}
    for code, name, cost, qty in positions:
        quote = get_tencent_quote(code)
        if quote:
            stock_data[code] = quote
            profit = (quote['close'] - cost) * qty
            profit_pct = (quote['close'] - cost) / cost * 100
            print(f"{quote['name']}({code}): 现价={quote['close']:.2f}, 涨跌幅={quote['pct']:+.2f}%")
            print(f"  开盘={quote['open']:.2f}, 最高={quote['high']:.2f}, 最低={quote['low']:.2f}")
            print(f"  成交量={quote['volume']:.2f}万, 成交额={quote['amount']:.2f}亿")
            print(f"  成本={cost:.2f}, 盈亏={profit:+.2f}({profit_pct:+.2f}%)")
            print()
    
    print("=== 大盘行情 ===")
    idx = get_index_tencent()
    if idx:
        print(f"上证指数({idx['code']}): 现价={idx['close']:.2f}, 涨跌幅={idx['pct']:+.2f}%")
        print(f"  涨跌额={idx['change']:.2f}, 成交量={idx['volume']:.2f}亿")
    else:
        print("获取失败")
