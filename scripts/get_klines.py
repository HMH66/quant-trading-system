# -*- coding: utf-8 -*-
import requests
import json
from datetime import datetime

# 检查当前日期
print(f"当前日期: {datetime.now().strftime('%Y-%m-%d')}")

# 股票列表
stocks = [
    ('0.002639', '雪人集团'),
    ('0.002195', '岩山科技'),
    ('1.563230', '卫星ETF')
]

print('\n=== 2026年2月数据 ===')
for secid, name in stocks:
    try:
        # 获取2026年2月数据
        r = requests.get(f'https://push2his.eastmoney.com/api/qt/stock/kline/get?secid={secid}&fields1=f1,f2,f3,f4,f5,f6&fields2=f51,f52,f53,f54,f55,f56,f57,f58,f59,f60,f61&klt=101&fqt=0&beg=20260201&end=20260224&lmt=30', timeout=10)
        data = r.json()
        if data.get('data') and data['data'].get('klines'):
            klines = data['data']['klines']
            print(f'\n{name}:')
            for kline in klines:
                parts = kline.split(',')
                print(f'  {parts[0]}: 开盘={parts[1]} 收盘={parts[2]} 最高={parts[3]} 最低={parts[4]}')
        else:
            print(f'\n{name}: 无数据')
    except Exception as e:
        print(f"Error {name}: {e}")

# 上证指数
print('\n=== 上证指数 2026年2月 ===')
try:
    r = requests.get('https://push2his.eastmoney.com/api/qt/stock/kline/get?secid=1.000001&fields1=f1,f2,f3,f4,f5,f6&fields2=f51,f52,f53,f54,f55,f56,f57,f58,f59,f60,f61&klt=101&fqt=0&beg=20260201&end=20260224&lmt=30', timeout=10)
    data = r.json()
    if data.get('data') and data['data'].get('klines'):
        klines = data['data']['klines']
        for kline in klines:
            parts = kline.split(',')
            print(f'  {parts[0]}: 开盘={parts[1]} 收盘={parts[2]} 最高={parts[3]} 最低={parts[4]}')
except Exception as e:
    print(f"Error: {e}")
