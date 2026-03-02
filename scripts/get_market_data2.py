import requests
import json

# Try to get data from different sources
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Referer': 'https://finance.sina.com.cn/'
}

# Try Sina finance API
print("=== 尝试获取大盘数据 ===")

# Get Shanghai index
try:
    url = "https://hq.sinajs.cn/list=sh000001"
    resp = requests.get(url, headers=headers, timeout=10)
    content = resp.text
    print(f"Sina raw response: {content[:200]}")
    if content and '=' in content:
        data = content.split('=')[1].strip('";').split(',')
        if len(data) > 3:
            name = data[0]
            price = float(data[1]) if data[1] else 0
            change = float(data[2]) if data[2] else 0
            pct = float(data[3]) if data[3] else 0
            print(f"上证指数: {price:.2f} ({pct:+.2f}%)")
except Exception as e:
    print(f"上证指数获取失败: {e}")

# Get Shenzhen index
try:
    url = "https://hq.sinajs.cn/list=sz399001"
    resp = requests.get(url, headers=headers, timeout=10)
    content = resp.text
    if content and '=' in content:
        data = content.split('=')[1].strip('";').split(',')
        if len(data) > 3:
            price = float(data[1]) if data[1] else 0
            pct = float(data[3]) if data[3] else 0
            print(f"深证成指: {price:.2f} ({pct:+.2f}%)")
except Exception as e:
    print(f"深证成指获取失败: {e}")

# Get ChiNext index
try:
    url = "https://hq.sinajs.cn/list=sz399006"
    resp = requests.get(url, headers=headers, timeout=10)
    content = resp.text
    if content and '=' in content:
        data = content.split('=')[1].strip('";').split(',')
        if len(data) > 3:
            price = float(data[1]) if data[1] else 0
            pct = float(data[3]) if data[3] else 0
            print(f"创业板指: {price:.2f} ({pct:+.2f}%)")
except Exception as e:
    print(f"创业板指获取失败: {e}")

# Get up/down stock count
try:
    url = "https://hq.sinajs.cn/list=sz399005"
    resp = requests.get(url, headers=headers, timeout=10)
    content = resp.text
    if content and '=' in content:
        data = content.split('=')[1].strip('";').split(',')
        if len(data) > 3:
            up = data[1] if data[1] else '0'
            down = data[2] if data[2] else '0'
            flat = data[3] if data[3] else '0'
            print(f"涨跌家数: 上涨 {up} | 下跌 {down} | 平盘 {flat}")
except Exception as e:
    print(f"涨跌家数获取失败: {e}")
