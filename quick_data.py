import requests
import json
import sys

# 使用新浪财经API快速获取数据
def get_stock_data(code):
    # 转换代码格式
    if code.startswith('00') or code.startswith('30') or code.startswith('002'):
        url = f"https://hq.sinajs.cn/list=sz{code}"
    elif code.startswith('60') or code.startswith('68'):
        url = f"https://hq.sinajs.cn/list=sh{code}"
    else:
        url = f"https://hq.sinajs.cn/list={code}"
    
    try:
        r = requests.get(url, timeout=5)
        content = r.text
        if content:
            parts = content.split('=')
            if len(parts) > 1:
                data = parts[1].strip().split(',')
                if len(data) > 30:
                    return {
                        'name': data[0],
                        'open': float(data[1]) if data[1] else 0,
                        'close': float(data[2]) if data[2] else 0,
                        'high': float(data[3]) if data[3] else 0,
                        'low': float(data[4]) if data[4] else 0,
                        'volume': float(data[8]) if data[8] else 0,
                    }
    except Exception as e:
        print(f"Error getting {code}: {e}", file=sys.stderr)
    return None

# 获取大盘指数
def get_index_data():
    indices = {
        'sh000001': '上证指数',
        'sz399001': '深证成指',
        'sz399006': '创业板指'
    }
    results = {}
    for code, name in indices.items():
        data = get_stock_data(code)
        if data:
            results[name] = data
    return results

# 获取持仓股票
stocks = [
    ("002639", "雪人集团"),
    ("002195", "岩山科技"),
    ("563230", "卫星ETF")
]

print("=" * 60)
print("【A股盘前交易指南 - 2026年3月2日】")
print("=" * 60)

# 获取大盘
print("\n【大盘昨日收盘情况】")
indices = get_index_data()
for name, data in indices.items():
    print(f"{name}: {data['close']:.2f}")

print("\n【持仓股票最新行情】")
for code, name in stocks:
    data = get_stock_data(code)
    if data:
        print(f"{name}({code}): 现价={data['close']:.2f}, 涨跌={data['close']-data['open']:.2f}")
    else:
        print(f"{name}({code}): 数据获取失败")
