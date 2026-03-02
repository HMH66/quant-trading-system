import requests
import json

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Referer': 'https://finance.sina.com.cn/'
}

print("=== 大盘实时行情 (2026-02-26 14:00) ===")

# Get Shanghai index
try:
    url = "https://hq.sinajs.cn/list=sh000001"
    resp = requests.get(url, headers=headers, timeout=10)
    content = resp.text
    if content and '=' in content:
        data = content.split('=')[1].strip('";').split(',')
        if len(data) > 3:
            pre_close = float(data[1])  # 昨收
            close = float(data[2])      # 当前价
            pct = (close - pre_close) / pre_close * 100
            print(f"上证指数: {close:.2f} ({pct:+.2f}%)")
            sh_close = close
            sh_pct = pct
except Exception as e:
    print(f"上证指数获取失败: {e}")
    sh_close = 0
    sh_pct = 0

# Get Shenzhen index
try:
    url = "https://hq.sinajs.cn/list=sz399001"
    resp = requests.get(url, headers=headers, timeout=10)
    content = resp.text
    if content and '=' in content:
        data = content.split('=')[1].strip('";').split(',')
        if len(data) > 3:
            pre_close = float(data[1])
            close = float(data[2])
            pct = (close - pre_close) / pre_close * 100
            print(f"深证成指: {close:.2f} ({pct:+.2f}%)")
            sz_close = close
            sz_pct = pct
except Exception as e:
    print(f"深证成指获取失败: {e}")
    sz_close = 0
    sz_pct = 0

# Get ChiNext index
try:
    url = "https://hq.sinajs.cn/list=sz399006"
    resp = requests.get(url, headers=headers, timeout=10)
    content = resp.text
    if content and '=' in content:
        data = content.split('=')[1].strip('";').split(',')
        if len(data) > 3:
            pre_close = float(data[1])
            close = float(data[2])
            pct = (close - pre_close) / pre_close * 100
            print(f"创业板指: {close:.2f} ({pct:+.2f}%)")
            cy_close = close
            cy_pct = pct
except Exception as e:
    print(f"创业板指获取失败: {e}")
    cy_close = 0
    cy_pct = 0

# Get STAR 50 index
try:
    url = "https://hq.sinajs.cn/list=sh000688"
    resp = requests.get(url, headers=headers, timeout=10)
    content = resp.text
    if content and '=' in content:
        data = content.split('=')[1].strip('";').split(',')
        if len(data) > 3:
            pre_close = float(data[1])
            close = float(data[2])
            pct = (close - pre_close) / pre_close * 100
            print(f"科创50: {close:.2f} ({pct:+.2f}%)")
except Exception as e:
    print(f"科创50获取失败: {e}")

# Get up/down stock count
try:
    url = "https://hq.sinajs.cn/list=sz399005"
    resp = requests.get(url, headers=headers, timeout=10)
    content = resp.text
    if content and '=' in content:
        data = content.split('=')[1].strip('";').split(',')
        if len(data) > 3:
            up = int(float(data[1]))
            down = int(float(data[2]))
            flat = int(float(data[3]))
            print(f"\n涨跌家数: 上涨 {up} | 下跌 {down} | 平盘 {flat}")
            
            # Market sentiment judgment
            if up > down + 500:
                sentiment = "多头主导，赚钱效应良好"
            elif down > up + 500:
                sentiment = "空头主导，亏钱效应明显"
            else:
                sentiment = "多空平衡，观望情绪浓厚"
            print(f"市场情绪: {sentiment}")
except Exception as e:
    print(f"涨跌家数获取失败: {e}")

print("\n=== 今日市场总结 ===")
if sh_pct > 0.5:
    print("大盘表现: 强势上涨")
elif sh_pct < -0.5:
    print("大盘表现: 明显回调")
else:
    print("大盘表现: 震荡整理")
