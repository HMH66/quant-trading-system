import requests
import json

def get_realtime_stocks(codes):
    """批量获取股票实时数据"""
    if not codes:
        return []
    
    try:
        code_list = []
        for c in codes:
            if c.startswith('6'):
                code_list.append(f'sh{c}')
            else:
                code_list.append(f'sz{c}')
        
        url = 'https://hq.sinajs.cn/list=' + ','.join(code_list)
        headers = {'Referer': 'https://finance.sina.com.cn'}
        resp = requests.get(url, headers=headers, timeout=15)
        
        results = []
        content = resp.text
        
        for i, code in enumerate(codes):
            try:
                var = f'hq_str_s{code}'  # 修正格式
                if f'hq_str_{code_list[i]}' in content:
                    key = f'hq_str_{code_list[i]}'
                    data = content.split(key + '=')[1].split('\n')[0].strip('"').split(',')
                    if len(data) > 30:
                        # 新浪返回格式：0-名称,1-开盘,2-收盘,3-高位,4-低位,5-买入,6-卖出,... 
                        # 正确格式：0-名称,1-开盘价,2-前收盘,3-当前价,4-最高,5-最低,...
                        name = data[0]
                        open_price = float(data[1]) if data[1] else 0
                        pre_close = float(data[2]) if data[2] else 0
                        price = float(data[3]) if data[3] else 0
                        high = float(data[4]) if data[4] else 0
                        low = float(data[5]) if data[5] else 0
                        
                        if price > 0 and pre_close > 0:
                            pct = (price - pre_close) / pre_close * 100
                            change = price - pre_close
                            
                            # 筛选条件：价格 <= 20 元，主板
                            if price <= 20:
                                if not code.startswith('300') and not code.startswith('688'):
                                    results.append({
                                        'code': code,
                                        'name': name,
                                        'price': price,
                                        'change': round(change, 2),
                                        'pct': round(pct, 2),
                                        'high': high,
                                        'low': low,
                                        'open': open_price
                                    })
            except Exception as e:
                pass
        
        results.sort(key=lambda x: x.get('pct', 0), reverse=True)
        return results[:15]
        
    except Exception as e:
        return [{'error': str(e)}]

candidates = [
    '000001', '000002', '000063', '000333', '000425', '000528', '000651', '000725',
    '000858', '001896', '002001', '002044', '002050', '002081', '002127', '002230',
    '002236', '002251', '002311', '002352', '002371', '002385', '002415', '002460',
    '002475', '002493', '002501', '002511', '002601', '002611', '002714', '002736',
    '002812', '002841', '600000', '600009', '600016', '600019', '600028', '600030',
    '600031', '600036', '600048', '600050', '600104', '600111', '600150', '600160',
    '600176', '600183', '600187', '600276', '600309', '600406', '600436', '600519',
    '600547', '600570', '600585', '600588', '600690', '600745', '600760', '600809',
    '600837', '600887', '600893', '600905', '600918', '600989', '601012', '601088',
    '601166', '601225', '601288', '601318', '601390', '601601', '601628', '601668',
    '601688', '601698', '601728', '601766', '601818', '601857', '601888', '601989',
    '603019', '603288', '603501', '603799', '603986',
]

if __name__ == '__main__':
    stocks = get_realtime_stocks(candidates)
    print(json.dumps(stocks, ensure_ascii=False, indent=2))
