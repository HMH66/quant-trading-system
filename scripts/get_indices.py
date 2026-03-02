import requests
import json

def get_index_data():
    """获取大盘指数数据"""
    indices = {
        's_sh000001': '上证指数',
        's_sz399001': '深证成指',
        's_sz399006': '创业板指',
        's_sh000688': '科创50'
    }
    results = []
    
    try:
        codes = ','.join(indices.keys())
        url = f'https://hq.sinajs.cn/list={codes}'
        headers = {'Referer': 'https://finance.sina.com.cn'}
        resp = requests.get(url, headers=headers, timeout=10)
        content = resp.text
        
        for code, name in indices.items():
            try:
                var = f'hq_str_{code}'
                if var in content:
                    data = content.split(var + '=')[1].split('\n')[0].strip('"').split(',')
                    if len(data) > 5:
                        price = float(data[1])
                        change = float(data[2])
                        pct = float(data[3])
                        vol = float(data[4]) / 100000000 if data[4] else 0
                        results.append({
                            'name': name,
                            'price': round(price, 2),
                            'change': round(change, 2),
                            'pct': round(pct, 2),
                            'vol': round(vol, 2)
                        })
                    else:
                        results.append({'name': name, 'error': 'insufficient data'})
                else:
                    results.append({'name': name, 'error': 'not found'})
            except Exception as e:
                results.append({'name': name, 'error': str(e)})
    except Exception as e:
        results.append({'error': str(e)})
    
    return results

if __name__ == '__main__':
    indices = get_index_data()
    print(json.dumps(indices, ensure_ascii=False, indent=2))
