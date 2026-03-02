import requests
import json

# 获取大盘指数
indices = {
    '上证指数': '000001',
    '深证成指': '399001',
    '创业板指': '399006',
    '科创50': '000688'
}

print("=" * 50)
print("【大盘实时行情】")
print("=" * 50)

for name, code in indices.items():
    try:
        url = f'https://hq.sinajs.cn/list=s_{code}'
        resp = requests.get(url, timeout=5)
        if resp.text and '=' in resp.text:
            data = resp.text.split('=')[1].strip('";').split(',')
            if len(data) > 4:
                price = float(data[1])
                change = float(data[2])
                change_pct = float(data[3])
                print(f"{name}: {price:.2f} ({change:+.2f}, {change_pct:+.2f}%)")
    except Exception as e:
        print(f"{name}: 获取失败 - {e}")

print("\n" + "=" * 50)
print("【强势股扫描】")
print("=" * 50)

# 扫描热门板块龙头（主板）
try:
    # 获取涨幅榜
    url = 'https://hq.sinajs.cn/list=sh000001,sh000688,sz399001,sz399006'
    resp = requests.get(url, timeout=5)
    print(resp.text[:500] if resp.text else "无数据")
except Exception as e:
    print(f"扫描失败: {e}")
