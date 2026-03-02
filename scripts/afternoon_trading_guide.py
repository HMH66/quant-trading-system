import requests
import json
import time

# 获取个股数据 - 修正版
def get_stock_realtime(code):
    market = 'sh' if code.startswith('6') else 'sz'
    url = f'https://qt.gtimg.cn/q={market}{code}'
    try:
        resp = requests.get(url, timeout=5)
        if resp.status_code == 200 and resp.text:
            data = resp.text
            if '"' in data:
                parts = data.split('"')[1].split('~')
                if len(parts) > 45:
                    # 解析价格数据 - 有些字段包含多个值，用/分隔
                    price_str = parts[3].split('/')[0]
                    yesterday_close_str = parts[4].split('/')[0]
                    open_str = parts[8].split('/')[0]
                    high_str = parts[9].split('/')[0]
                    low_str = parts[10].split('/')[0]
                    vol_str = parts[6].split('/')[0]
                    amount_str = parts[7].split('/')[0]
                    
                    current_price = float(price_str) if price_str else 0
                    yesterday_close = float(yesterday_close_str) if yesterday_close_str else 0
                    pct = ((current_price - yesterday_close) / yesterday_close * 100) if yesterday_close > 0 else 0
                    
                    return {
                        'code': code,
                        'name': parts[1],
                        'price': current_price,
                        'yesterday_close': yesterday_close,
                        'change': current_price - yesterday_close,
                        'pct': pct,
                        'open': float(open_str) if open_str else 0,
                        'high': float(high_str) if high_str else 0,
                        'low': float(low_str) if low_str else 0,
                        'volume': float(vol_str) if vol_str else 0,
                        'amount': float(amount_str) if amount_str else 0,
                        'volume_ratio': float(parts[12]) if parts[12] else 0,
                        'turnover': float(parts[13]) if parts[13] else 0,
                    }
    except Exception as e:
        print(f"Error: {code} - {e}")
    return None

# 获取用户持仓股和推荐的股票
stocks_to_analyze = [
    ('002696', '百洋股份'),  # 推荐
    ('601865', '福莱特'),    # 推荐
    ('601997', '贵阳银行'),  # 推荐
    ('600871', '石化油服'),  # 持仓
    ('002195', '岩山科技'),  # 持仓
    ('002639', '雪人集团'),  # 持仓
]

print("=" * 60)
print("📊 短线操作指南 - 2026年2月27日 14:00")
print("=" * 60)

# 大盘数据
indices_data = {
    '上证指数': 4163.86,
    '深证成指': 14487.09,
    '创业板指': 3309.37,
    '科创50': 1487.70
}

print("\n【大盘综述】")
print(f"上证指数: {indices_data['上证指数']:.2f} (+0.42%)")
print(f"深证成指: {indices_data['深证成指']:.2f} (-0.12%)")
print(f"创业板指: {indices_data['创业板指']:.2f} (-1.06%)")
print(f"科创50: {indices_data['科创50']:.2f} (+0.12%)")
print("\n解读: 大盘分化明显，上证指数和科创50小幅上涨，创业板指领跌。")

print("\n" + "=" * 60)
print("【重点推荐股票】")
print("=" * 60)

for i, (code, name) in enumerate(stocks_to_analyze[:3], 1):
    detail = get_stock_realtime(code)
    if detail:
        print(f"\n{i}. {detail['code']} {detail['name']}")
        print(f"   当前价: {detail['price']:.2f}元")
        print(f"   涨跌幅: {detail['pct']:+.2f}%")
        print(f"   昨收: {detail['yesterday_close']:.2f}, 涨跌: {detail['change']:+.2f}")
        print(f"   量比: {detail['volume_ratio']:.1f}, 换手率: {detail['turnover']:.2f}%")
        
        # 风险评估
        if detail['turnover'] > 15:
            risk = "⚠️ 换手率偏高，注意风险"
        elif detail['turnover'] > 5:
            risk = "✓ 换手率适中"
        else:
            risk = "✓ 换手率偏低，观望为主"
        print(f"   {risk}")
        
        # 买入建议
        buy_price = detail['price'] * 0.98  # 回调2%买入
        stop_loss = detail['price'] * 0.95  # 5%止损
        target1 = detail['price'] * 1.05    # 5%止盈
        target2 = detail['price'] * 1.10    # 10%止盈
        
        print(f"   💰 建议买入区间: {buy_price:.2f}-{detail['price']:.2f}元")
        print(f"   🛡️ 止损位: {stop_loss:.2f}元 (-5%)")
        print(f"   🎯 目标位: {target1:.2f}元 (+5%) / {target2:.2f}元 (+10%)")
        
        # 短线评价
        if detail['pct'] > 3:
            print(f"   📈 短线强度: 强势，可关注")
        elif detail['pct'] > 0:
            print(f"   📈 短线强度: 温和上涨")
        else:
            print(f"   📈 短线强度: 观望")
        
    time.sleep(0.5)

# 用户持仓股简报
print("\n" + "=" * 60)
print("【持仓股简报】")
print("=" * 60)

for code, name in stocks_to_analyze[3:]:
    detail = get_stock_realtime(code)
    if detail:
        print(f"\n{detail['code']} {detail['name']}: {detail['price']:.2f}元 ({detail['pct']:+.2f}%)")
    time.sleep(0.5)

print("\n" + "=" * 60)
print("【操作建议】")
print("=" * 60)
print("1. 今日市场分化，创业板指回调，建议控制仓位")
print("2. 关注低位蓝筹和业绩预增的周期股")
print("3. 石化油服建议明日卖出（已持有隔夜）")
print("4. 仓位建议: 保持5成仓位以下")
print("\n以上分析仅供参考，不构成投资建议。股市有风险，入市需谨慎。")
