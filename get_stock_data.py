import requests
import json

stocks = {
    '002639': '雪人集团',
    '002195': '岩山科技',
    '563230': '卫星ETF'
}

results = {}
for code, name in stocks.items():
    try:
        url = f'https://hq.sinajs.cn/list={code}'
        headers = {'Referer': 'https://finance.sina.com.cn'}
        resp = requests.get(url, headers=headers, timeout=5)
        if resp.status_code == 200:
            content = resp.text
            if '=' in content:
                data = content.split('=')[1].strip(';"').split(',')
                if len(data) >= 8:
                    results[code] = {
                        'name': name,
                        'price': float(data[0]) if data[0] else 0,
                        'change': float(data[1]) if data[1] else 0,
                        'change_pct': float(data[2]) if data[2] else 0,
                        'volume': float(data[3]) if data[3] else 0,
                        'open': float(data[5]) if data[5] else 0,
                        'high': float(data[6]) if data[6] else 0,
                        'low': float(data[7]) if data[7] else 0
                    }
    except Exception as e:
        print(f'Error: {code} - {e}')

print(json.dumps(results, ensure_ascii=False, indent=2))
