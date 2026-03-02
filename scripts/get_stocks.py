# -*- coding: utf-8 -*-
import requests
import json

stocks = [
    ('0.002639', '雪人集团'),
    ('0.002195', '岩山科技'),
    ('1.563230', '卫星ETF')
]

print("=== 个股行情 ===")
for secid, name in stocks:
    try:
        r = requests.get(f'https://push2.eastmoney.com/api/qt/stock/get?fields=f43,f44,f57,f58,f107,f127,f169,f170,f171,f173,f177&secid={secid}&cb=', timeout=10)
        data = r.json()
        if data.get('data'):
            d = data['data']
            price = d.get('f43', 0)
            pct = d.get('f169', 0)
            print(f"{d.get('f57')} {name}: {price} ({pct}%)")
    except Exception as e:
        print(f"Error {name}: {e}")

# 上证指数
print("\n=== 大盘行情 ===")
try:
    r = requests.get('https://push2.eastmoney.com/api/qt/ulist.np/get?fltt=2&fields=f1,f2,f3,f4,f12,f13,f104,f105,f106&secid=1.000001&cb=', timeout=10)
    data = r.json()
    if data.get('data') and data['data'].get('diff'):
        d = data['data']['diff'][0]
        print(f"上证指数: {d.get('f2')} ({d.get('f3')}%)")
except Exception as e:
    print(f"Error: {e}")
