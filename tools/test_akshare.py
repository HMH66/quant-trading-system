import akshare as ak
import time
import sys

print('测试AKShare数据源...')
start = time.time()

try:
    df = ak.stock_zh_a_spot_em()
    stock = df[df['代码'] == '002195']
    
    if not stock.empty:
        row = stock.iloc[0]
        print('='*50)
        print('✅ AKShare集成成功!')
        print('='*50)
        print()
        print('岩山科技 (002195):')
        print('  价格: ¥' + str(row['最新价']))
        print('  涨跌: ' + str(row['涨跌幅']) + '%')
        print('  成交量: ' + str(row['成交量']) + '手')
        print()
        print('大盘:')
        print('  总股票数: ' + str(len(df)))
        print('  上涨: ' + str(len(df[df['涨跌幅'] > 0])))
        print('  下跌: ' + str(len(df[df['涨跌幅'] < 0])))
        print()
        print('耗时: ' + str(round(time.time()-start, 1)) + '秒')
    else:
        print('❌ 未找到股票')
        sys.exit(1)
        
except Exception as e:
    print('❌ 错误: ' + str(e))
    sys.exit(1)
