import requests
import json

stocks = ['000010', '000007', '600023']

for code in stocks:
    try:
        # Get data from eastmoney
        url = 'https://push2.eastmoney.com/api/qt/stock/get'
        secid = f'0.{code}' if not code.startswith('6') else f'1.{code}'
        params = {
            'fltt': 2,
            'fields': 'f43,f44,f45,f46,f47,f48,f50,f51,f52,f57,f58,f59,f60,f116,f117,f118,f162,f167,f168,f169,f170,f171,f173,f177,f178,f181,f182,f184,f185,f187,f188,f189,f190,f191,f192,f193,f194,f195,f196,f197,f198,f199,f200,f201,f202,f203',
            'secid': secid
        }
        r = requests.get(url, params=params, timeout=10)
        data = r.json()
        
        if data.get('data'):
            d = data['data']
            name = d.get('f58', code)
            price = d.get('f43', 0) / 1000  # 价格
            open_p = d.get('f46', 0) / 1000
            high = d.get('f44', 0) / 1000
            low = d.get('f45', 0) / 1000
            vol = d.get('f47', 0)  # 成交量(手)
            amount = d.get('f48', 0)  # 成交额(元)
            pct = d.get('f170', 0) / 100  # 涨跌幅
            change = d.get('f169', 0) / 1000  # 涨跌额
            vol_ratio = d.get('f192', 0)  # 量比
            turnover = d.get('f188', 0) / 100  # 换手率
            outside = d.get('f181', 0)  # 外盘(手)
            inside = d.get('f182', 0)  # 内盘(手)
            main_net = d.get('f199', 0)  # 主力净流入
            
            print(f'{name} ({code}):')
            print(f'  开盘: {open_p:.2f}  当前: {price:.2f}  最高: {high:.2f}  最低: {low:.2f}')
            print(f'  成交量: {vol/10000:.2f}万手  成交额: {amount/100000000:.2f}亿')
            print(f'  涨跌幅: {pct:+.2f}%  涨跌额: {change:+.2f}')
            print(f'  量比: {vol_ratio:.2f}  换手率: {turnover:.2f}%')
            print(f'  外盘: {outside/10000:.2f}万  内盘: {inside/10000:.2f}万')
            print(f'  主力净流入: {main_net/10000:.2f}万')
            print()
    except Exception as e:
        print(f'Error {code}: {e}')
        import traceback
        traceback.print_exc()
        print()
