#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
快速获取A股指数数据
"""
import requests

# 使用新浪财经API（更快）
index_codes = {
    'sh000001': '上证指数',
    'sz399001': '深证成指', 
    'sz399006': '创业板指'
}

print("=== 今日大盘行情 ===")

for code, name in index_codes.items():
    try:
        url = f"https://hq.sinajs.cn/list={code}"
        headers = {
            'Referer': 'https://finance.sina.com.cn/',
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        resp = requests.get(url, headers=headers, timeout=3)
        text = resp.text
        
        if 'var hq_str' in text:
            data = text.split('=')[1].strip('";').split(',')
            # 上证指数格式: ["名称","今开盘","昨收盘","当前价"...,"涨跌幅"...]
            if len(data) > 1:
                # 今开盘 = data[1], 昨收盘 = data[2], 当前价 = data[3]
                open_price = float(data[1]) if data[1] and data[1] != '0' else 0
                prev_close = float(data[2]) if data[2] and data[2] != '0' else 0
                current_price = float(data[3]) if data[3] and data[3] != '0' else 0
                
                if prev_close > 0:
                    pct = (current_price - prev_close) / prev_close * 100
                    change = current_price - prev_close
                    print(f"{name}: {current_price:.2f} ({change:+.2f} {pct:+.2f}%)")
                else:
                    print(f"{name}: {current_price:.2f}")
    except Exception as e:
        print(f"{name}: 获取失败 - {e}")

print("\n=== 正在获取强势股 ===")
