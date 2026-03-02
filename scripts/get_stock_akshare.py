# -*- coding: utf-8 -*-
import akshare as ak
import json

# 持仓股票
stocks = [
    ('002639', '雪人集团'),
    ('002195', '岩山科技'),
    ('563230', '卫星ETF')
]

print("=== 个股行情 ===")
for code, name in stocks:
    try:
        df = ak.stock_zh_a_spot_em()
        row = df[df['代码'] == code]
        if not row.empty:
            price = row['最新价'].values[0]
            pct = row['涨跌幅'].values[0]
            change = row['涨跌额'].values[0]
            vol = row['成交量'].values[0]
            amount = row['成交额'].values[0]
            print(f"{code} {name}: {price:.2f} {change:+.2f} ({pct:+.2f}%)")
    except Exception as e:
        print(f"Error {code}: {e}")

print("\n=== 大盘行情 ===")
try:
    df = ak.index_zh_a_spot_em()
    sh = df[df['代码'] == '000001']
    if not sh.empty:
        price = sh['最新价'].values[0]
        pct = sh['涨跌幅'].values[0]
        change = sh['涨跌额'].values[0]
        print(f"上证指数: {price:.2f} {change:+.2f} ({pct:+.2f}%)")
except Exception as e:
    print(f"Error: {e}")
