#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AKShare数据源集成 - A股实时和历史数据
替代Tushare的数据获取
"""

import akshare as ak
import pandas as pd
from datetime import datetime, timedelta

class AKShareData:
    """AKShare数据获取类"""
    
    def __init__(self):
        self.source = "东方财富 via AKShare"
    
    def get_realtime_quotes(self, stock_code):
        """
        获取单只股票实时行情
        stock_code: 格式 '000001' 或 '002639'
        """
        try:
            # 东方财富实时行情
            df = ak.stock_zh_a_spot_em()
            
            # 筛选目标股票
            stock = df[df['代码'] == stock_code]
            
            if stock.empty:
                return None
            
            row = stock.iloc[0]
            
            return {
                'code': stock_code,
                'name': row['名称'],
                'price': row['最新价'],
                'change_pct': row['涨跌幅'],
                'change_amount': row['涨跌额'],
                'volume': row['成交量'],
                'amount': row['成交额'],
                'high': row['最高'],
                'low': row['最低'],
                'open': row['开盘'],
                'pre_close': row['昨收'],
                'source': self.source,
                'update_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
        except Exception as e:
            print(f"获取实时行情失败: {e}")
            return None
    
    def get_stock_basic(self, market='all'):
        """
        获取股票列表
        market: '沪A', '深A', '北A', '创业板', '科创板', 'all'
        """
        try:
            df = ak.stock_zh_a_spot_em()
            return df
        except Exception as e:
            print(f"获取股票列表失败: {e}")
            return None
    
    def get_daily_history(self, stock_code, start_date=None, end_date=None, period="daily"):
        """
        获取股票历史日线
        stock_code: 股票代码，如 '000001'
        start_date: 开始日期 'YYYY-MM-DD'
        end_date: 结束日期 'YYYY-MM-DD'
        """
        try:
            df = ak.stock_zh_a_hist(
                symbol=stock_code, 
                period=period,
                start_date=start_date or (datetime.now() - timedelta(days=30)).strftime('%Y%m%d'),
                end_date=end_date or datetime.now().strftime('%Y%m%d'),
                adjust="qfq"
            )
            
            # 转换列名
            df.columns = [
                'date', 'open', 'close', 'high', 'low', 'volume', 'amount',
                'amplitude', 'change_pct', 'change_amount', 'turnover'
            ]
            
            return df
        except Exception as e:
            print(f"获取历史数据失败: {e}")
            return None
    
    def get_index_realtime(self, index_code='sh000001'):
        """
        获取指数实时行情
        index_code: 'sh000001'(上证指数), 'sz399001'(深证成指), 'sz399006'(创业板指)
        """
        try:
            if index_code == 'sh000001':
                df = ak.index_spot_em()
            else:
                df = ak.stock_zh_a_spot_em()
            
            return df
        except Exception as e:
            print(f"获取指数行情失败: {e}")
            return None
    
    def get_market_overview(self):
        """
        获取大盘整体情况
        """
        try:
            # 上证指数
            sh_df = ak.index_spot_em()
            sh = sh_df[sh_df['代码'] == '000001'].iloc[0]
            
            # A股整体
            a_df = ak.stock_zh_a_spot_em()
            up_count = len(a_df[a_df['涨跌幅'] > 0])
            down_count = len(a_df[a_df['涨跌幅'] < 0])
            total = len(a_df)
            
            return {
                'sh_index': {
                    'code': '000001',
                    'name': '上证指数',
                    'price': sh['最新价'],
                    'change_pct': sh['涨跌幅']
                },
                'market': {
                    'total': total,
                    'up': up_count,
                    'down': down_count,
                    'flat': total - up_count - down_count,
                    'up_ratio': round(up_count / total * 100, 2) if total > 0 else 0
                }
            }
        except Exception as e:
            print(f"获取大盘概况失败: {e}")
            return None
    
    def get_concept_detail(self, concept_name):
        """
        获取概念板块详情
        concept_name: 概念名称，如 '人工智能', '新能源'
        """
        try:
            df = ak.stock_board_concept_cons_ths(symbol=concept_name)
            return df
        except Exception as e:
            print(f"获取概念板块失败: {e}")
            return None


def test_akshare():
    """测试AKShare数据获取"""
    data = AKShareData()
    
    print("="*60)
    print("AKShare数据源测试")
    print("="*60)
    
    # 测试1: 获取岩山科技实时行情
    print("\n1. 获取岩山科技(002195)实时行情:")
    quote = data.get_realtime_quotes('002195')
    if quote:
        print(f"   名称: {quote['name']}")
        print(f"   最新价: ¥{quote['price']}")
        print(f"   涨跌幅: {quote['change_pct']}%")
        print(f"   成交量: {quote['volume']}手")
    else:
        print("   ❌ 获取失败")
    
    # 测试2: 获取大盘概况
    print("\n2. 获取大盘概况:")
    overview = data.get_market_overview()
    if overview:
        print(f"   上证指数: {overview['sh_index']['price']} ({overview['sh_index']['change_pct']}%)")
        print(f"   上涨: {overview['market']['up']}家")
        print(f"   下跌: {overview['market']['down']}家")
        print(f"   上涨比例: {overview['market']['up_ratio']}%")
    
    # 测试3: 获取历史数据
    print("\n3. 获取岩山科技最近5日历史数据:")
    history = data.get_daily_history('002195', period="daily")
    if history is not None and not history.empty:
        print(history.head())
    
    print("\n" + "="*60)
    print("测试完成!")
    print("="*60)


if __name__ == "__main__":
    test_akshare()
