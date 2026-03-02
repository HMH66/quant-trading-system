import requests
import json

def get_stock_detail(code):
    """获取股票详细分析数据"""
    try:
        # 判断市场
        if code.startswith('6'):
            secid = f'1.{code}'
        else:
            secid = f'0.{code}'
        
        url = f'https://push2.eastmoney.com/api/qt/stock/get?secid={secid}&fields=f43,f44,f45,f46,f47,f48,f50,f51,f52,f55,f57,f58,f59,f60,f116,f117,f162,f167,f168,f169,f170,f171,f173,f177,f127,f128,f129,f130,f131,f132,f133,f134,f135,f136,f137,f138,f139,f140,f141,f142'
        resp = requests.get(url, timeout=10)
        data = resp.json()
        
        if data.get('data'):
            d = data['data']
            
            # 基本数据
            result = {
                'code': code,
                'name': d.get('f58', ''),
                'price': d.get('f43', 0) / 1000 if d.get('f43') else 0,
                'change': d.get('f44', 0) / 1000 if d.get('f44') else 0,
                'pct': d.get('f45', 0) / 1000 if d.get('f45') else 0,
                'high': d.get('f46', 0) / 1000 if d.get('f46') else 0,
                'low': d.get('f47', 0) / 1000 if d.get('f47') else 0,
                'open': d.get('f50', 0) / 1000 if d.get('f50') else 0,
                'pre_close': d.get('f52', 0) / 1000 if d.get('f52') else 0,
                'volume': d.get('f47', 0) / 10000 if d.get('f47') else 0,  # 手
                'amount': d.get('f48', 0) / 100000000 if d.get('f48') else 0,  # 亿
                'turnover': d.get('f38', 0) / 100 if d.get('f38') else 0,  # 换手率
                'pe': d.get('f162', 0) / 100 if d.get('f162') else 0,  # 市盈率
                'pb': d.get('f167', 0) / 100 if d.get('f167') else 0,  # 市净率
                '52high': d.get('f60', 0) / 1000 if d.get('f60') else 0,
                '52low': d.get('f59', 0) / 1000 if d.get('f59') else 0,
            }
            
            # 计算额外指标
            if result['open'] > 0:
                result['open_pct'] = round((result['price'] - result['open']) / result['open'] * 100, 2)
            
            if result['pre_close'] > 0:
                result['amplitude'] = round((result['high'] - result['low']) / result['pre_close'] * 100, 2)
            
            return result
            
    except Exception as e:
        return {'code': code, 'error': str(e)}
    
    return None

stocks = ['001896', '002493', '002736']
results = []

for code in stocks:
    detail = get_stock_detail(code)
    if detail:
        results.append(detail)

print(json.dumps(results, ensure_ascii=False, indent=2))
