# -*- coding: utf-8 -*-
import urllib.request
import json

# 持仓
positions = [
    {"code": "002639", "name": "雪人集团", "shares": 100, "cost": 20.6, "market": "sz"},
    {"code": "002195", "name": "岩山科技", "shares": 100, "cost": 10.0, "market": "sz"},
    {"code": "563230", "name": "卫星ETF", "shares": 1000, "cost": 1.575, "market": "sh"},
    {"code": "600871", "name": "石化油服", "shares": 100, "cost": 3.20, "market": "sh"},
]

def get_stock(code, market):
    try:
        url = f"https://hq.sinajs.cn/list={market}{code}"
        req = urllib.request.Request(url, headers={
            'User-Agent': 'Mozilla/5.0',
            'Referer': 'https://finance.sina.com.cn'
        })
        response = urllib.request.urlopen(req, timeout=5)
        data = response.read().decode('gb2312')
        if '=' in data:
            parts = data.split('=')[1].strip('";\n').split(',')
            if len(parts) > 9:
                name = parts[0]
                open_p = float(parts[1])
                prev_close = float(parts[2])
                price = float(parts[3])
                high = float(parts[4])
                low = float(parts[5])
                volume = float(parts[8])  # 股数
                amount = float(parts[9])  # 金额
                change_pct = (price - prev_close) / prev_close * 100
                return {
                    'name': name,
                    'open': open_p,
                    'close': prev_close,
                    'price': price,
                    'high': high,
                    'low': low,
                    'volume': volume,
                    'amount': amount,
                    'change_pct': round(change_pct, 2),
                }
    except Exception as e:
        print(f"Error {code}: {e}")
    return None

results = {}
for p in positions:
    data = get_stock(p['code'], p['market'])
    if data:
        data['shares'] = p['shares']
        data['cost'] = p['cost']
        results[p['code']] = data

# 上证
idx_data = get_stock("000001", "sh")
if idx_data:
    results['000001'] = idx_data

print(json.dumps(results, ensure_ascii=False))
