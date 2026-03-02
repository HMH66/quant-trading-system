import requests
import json

def get_stock_volume(codes):
    """获取股票成交量数据"""
    results = {}
    
    for code in codes:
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
                if len(data) > 40:
                    # 第7位是成交量(股), 第8位是成交额(元), 第9位是委比
                    vol_share = float(data[7]) / 100 if data[7] else 0  # 股
                    amount_yuan = float(data[8]) / 100000000 if data[8] else 0  # 亿元
                    # 第37-39位是5/10/20日平均量
                    vol5 = float(data[36]) / 100 if len(data) > 36 and data[36] else 0
                    
                    results[code] = {
                        'vol_share': round(vol_share, 2),
                        'amount': round(amount_yuan, 2),
                        'vol5': round(vol5, 2),
                    }
        except Exception as e:
            results[code] = {'error': str(e)}
    
    return results

codes = ['001896', '002493', '002736', '000725', '002511']
print(json.dumps(get_stock_volume(codes), ensure_ascii=False, indent=2))
