#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""使用腾讯财经API获取今日股票数据（修正版）"""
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
        if len(fields) < 40:
            continue
        
        # 指数字段（不同格式）
        if code.startswith('sh00000'):
            result['sh000001'] = {
                'name': fields[1],
                'code': fields[2],
                'close': float(fields[3]),
                'open': float(fields[4]),
                'high': float(fields[5]),
                'low': float(fields[6]),
                'volume': float(fields[7])/100000000,  # 亿手
                'amount': float(fields[8])/100000000,  # 亿元
                'pct': float(fields[32]) if fields[32] else 0  # 涨跌幅在字段32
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
                'pct': float(fields[32]) if fields[32] else 0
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
                'pct': float(fields[32]) if fields[32] else 0
            }
    
    return result

if __name__ == '__main__':
    import requests
    
    url = 'https://qt.gtimg.cn/q=sh000001,sz002639,sz002195,sz563230'
    resp = requests.get(url, timeout=10)
    
    data = parse_tencent_data(resp.text)
    print(json.dumps(data, ensure_ascii=False, indent=2))
