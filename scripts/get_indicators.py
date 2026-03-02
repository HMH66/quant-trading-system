# -*- coding: utf-8 -*-
import requests

# 获取个股技术指标
stocks = [
    ('0.002639', '雪人集团'),
    ('0.002195', '岩山科技'),
    ('1.563230', '卫星ETF')
]

print("=== 个股技术指标 ===")
for secid, name in stocks:
    try:
        # 获取基本行情
        r = requests.get(f'https://push2.eastmoney.com/api/qt/stock/get?secid={secid}&fields=f43,f44,f45,f46,f47,f48,f50,f51,f52,f55,f57,f58,f59,f60,f116,f117,f162,f167,f168,f169,f170,f171,f173,f177&cb=', timeout=10)
        data = r.json()
        if data.get('data'):
            d = data['data']
            print(f"\n{name}:")
            print(f"  最新价: {d.get('f43')}")
            print(f"  涨跌额: {d.get('f44')}")
            print(f"  涨跌幅: {d.get('f169')}%")
            print(f"  成交量: {d.get('f8')}")
            print(f"  成交额: {d.get('f10')}")
            print(f"  振幅: {d.get('f44')}")
    except Exception as e:
        print(f"Error {name}: {e}")
