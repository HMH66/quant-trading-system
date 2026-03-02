import requests
import re
import json

# 获取上证指数
url = 'https://qt.gtimg.cn/q=ssh000001'
headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
resp = requests.get(url, headers=headers, timeout=10)
text = resp.text
match = re.search(r'"([^"]+)"', text)
if match:
    parts = match.group(1).split('~')
    print('=== 上证指数 ===')
    print('最新:', parts[1] if len(parts) > 1 else 'N/A')
    print('涨跌幅:', parts[2] if len(parts) > 2 else 'N/A', '%')
    print('涨跌额:', parts[3] if len(parts) > 3 else 'N/A')
    print('成交量:', parts[4] if len(parts) > 4 else 'N/A')
    print('成交额:', parts[5] if len(parts) > 5 else 'N/A')
    print('今开:', parts[17] if len(parts) > 17 else 'N/A')
    print('最高:', parts[33] if len(parts) > 33 else 'N/A')
    print('最低:', parts[34] if len(parts) > 34 else 'N/A')
    print('昨收:', parts[30] if len(parts) > 30 else 'N/A')

# 获取深证成指
url2 = 'https://qt.gtimg.cn/q=ssh399001'
resp2 = requests.get(url2, headers=headers, timeout=10)
text2 = resp2.text
match2 = re.search(r'"([^"]+)"', text2)
if match2:
    parts2 = match2.group(1).split('~')
    print()
    print('=== 深证成指 ===')
    print('最新:', parts2[1] if len(parts2) > 1 else 'N/A')
    print('涨跌幅:', parts2[2] if len(parts2) > 2 else 'N/A', '%')
    print('成交量:', parts2[4] if len(parts2) > 4 else 'N/A')
    print('成交额:', parts2[5] if len(parts2) > 5 else 'N/A')

# 获取创业板指
url3 = 'https://qt.gtimg.cn/q=ssh399006'
resp3 = requests.get(url3, headers=headers, timeout=10)
text3 = resp3.text
match3 = re.search(r'"([^"]+)"', text3)
if match3:
    parts3 = match3.group(1).split('~')
    print()
    print('=== 创业板指 ===')
    print('最新:', parts3[1] if len(parts3) > 1 else 'N/A')
    print('涨跌幅:', parts3[2] if len(parts3) > 2 else 'N/A', '%')
    print('成交量:', parts3[4] if len(parts3) > 4 else 'N/A')
    print('成交额:', parts3[5] if len(parts3) > 5 else 'N/A')
