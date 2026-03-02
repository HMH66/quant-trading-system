import requests
import json

# Get real-time quotes for major indices
indices = {
    'sh000001': '上证指数',
    'sz399001': '深证成指',
    'sz399006': '创业板指',
    'sh000688': '科创50'
}

print("=== 大盘实时行情 ===")
for code, name in indices.items():
    try:
        url = f'https://hq.sinajs.cn/list={code}'
        resp = requests.get(url, timeout=5)
        content = resp.text
        if content and '=' in content:
            data = content.split('=')[1].strip('";').split(',')
            if len(data) > 1:
                price = float(data[1]) if data[1] else 0
                change = float(data[2]) if data[2] else 0
                pct = float(data[3]) if data[3] else 0
                print(f"{name}: {price:.2f} ({pct:+.2f}%)")
    except Exception as e:
        print(f"{name}: 获取失败 - {e}")

print("\n=== 涨跌家数 ===")
try:
    # Get涨跌家数
    url = 'https://hq.sinajs.cn/list=sz399005'
    resp = requests.get(url, timeout=5)
    content = resp.text
    if content and '=' in content:
        data = content.split('=')[1].strip('";').split(',')
        up = data[1] if data[1] else '0'
        down = data[2] if data[2] else '0'
        flat = data[3] if data[3] else '0'
        print(f"上涨: {up} | 下跌: {down} | 平盘: {flat}")
except Exception as e:
    print(f"涨跌家数获取失败: {e}")
