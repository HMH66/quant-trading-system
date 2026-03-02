import requests

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Referer': 'https://finance.sina.com.cn/'
}

# Popular active stocks under 20 yuan (main board only)
test_stocks = [
    ('600010', '包钢股份'),
    ('600019', '宝钢股份'),
    ('600028', '中国石化'),
    ('600050', '中国联通'),
    ('600104', '上汽集团'),
    ('600111', '北方稀土'),
    ('600157', '永泰能源'),
    ('600221', '海航控股'),
    ('600256', '广汇能源'),
    ('600297', '广汇汽车'),
    ('600362', '江西铜业'),
    ('600415', '小商品城'),
    ('600516', '方大炭素'),
    ('600518', '康美药业'),
    ('600519', '贵州茅台'),  # This will be >20, for testing
    ('600547', '山东黄金'),
    ('600585', '海螺水泥'),
    ('600690', '海尔智家'),
    ('600871', '石化油服'),
    ('600900', '长江电力'),
    ('601006', '大秦铁路'),
    ('601088', '中国神华'),
    ('601166', '兴业银行'),
    ('601288', '农业银行'),
    ('601318', '中国平安'),
    ('601398', '工商银行'),
    ('601668', '中国建筑'),
    ('601857', '中国石油'),
    ('601988', '中国银行'),
    ('601989', '中国重工'),
]

results = []

for code, name in test_stocks:
    try:
        url = f"https://hq.sinajs.cn/list=sh{code}"
        resp = requests.get(url, headers=headers, timeout=5)
        content = resp.text
        if content and '=' in content:
            data = content.split('=')[1].strip('";').split(',')
            if len(data) > 3:
                actual_name = data[0]
                pre_close = float(data[1]) if data[1] else 0
                close = float(data[2]) if data[2] else 0
                
                # Filter: price <= 20 yuan
                if close > 0 and close <= 20:
                    pct = (close - pre_close) / pre_close * 100
                    results.append({
                        'code': code,
                        'name': actual_name,
                        'price': close,
                        'pct': pct,
                        'pre_close': pre_close
                    })
                    print(f"{code} {actual_name}: {close:.2f} ({pct:+.2f}%)")
    except Exception as e:
        print(f"{code} {name}: 获取失败 - {e}")

print(f"\n共找到 {len(results)} 只符合条件的股票")

# Sort by percentage change
results.sort(key=lambda x: x['pct'], reverse=True)

print("\n=== 涨幅排名 ===")
for i, stock in enumerate(results[:10], 1):
    print(f"{i}. {stock['code']} {stock['name']}: {stock['price']:.2f} ({stock['pct']:+.2f}%)")
