import requests
import json

stocks = ['000010', '000007', '600023']

for code in stocks:
    # Get realtime data from sina
    url = f'https://hq.sinajs.cn/list=sh{code}' if code.startswith('6') else f'https://hq.sinajs.cn/list=sz{code}'
    try:
        r = requests.get(url, timeout=10)
        data = r.text.split('=')[1].strip('";').split(',')
        if len(data) > 30:
            name = data[0]
            open_price = data[1]
            close = data[2]
            high = data[3]
            low = data[4]
            vol = data[8] if len(data) > 8 else '0'
            amount = data[9] if len(data) > 9 else '0'
            
            # Get additional data from eastmoney
            url2 = 'https://push2.eastmoney.com/api/qt/stock/get'
            params = {
                'fltt': 2,
                'fields': 'f43,f44,f45,f46,f47,f48,f50,f51,f52,f57,f58,f59,f60,f116,f117,f118,f162,f167,f168,f169,f170,f171,f173,f177,f178,f181,f182,f184,f185,f187,f188,f189,f190,f191,f192,f193,f194,f195,f196,f197,f198,f199,f200,f201,f202,f203',
                'secid': f'0.{code}' if not code.startswith('6') else f'1.{code}'
            }
            r2 = requests.get(url2, params=params, timeout=10)
            extra = r2.json().get('data', {})
            
            print(f'{name} ({code}):')
            print(f'  开盘: {open_price}  当前: {close}  最高: {high}  最低: {low}')
            print(f'  成交量: {vol}  成交额: {amount}')
            print(f'  涨跌幅: {extra.get("f170","N/A")}%  涨跌额: {extra.get("f169","N/A")}')
            print(f'  量比: {extra.get("f192","N/A")}  换手: {extra.get("f188","N/A")}%')
            print(f'  外盘: {extra.get("f181","N/A")}  内盘: {extra.get("f182","N/A")}')
            print(f'  主力净流入: {extra.get("f199","N/A")}')
            print()
    except Exception as e:
        print(f'Error {code}: {e}')
        print()
