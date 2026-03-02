#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""获取今日股票数据"""
import sys
import json
import requests
sys.stdout.reconfigure(encoding='utf-8')

# A股股票代码
stocks = ['002639.SZ', '002195.SZ', '563230.SZ']
indexes = ['000001.SH']  # 上证指数

def get_sina_data(codes):
    url = 'http://hq.sinajs.cn/list=' + ','.join(codes)
    resp = requests.get(url, timeout=10)
    data = {}
    for line in resp.text.split('\n'):
        if '=' in line:
            code = line.split('=')[0].split('_')[-1]
            content = line.split('=')[1].strip('"; ')
            if len(content) > 10:
                fields = content.split(',')
                if len(fields) >= 32:
                    data[code] = {
                        'name': fields[0],
                        'open': float(fields[1]),
                        'close': float(fields[2]),
                        'high': float(fields[3]),
                        'low': float(fields[4]),
                        'volume': float(fields[5])/10000,  # 万手
                        'amount': float(fields[6])/100000000,  # 亿元
                        'pct': float(fields[7])
                    }
    return data

all_codes = stocks + indexes
result = get_sina_data(all_codes)
print(json.dumps(result, ensure_ascii=False, indent=2))
