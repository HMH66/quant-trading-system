#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""使用腾讯财经API获取今日股票数据（最终版）"""
import sys
import json
import re
sys.stdout.reconfigure(encoding='utf-8')

def parse_tencent_data(text):
    """解析腾讯财经数据"""
    result = {}
    
    # 匹配所有股票数据
    pattern = r'v_(\w+)="([^"]+)"'
    matches = re.findall(pattern, text)
    
    for code, data in matches:
        fields = data.split('~')
        if len(fields) < 35:
            continue
        
        # 指数字段（不同格式）
        if code.startswith('sh00000'):
            result[code] = {
                'name': fields[1],
                'code': fields[2],
                'close': float(fields[3]),
                'open': float(fields[4]),
                'high': float(fields[5]),
                'low': float(fields[6]),
                'volume': float(fields[7])/100000000,  # 亿手
                'amount': float(fields[8])/100000000,  # 亿元
                'pct': float(fields[30]) if fields[30] else 0
            }
        elif code.startswith('sz56'):
            # ETF
            result[code] = {
                'name': fields[1],
                'code': fields[2],
                'close': float(fields[3]),
                'open': float(fields[4]),
                'high': float(fields[5]),
                'low': float(fields[6]),
                'volume': float(fields[7])/10000,  # 万手
                'amount': float(fields[8])/100000000,  # 亿元
                'pct': float(fields[30]) if fields[30] else 0
            }
        else:
            # 股票
            result[code] = {
                'name': fields[1],
                'code': fields[2],
                'close': float(fields[3]),
                'open': float(fields[4]),
                'high': float(fields[5]),
                'low': float(fields[6]),
                'volume': float(fields[7])/10000,  # 万手
                'amount': float(fields[8])/100000000,  # 亿元
                'pct': float(fields[30]) if fields[30] else 0
            }
    
    return result

if __name__ == '__main__':
    import requests
    
    url = 'https://qt.gtimg.cn/q=sh000001,sz002639,sz002195,sz563230'
    resp = requests.get(url, timeout=10)
    
    data = parse_tencent_data(resp.text)
    
    # 打印结果
    for k, v in data.items():
        print(f"{k}: {v['name']} - 收盘:{v['close']} 开盘:{v['open']} 涨跌:{v['pct']}% 量:{v['volume']}万手")
