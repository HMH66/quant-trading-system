import requests
import json

# 获取持仓股票实时数据
stocks = [
    ('002639', '雪人集团'),
    ('002195', '岩山科技'),
    ('563230', '卫星ETF'),
    ('600871', '石化油服')
]

results = []
for code, name in stocks:
    try:
        if code.startswith('5'):
            url = f'https://hq.sinajs.cn/list=f_{code}'
        else:
            url = f'https://hq.sinajs.cn/list=sh{code}'
        
        resp = requests.get(url, timeout=5)
        content = resp.text
        if 'var hq_str' in content:
            data = content.split('=')[1].strip('";').split(',')
            if len(data) > 5:
                price = float(data[0]) if data[0] else 0
                change = float(data[1]) if data[1] else 0
                pct = float(data[2]) if data[2] else 0
                vol = float(data[4]) if data[4] else 0
                amount = float(data[5]) if data[5] else 0
                results.append({
                    'code': code,
                    'name': name,
                    'price': price,
                    'change': change,
                    'pct': pct,
                    'vol': vol,
                    'amount': amount
                })
    except Exception as e:
        results.append({'code': code, 'name': name, 'error': str(e)})

print(json.dumps(results, ensure_ascii=False, indent=2))
