#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
快速数据获取工具 - 使用新浪财经API（备用方案，速度快）
"""

import requests
import json

def get_sina_realtime(stock_code):
    """
    获取单只股票实时行情（新浪财经API）
    stock_code: 格式 '002639' 或 'sh600000'
    """
    try:
        # 判断沪深
        if stock_code.startswith('6'):
            code = 'sh' + stock_code
        else:
            code = 'sz' + stock_code
        
        url = f'https://hq.sinajs.cn/list={code}'
        headers = {'Referer': 'https://finance.sina.com.cn'}
        
        response = requests.get(url, headers=headers, timeout=5)
        response.encoding = 'gb2312'
        
        data = response.text
        if '=' in data:
            raw_data = data.split('=')[1].replace(';', '').replace('"', '')
            parts = raw_data.split(',')
            
            if len(parts) > 30:
                return {
                    'code': stock_code,
                    'name': parts[0],
                    'open': float(parts[1]),
                    'pre_close': float(parts[2]),
                    'price': float(parts[3]),
                    'high': float(parts[4]),
                    'low': float(parts[5]),
                    'bid': float(parts[6]),
                    'ask': float(parts[7]),
                    'volume': int(parts[8]),
                    'amount': float(parts[9]),
                    'source': '新浪财经'
                }
        return None
        
    except Exception as e:
        print(f"获取失败: {e}")
        return None

def get_sina_index(index_code='sh000001'):
    """获取大盘指数"""
    try:
        url = f'https://hq.sinajs.cn/list={index_code}'
        response = requests.get(url, timeout=5)
        response.encoding = 'gb2312'
        
        data = response.text
        if '=' in data:
            raw_data = data.split('=')[1].replace(';', '').replace('"', '')
            parts = raw_data.split(',')
            
            return {
                'code': index_code,
                'name': parts[0],
                'price': float(parts[1]),
                'change_pct': float(parts[2]),
                'volume': int(parts[8])
            }
        return None
    except Exception as e:
        print(f"获取指数失败: {e}")
        return None

def test_quick_data():
    """测试快速数据获取"""
    print("="*60)
    print("快速数据测试（新浪财经API）")
    print("="*60)
    
    # 测试1: 岩山科技
    print("\n1. 岩山科技(002195):")
    stock = get_sina_realtime('002195')
    if stock:
        print(f"   ✅ 成功!")
        print(f"   名称: {stock['name']}")
        print(f"   价格: ¥{stock['price']:.2f}")
        change = ((stock['price'] - stock['pre_close']) / stock['pre_close'] * 100)
        print(f"   涨跌: {change:+.2f}%")
        print(f"   成交量: {stock['volume']:,}手")
    else:
        print("   ❌ 失败")
    
    # 测试2: 上证指数
    print("\n2. 上证指数:")
    index = get_sina_index('sh000001')
    if index:
        print(f"   ✅ 成功!")
        print(f"   名称: {index['name']}")
        print(f"   价格: ¥{index['price']:.2f}")
        print(f"   涨跌: {index['change_pct']:+.2f}%")
    else:
        print("   ❌ 失败")
    
    # 测试3: 雪人集团
    print("\n3. 雪人集团(002639):")
    stock = get_sina_realtime('002639')
    if stock:
        print(f"   ✅ 成功!")
        print(f"   名称: {stock['name']}")
        print(f"   价格: ¥{stock['price']:.2f}")
    else:
        print("   ❌ 失败")
    
    print("\n" + "="*60)
    print("测试完成!")
    print("="*60)

if __name__ == "__main__":
    test_quick_data()
