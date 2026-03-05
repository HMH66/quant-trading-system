# 快速数据获取 - 使用新浪财经API
import requests
import json

def get_sina_data(stock_code):
    """获取新浪财经实时数据"""
    url = f"https://hq.sinajs.cn/list={stock_code}"
    headers = {'Referer': 'https://finance.sina.com.cn'}
    try:
        resp = requests.get(url, headers=headers, timeout=5)
        if resp.status_code == 200:
            content = resp.text
            if content:
                parts = content.split('=')
                if len(parts) >= 2:
                    data = parts[1].strip('";\n').split(',')
                    if len(data) >= 6:
                        return {
                            'open': float(data[1]),
                            'high': float(data[2]),
                            'low': float(data[3]),
                            'close': float(data[4]),
                            'volume': float(data[5])/100 if float(data[5]) > 0 else 0
                        }
    except Exception as e:
        return {'error': str(e)}

# 股票代码映射
stocks = {
    'sh000001': '上证指数',
    'sz399001': '深证成指', 
    'sz399006': '创业板指',
    'sz002639': '雪人集团',
    'sz002195': '岩山科技',
    'sh563230': '卫星ETF'
}

result = {}
for code, name in stocks.items():
    data = get_sina_data(code)
    result[name] = data
    print(f"{name}: {data}")

print("\n=== JSON ===")
print(json.dumps(result, ensure_ascii=False, indent=2))
