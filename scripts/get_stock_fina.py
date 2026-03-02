import requests
import json

def get_stock_fina(code):
    """从新浪获取股票财务/详细数据"""
    try:
        if code.startswith('6'):
            sina_code = f'sh{code}'
        else:
            sina_code = f'sz{code}'
        
        url = f'https://hq.sinajs.cn/list={sina_code}'
        headers = {'Referer': 'https://finance.sina.com.cn'}
        resp = requests.get(url, headers=headers, timeout=10)
        
        content = resp.text
        key = f'hq_str_{sina_code}'
        
        if key in content:
            data = content.split(key + '=')[1].split('\n')[0].strip('"').split(',')
            if len(data) > 30:
                name = data[0]
                open_p = float(data[1]) if data[1] else 0
                pre_close = float(data[2]) if data[2] else 0
                price = float(data[3]) if data[3] else 0
                high = float(data[4]) if data[4] else 0
                low = float(data[5]) if data[5] else 0
                vol = float(data[6]) / 100 / 10000 if data[6] else 0  # 手
                amount = float(data[7]) / 100000000 if data[7] else 0  # 亿
                
                return {
                    'code': code,
                    'name': name,
                    'price': price,
                    'change': round(price - pre_close, 2),
                    'pct': round((price - pre_close) / pre_close * 100, 2) if pre_close else 0,
                    'open': open_p,
                    'high': high,
                    'low': low,
                    'pre_close': pre_close,
                    'vol': round(vol, 2),
                    'amount': round(amount, 2),
                }
    except Exception as e:
        return {'code': code, 'error': str(e)}
    return None

# 测试
codes = ['001896', '002493', '002736']
results = []
for c in codes:
    r = get_stock_fina(c)
    if r:
        results.append(r)
        
print(json.dumps(results, ensure_ascii=False, indent=2))
