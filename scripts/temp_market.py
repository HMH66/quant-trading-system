import json
import requests

# Get market data from sina
url = 'https://hq.sinajs.cn/list=n_sh000001,sz399001,sz399006,sz399487'
headers = {'Referer': 'https://finance.sina.com.cn'}

try:
    r = requests.get(url, headers=headers, timeout=10)
    lines = r.text.split('\n')
    for line in lines:
        if '=' in line:
            code = line.split('=')[0].split('_')[-1]
            data = line.split('=')[1].strip('";').split(',')
            if len(data) > 1:
                name = data[0]
                price = data[1] if data[1] else 'N/A'
                change = data[2] if len(data) > 2 else '0'
                pct = data[3] if len(data) > 3 else '0'
                print(f"{name}: {price} ({pct}%)")
except Exception as e:
    print(f"Error: {e}")
