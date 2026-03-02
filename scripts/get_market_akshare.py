#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
A股短线操作指南生成脚本 - 使用AKShare
"""
import os
import json

try:
    import akshare as ak
    
    print("=== 今日大盘行情 ===")
    
    # 获取A股实时行情（大盘指数）
    try:
        df = ak.stock_zh_a_spot_em()
        # 筛选主要指数
        indices = df[df['代码'].isin(['000001', '399001', '399006'])]
        for _, row in indices.iterrows():
            print(f"{row['名称']}: {row['最新价']} ({row['涨跌幅']:+.2f}%)")
    except Exception as e:
        print(f"获取失败: {e}")
        
except Exception as e:
    print(f"Error: {e}")
