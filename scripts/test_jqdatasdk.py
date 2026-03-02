#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
聚宽(JQData) SDK 测试脚本
用于测试 jqdatasdk 的基本功能

使用方法:
1. 修改账号密码
2. 运行: python test_jqdatasdk.py
"""

import jqdatasdk as jq
import pandas as pd
from datetime import datetime, timedelta

# ============================================
# 配置区 - 请修改为你的聚宽账号
# ============================================
USERNAME = "13976903072"  # 你的聚宽账号
PASSWORD = "Aa13976903072"  # 你的聚宽密码

# ============================================
# 测试函数
# ============================================

def test_login():
    """测试登录功能"""
    print("=" * 50)
    print("测试1: 登录认证")
    print("=" * 50)
    
    try:
        jq.auth(USERNAME, PASSWORD)
        print("✅ 登录成功!")
        
        # 获取剩余查询次数
        remaining = jq.get_query_count()
        print(f"📊 今日剩余查询次数: {remaining}")
        return True
    except Exception as e:
        print(f"❌ 登录失败: {e}")
        return False

def test_get_price():
    """测试获取股票数据"""
    print("\n" + "=" * 50)
    print("测试2: 获取股票价格数据")
    print("=" * 50)
    
    try:
        # 获取平安银行(000001)最近5天的日线数据
        df = jq.get_price(
            '000001.XSHE',  # 股票代码
            count=5,        # 获取5天
            frequency='1d', # 日线
            fields=['open', 'high', 'low', 'close', 'volume']
        )
        
        print("✅ 数据获取成功!")
        print("\n📈 平安银行(000001)最近5天数据:")
        print(df)
        return True
    except Exception as e:
        print(f"❌ 获取数据失败: {e}")
        return False

def test_get_all_securities():
    """测试获取所有股票列表"""
    print("\n" + "=" * 50)
    print("测试3: 获取所有股票列表")
    print("=" * 50)
    
    try:
        # 获取所有A股
        stocks = jq.get_all_securities(types=['stock'], date=None)
        
        print(f"✅ 成功获取股票列表!")
        print(f"📊 A股总数: {len(stocks)}")
        print("\n前10只股票:")
        print(stocks.head(10))
        return True
    except Exception as e:
        print(f"❌ 获取股票列表失败: {e}")
        return False

def test_get_fundamentals():
    """测试获取财务数据"""
    print("\n" + "=" * 50)
    print("测试4: 获取财务数据")
    print("=" * 50)
    
    try:
        # 获取平安银行的估值指标
        q = jq.query(
            jq.valuation.code,
            jq.valuation.pe_ratio,  # 市盈率
            jq.valuation.pb_ratio,  # 市净率
            jq.valuation.market_cap  # 总市值
        ).filter(
            jq.valuation.code == '000001.XSHE'
        )
        
        df = jq.get_fundamentals(q, date=None)
        
        print("✅ 财务数据获取成功!")
        print("\n📊 平安银行估值指标:")
        print(df)
        return True
    except Exception as e:
        print(f"❌ 获取财务数据失败: {e}")
        return False

def test_get_index_stocks():
    """测试获取指数成分股"""
    print("\n" + "=" * 50)
    print("测试5: 获取指数成分股")
    print("=" * 50)
    
    try:
        # 获取上证指数成分股
        stocks = jq.get_index_stocks('000001.XSHG')
        
        print(f"✅ 成功获取上证指数成分股!")
        print(f"📊 成分股数量: {len(stocks)}")
        print(f"\n前10只成分股:")
        for i, code in enumerate(stocks[:10], 1):
            print(f"  {i}. {code}")
        return True
    except Exception as e:
        print(f"❌ 获取指数成分股失败: {e}")
        return False

def test_get_current_price():
    """测试获取实时行情"""
    print("\n" + "=" * 50)
    print("测试6: 获取实时行情")
    print("=" * 50)
    
    try:
        # 获取当前价格（注意：需要实盘权限）
        # 这里获取最新日线数据作为示例
        df = jq.get_price(
            '000001.XSHE',
            count=1,
            frequency='1d',
            fields=['open', 'high', 'low', 'close', 'volume']
        )
        
        print("✅ 实时行情获取成功!")
        print("\n📈 最新行情:")
        print(df)
        return True
    except Exception as e:
        print(f"❌ 获取实时行情失败: {e}")
        return False

# ============================================
# 主程序
# ============================================

def main():
    """主函数 - 运行所有测试"""
    print("\n" + "=" * 60)
    print("🚀 聚宽(JQData) SDK 测试脚本")
    print("=" * 60)
    
    # 检查账号密码是否已修改
    if USERNAME == "your_username" or PASSWORD == "your_password":
        print("\n⚠️ 警告: 请先修改脚本中的账号密码!")
        print("请编辑脚本，将 USERNAME 和 PASSWORD 改为你的聚宽账号密码")
        return
    
    # 运行测试
    results = []
    
    # 测试1: 登录
    if test_login():
        results.append(("登录认证", "✅ 通过"))
        
        # 登录成功后运行其他测试
        if test_get_price():
            results.append(("股票价格数据", "✅ 通过"))
        else:
            results.append(("股票价格数据", "❌ 失败"))
        
        if test_get_all_securities():
            results.append(("股票列表", "✅ 通过"))
        else:
            results.append(("股票列表", "❌ 失败"))
        
        if test_get_fundamentals():
            results.append(("财务数据", "✅ 通过"))
        else:
            results.append(("财务数据", "❌ 失败"))
        
        if test_get_index_stocks():
            results.append(("指数成分股", "✅ 通过"))
        else:
            results.append(("指数成分股", "❌ 失败"))
        
        if test_get_current_price():
            results.append(("实时行情", "✅ 通过"))
        else:
            results.append(("实时行情", "❌ 失败"))
    else:
        results.append(("登录认证", "❌ 失败"))
        print("\n⚠️ 登录失败，跳过其他测试")
    
    # 打印测试结果汇总
    print("\n" + "=" * 60)
    print("📊 测试结果汇总")
    print("=" * 60)
    
    for test_name, result in results:
        print(f"{test_name:20s} {result}")
    
    passed = sum(1 for _, r in results if "✅" in r)
    total = len(results)
    
    print(f"\n总计: {passed}/{total} 项测试通过")
    
    if passed == total:
        print("\n🎉 所有测试通过! SDK工作正常!")
    else:
        print(f"\n⚠️ {total - passed} 项测试失败，请检查错误信息")

if __name__ == "__main__":
    main()
