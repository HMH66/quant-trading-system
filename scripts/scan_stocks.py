import requests
import json
import random

def get_realtime_stock(stock_code):
    """获取单个股票实时数据"""
    try:
        # 转换股票代码
        if stock_code.startswith('6'):
            code = f'1.{stock_code}'
        else:
            code = f'0.{stock_code}'
        
        url = f'https://push2.eastmoney.com/api/qt/stock/get?secid={code}&fields=f43,f44,f45,f46,f47,f48,f50,f51,f52,f55,f57,f58,f59,f60,f116,f117,f162,f167,f168,f169,f170,f171,f173,f177'
        resp = requests.get(url, timeout=5)
        data = resp.json()
        
        if data.get('data'):
            d = data['data']
            return {
                'code': stock_code,
                'name': d.get('f58', ''),
                'price': d.get('f43', 0) / 1000 if d.get('f43') else 0,
                'change': d.get('f44', 0) / 1000 if d.get('f44') else 0,
                'pct': d.get('f45', 0) / 1000 if d.get('f45') else 0,
                'vol': d.get('f47', 0) / 10000 if d.get('f47') else 0,  # 手
                'amount': d.get('f47', 0) / 100000000 if d.get('f47') else 0,  # 亿
                'turnover': d.get('f38', 0) / 100 if d.get('f38') else 0,  # 换手率
                'amplitude': d.get('f44', 0) / 1000 if d.get('f44') else 0,
            }
    except Exception as e:
        return {'code': stock_code, 'error': str(e)}
    return None

def scan_strong_stocks():
    """扫描强势股票（价格<=20元的涨停或接近涨停的股票）"""
    
    # 热门板块的龙头股或强势股（主板，价格<=20元）
    candidates = [
        # 制造业
        '000001', '000002', '000063', '000333', '000425', '000528', '000651', '000725',
        '000858', '001896', '002001', '002044', '002050', '002081', '002127', '002230',
        '002236', '002251', '002311', '002352', '002371', '002385', '002410', '002415',
        '002460', '002475', '002493', '002501', '002511', '002601', '002611', '002714',
        '002736', '002812', '002841', '600000', '600009', '600016', '600019', '600028',
        '600030', '600031', '600036', '600048', '600050', '600104', '600111', '600150',
        '600160', '600176', '600183', '600187', '600276', '600309', '600406', '600436',
        '600519', '600547', '600570', '600585', '600588', '600690', '600745', '600760',
        '600809', '600837', '600887', '600893', '600905', '600918', '600926', '600989',
        '601012', '601088', '601166', '601225', '601288', '601318', '601390', '601601',
        '601628', '601668', '601688', '601698', '601728', '601766', '601818', '601857',
        '601888', '601989', '603019', '603288', '603501', '603799', '603986',
    ]
    
    results = []
    for code in candidates:
        stock = get_realtime_stock(code)
        if stock and 'price' in stock and stock['price'] > 0:
            # 筛选条件：价格 <= 20 元，主板股票
            if stock['price'] <= 20:
                # 排除创业板和科创板
                if not code.startswith('300') and not code.startswith('688'):
                    results.append(stock)
    
    # 按涨幅排序
    results.sort(key=lambda x: x.get('pct', 0), reverse=True)
    return results[:20]

if __name__ == '__main__':
    stocks = scan_strong_stocks()
    print(json.dumps(stocks, ensure_ascii=False, indent=2))
