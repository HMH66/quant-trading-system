# -*- coding: utf-8 -*-
import requests
import json

# 持仓股票
stocks = [
    ('002639', '雪人集团'),
    ('002195', '岩山科技'),
    ('563230', '卫星ETF')
]

def get_sina_data(code):
    try:
        if code.startswith('56'):
            url = f'http://hq.sinajs.cn/list=f_{code}'
        else:
            url = f'http://hq.sinajs.cn/list=sh{code}'
        resp = requests.get(url, timeout=5)
        data = resp.text
        if 'var hq_str' in data:
            parts = data.split('=')[1].strip('"').split(',')
            if len(parts) > 4:
                name = parts[0]
                price = float(parts[1])
                change = float(parts[2])
                pct = float(parts[3])
                vol = float(parts[4]) if parts[4] else 0
                amount = float(parts[5]) if parts[5] else 0
                return {'name': name, 'price': price, 'change': change, 'pct': pct, 'vol': vol, 'amount': amount}
    except Exception as e:
        print(f'Error {code}: {e}')
    return None

print("=== 个股行情 ===")
for code, name in stocks:
    data = get_sina_data(code)
    if data:
        print(f"{code} {name}: {data['price']:.2f} {data['change']:+.2f} ({data['pct']:+.2f}%)")

print("\n=== 大盘行情 ===")
try:
    resp = requests.get('http://hq.sinajs.cn/list=sh000001', timeout=5)
    data = resp.text
    if 'var hq_str' in data:
        parts = data.split('=')[1].strip('"').split(',')
        idx_price = float(parts[1])
        idx_change = float(parts[2])
        idx_pct = float(parts[3])
        print(f"上证指数: {idx_price:.2f} {idx_change:+.2f} ({idx_pct:+.2f}%)")
except Exception as e:
    print(f'Error: {e}')
