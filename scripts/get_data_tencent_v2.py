#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""使用腾讯财经API获取今日股票数据（修复版）"""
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
        if len(fields) < 50:
            continue
        
        # 根据代码判断市场
        if 'sh000001' in code or 'sh000688' in code:
            # 上证指数
            result['sh000001'] = {
                'name': fields[1],
                'code': '000001',
                'close': float(fields[3]),
                'open': float(fields[4]),
                'high': float(fields[5]),
                'low': float(fields[6]),
                'volume': float(fields[7])/100000000,  # 亿手
                'amount': float(fields[8])/100000000,  # 亿元
                'pct': float(fields[9]) if fields[9] else 0
            }
        elif code.startswith('sz56'):
            # ETF (56开头)
            result[code] = {
                'name': fields[1],
                'code': fields[2],
                'close': float(fields[3]),
                'open': float(fields[4]),
                'high': float(fields[5]),
                'low': float(fields[6]),
                'volume': float(fields[7])/10000,  # 万手
                'amount': float(fields[8])/100000000,  # 亿元
                'pct': float(fields[9]) if fields[9] else 0
            }
        else:
            # 深市股票
            result[code] = {
                'name': fields[1],
                'code': fields[2],
                'close': float(fields[3]),
                'open': float(fields[4]),
                'high': float(fields[5]),
                'low': float(fields[6]),
                'volume': float(fields[7])/10000,  # 万手
                'amount': float(fields[8])/100000000,  # 亿元
                'pct': float(fields[9]) if fields[9] else 0
            }
    
    return result

if __name__ == '__main__':
    import requests
    
    # 腾讯财经API - 使用正确格式
    # sz=深圳, sh=上海
    url = 'https://qt.gtimg.cn/q=sh000001,sz002639,sz002195,sz563230'
    resp = requests.get(url, timeout=10)
    print("Raw response:", resp.text[:500])
    print("\n---Parsed---")
    
    data = parse_tencent_data(resp.text)
    print(json.dumps(data, ensure_ascii=False, indent=2))
