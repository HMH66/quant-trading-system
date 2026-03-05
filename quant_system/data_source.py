#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
量化交易系统 - 数据源模块
功能：获取股票行情、财务数据、资金流向等
"""

import json
import time
import pandas as pd
from datetime import datetime, timedelta

# ============ 行情数据 ============

def get_realtime_quote(symbols):
    """
    获取实时行情（多股）
    @param symbols: 股票代码列表，如 ['002639', '002195']
    @return: dict {symbol: quote}
    """
    try:
        import akshare as ak
        
        quotes = {}
        for symbol in symbols:
            try:
                if symbol.startswith('6'):
                    sh = 'sh' + symbol
                else:
                    sh = 'sz' + symbol
                
                df = ak.stock_zh_a_spot_em()
                row = df[df['代码'] == symbol]
                
                if not row.empty:
                    quotes[symbol] = {
                        'name': row.iloc[0]['名称'],
                        'price': float(row.iloc[0]['最新价']),
                        'change': float(row.iloc[0]['涨跌幅']),
                        'volume': float(row.iloc[0]['成交量']),
                        'amount': float(row.iloc[0]['成交额']),
                        'amplitude': float(row.iloc[0]['振幅']),
                        'high': float(row.iloc[0]['最高']),
                        'low': float(row.iloc[0]['最低']),
                        'open': float(row.iloc[0]['今开']),
                        'prev_close': float(row.iloc[0]['昨收']),
                        'time': datetime.now().strftime('%H:%M:%S')
                    }
                time.sleep(0.5)  # 避免请求过快
            except Exception as e:
                print(f"获取 {symbol} 行情失败: {e}")
                quotes[symbol] = {'error': str(e)}
        
        return quotes
        
    except Exception as e:
        return {'error': str(e)}


def get_daily_kline(symbol, days=60):
    """
    获取日K线数据
    @param symbol: 股票代码
    @param days: 获取天数
    @return: DataFrame
    """
    try:
        import akshare as ak
        
        if symbol.startswith('6'):
            sh = 'sh' + symbol
        else:
            sh = 'sz' + symbol
        
        df = ak.stock_zh_a_hist(symbol=sh, period="daily", 
                                 start_date="20250101", adjust="qfq")
        df = df.tail(days)
        return df
        
    except Exception as e:
        print(f"获取K线失败: {e}")
        return None


def get_minute_kline(symbol, minute=5):
    """
    获取分钟K线（用于日内分析）
    @param symbol: 股票代码
    @param minute: 分钟数 (1/5/15/30/60)
    @return: DataFrame
    """
    try:
        import akshare as ak
        
        if symbol.startswith('6'):
            sh = 'sh' + symbol
        else:
            sh = 'sz' + symbol
        
        period_map = {1: '1', 5: '5', 15: '15', 30: '30', 60: '60'}
        period = period_map.get(minute, '5')
        
        df = ak.stock_zh_a_hist_min_em(symbol=sh, period=period)
        return df.tail(100)  # 取最近100根K线
        
    except Exception as e:
        print(f"获取分钟K线失败: {e}")
        return None


# ============ 资金流向 ============

def get_money_flow(symbol):
    """
    获取资金流向数据
    @param symbol: 股票代码
    @return: dict
    """
    try:
        import akshare as ak
        
        if symbol.startswith('6'):
            sh = 'sh' + symbol
        else:
            sh = 'sz' + symbol
        
        df = ak.stock_individual_fund_flow(stock=sh, market="sh")
        
        if df is not None and len(df) > 0:
            latest = df.iloc[-1]
            return {
                'net_inflow_main': float(latest.get('主力净流入', 0)),
                'net_inflow_small': float(latest.get('小单净流入', 0)),
                'net_inflow_mid': float(latest.get('中单净流入', 0)),
                'net_inflow_large': float(latest.get('大单净流入', 0)),
                'net_inflow_super': float(latest.get('超大单净流入', 0)),
                'main_ratio': float(latest.get('主力净流入占比', 0)),
            }
        return {'error': '无数据'}
        
    except Exception as e:
        return {'error': str(e)}


def get_money_flow_hot():
    """
    获取资金流向热门股票
    @return: list
    """
    try:
        import akshare as ak
        df = ak.stock_individual_fund_flow_rank(indicator="今日", market="sh")
        return df.head(20)[['代码', '名称', '主力净流入净额']].to_dict('records')
    except Exception as e:
        return [{'error': str(e)}]


# ============ 热点概念 ============

def get_hot_concepts(limit=10):
    """
    获取热门概念板块
    @param limit: 返回数量
    @return: list
    """
    try:
        import akshare as ak
        df = ak.stock_board_concept_name()
        # 按涨幅排序
        df = df.sort_values('涨跌幅', ascending=False)
        return df.head(limit)[['板块名称', '涨跌幅', '总市值']].to_dict('records')
    except Exception as e:
        return [{'error': str(e)}]


def get_stock_concepts(symbol):
    """
    获取股票所属概念
    @param symbol: 股票代码
    @return: list
    """
    try:
        import akshare as ak
        
        if symbol.startswith('6'):
            sh = 'sh' + symbol
        else:
            sh = 'sz' + symbol
        
        df = ak.stock_board_concept_cons(symbol=sh)
        return df['板块名称'].tolist() if df is not None else []
        
    except Exception as e:
        return []


# ============ 龙虎榜 ============

def get_stock_lhb(symbol):
    """
    获取股票龙虎榜数据
    @param symbol: 股票代码
    @return: dict
    """
    try:
        import akshare as ak
        
        if symbol.startswith('6'):
            sh = 'sh' + symbol
        else:
            sh = 'sz' + symbol
        
        df = ak.stock_lhb_detail(stock=sh)
        
        if df is not None and len(df) > 0:
            return {
                'buy_amount': float(df['买入额'].sum() if '买入额' in df.columns else 0),
                'sell_amount': float(df['卖出额'].sum() if '卖出额' in df.columns else 0),
                'net_amount': float(df['净额'].sum() if '净额' in df.columns else 0),
                'institution_count': len(df)
            }
        return {'error': '无龙虎榜数据'}
        
    except Exception as e:
        return {'error': str(e)}


# ============ 基本面数据 ============

def get_stock_info(symbol):
    """
    获取股票基本信息
    @param symbol: 股票代码
    @return: dict
    """
    try:
        import akshare as ak
        
        df = ak.stock_individual_info_em(symbol=symbol)
        
        if df is not None:
            info = {}
            for _, row in df.iterrows():
                info[row['item']] = row['value']
            return info
        return {'error': '无数据'}
        
    except Exception as e:
        return {'error': str(e)}


def get_financial_data(symbol):
    """
    获取财务数据
    @param symbol: 股票代码
    @return: dict
    """
    try:
        import akshare as ak
        
        # 主要财务指标
        df = ak.stock_financial_abstract_ths(symbol=symbol, indicator="按报告期")
        
        if df is not None and len(df) > 0:
            latest = df.iloc[0]
            return {
                'revenue': latest.get('营业总收入'),  # 需要根据实际列名调整
                'profit': latest.get('归属净利润'),
                'roe': latest.get('净资产收益率'),
                'gross_margin': latest.get('销售毛利率'),
            }
        return {'error': '无财务数据'}
        
    except Exception as e:
        return {'error': str(e)}


# ============ 涨停板数据 ============

def get_zt_pool():
    """
    获取今日涨停板股票池
    @return: DataFrame
    """
    try:
        import akshare as ak
        df = ak.stock_zt_pool_poolwide_date()
        return df
    except Exception as e:
        return None


def is_zt_stock(symbol):
    """
    判断是否涨停板
    @param symbol: 股票代码
    @return: bool
    """
    try:
        df = get_zt_pool()
        if df is not None:
            return symbol in df['代码'].values
        return False
    except:
        return False


# ============ 大盘数据 ============

def get_market_index():
    """
    获取大盘指数
    @return: dict
    """
    try:
        import akshare as ak
        
        # 沪指
        sh = ak.index_zh_a_hist(symbol="000001", period="daily", start_date="20250301")
        # 深指
        sz = ak.index_zh_a_hist(symbol="399001", period="daily", start_date="20250301")
        
        return {
            'sh': {
                'close': float(sh.iloc[-1]['收盘']),
                'change': float(sh.iloc[-1]['涨跌幅']),
            },
            'sz': {
                'close': float(sz.iloc[-1]['收盘']),
                'change': float(sz.iloc[-1]['涨跌幅']),
            }
        }
    except Exception as e:
        return {'error': str(e)}


# ============ 北向资金 ============

def get_north_money():
    """
    获取北向资金流向
    @return: dict
    """
    try:
        import akshare as ak
        df = ak.stock_hsgt_individual_summary_spot(symbol="北上")
        
        if df is not None and len(df) > 0:
            latest = df.iloc[-1]
            return {
                'inflow': float(latest.get('北向净买入', 0)),
                'buy': float(latest.get('北向买入', 0)),
                'sell': float(latest.get('北向卖出', 0))
            }
        return {'error': '无数据'}
    except Exception as e:
        return {'error': str(e)}


# ============ 主函数 ============

def get_stock_data(symbol):
    """
    获取股票全量数据（整合）
    @param symbol: 股票代码
    @return: dict
    """
    result = {
        'symbol': symbol,
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    }
    
    # 实时行情
    quote = get_realtime_quote([symbol])
    if symbol in quote and 'error' not in quote[symbol]:
        result['quote'] = quote[symbol]
    
    # 日K线
    kline = get_daily_kline(symbol)
    if kline is not None:
        result['kline'] = kline.to_dict('records')
    
    # 资金流向
    flow = get_money_flow(symbol)
    if 'error' not in flow:
        result['money_flow'] = flow
    
    # 概念
    concepts = get_stock_concepts(symbol)
    if concepts:
        result['concepts'] = concepts
    
    # 所属板块热度
    hot = get_hot_concepts()
    if hot and concepts:
        concept_names = [c['板块名称'] for c in hot]
        result['concept_hot'] = [c for c in concepts if c in concept_names]
    
    return result


if __name__ == "__main__":
    # 测试
    data = get_stock_data("002639")
    print(json.dumps(data, ensure_ascii=False, indent=2))
