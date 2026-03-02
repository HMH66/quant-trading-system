#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
获取当日强势股（价格≤20元，涨幅前20）
"""
import requests
import json

print("=== 今日强势股（价格≤20元）===")

try:
    # 使用东方财富涨幅榜
    url = "https://push2.eastmoney.com/api/qt/clist/get"
    params = {
        "cb": "",
        "pn": 1,
        "pz": 50,
        "po": 1,  # 降序
        "np": 1,
        "ut": "bd1d9ddb04089700cf9c27f6f7426281",
        "fltt": 2,
        "invt": 2,
        "fid": "f3",
        "fs": "m:0+t:6,m:0+t:80,m:1+t:2,m:1+t:23",  # A股
        "fields": "f1,f2,f3,f4,f12,f13,f14"  # 代码,名称,现价,涨跌幅
    }
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    
    resp = requests.get(url, params=params, headers=headers, timeout=10)
    data = resp.json()
    
    if 'data' in data and 'diff' in data['data']:
        stocks = data['data']['diff']
        
        # 筛选价格≤20元的股票
        cheap_stocks = []
        for s in stocks:
            try:
                price = float(s.get('f2', 0)) if s.get('f2') != '-' else 0
                pct = float(s.get('f3', 0)) if s.get('f3') != '-' else 0
                code = s.get('f12', '')
                name = s.get('f14', '')
                
                if price > 0 and price <= 20 and pct > 0:
                    cheap_stocks.append({
                        'code': code,
                        'name': name,
                        'price': price,
                        'pct': pct
                    })
            except:
                pass
        
        # 按涨幅排序，取前10
        cheap_stocks.sort(key=lambda x: x['pct'], reverse=True)
        
        for i, s in enumerate(cheap_stocks[:10], 1):
            print(f"{i}. {s['name']} ({s['code']}): ¥{s['price']:.2f} ({s['pct']:+.2f}%)")
        
        # 保存推荐股票
        print(f"\n=== 筛选出 {len(cheap_stocks)} 只符合条件股票 ===")
        
except Exception as e:
    print(f"获取失败: {e}")
