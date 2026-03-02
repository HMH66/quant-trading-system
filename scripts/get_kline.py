import requests
import json

def get_kline_data(code, days=5):
    """获取股票K线数据"""
    try:
        if code.startswith('6'):
            symbol = f'sh{code}'
        else:
            symbol = f'sz{code}'
        
        # 新浪日K线接口
        url = f'https://money2.finance.sina.com.cn/quotes_service/api/json_v2.php/CN_MarketData.getKLineData?symbol={symbol}&scale=240&ma=no'
        resp = requests.get(url, timeout=10)
        
        if resp.text:
            data = json.loads(resp.text)
            if data and len(data) > 0:
                # 取最近几天的数据
                recent = data[-days:] if len(data) >= days else data
                
                result = []
                for d in recent:
                    result.append({
                        'day': d.get('day', ''),
                        'open': float(d.get('open', 0)),
                        'high': float(d.get('high', 0)),
                        'low': float(d.get('low', 0)),
                        'close': float(d.get('close', 0)),
                        'volume': float(d.get('volume', 0)),
                    })
                return result
    except Exception as e:
        return [{'error': str(e)}]
    return None

# 测试
codes = ['001896', '002493', '002736']
for code in codes:
    print(f"\n=== {code} ===")
    kline = get_kline_data(code, 5)
    if kline:
        print(json.dumps(kline, ensure_ascii=False, indent=2))
