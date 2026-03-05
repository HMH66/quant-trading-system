#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
量化交易系统 - 配置文件
"""

# ============ 基础配置 ============

# 初始资金 (元)
INITIAL_CAPITAL = 100000

# 最大持仓数
MAX_POSITIONS = 3

# 单票最大仓位 (比例)
MAX_SINGLE_POSITION = 0.5  # 50%

# 最小仓位 (比例)
MIN_SINGLE_POSITION = 0.3  # 30%


# ============ 交易参数 ============

# 买入条件
BUY_MIN_SCORE = 65          # 最低买入分数
BUY_MIN_CHAN_SCORE = 10     # 最低缠论分数
REQUIRE_BUY_POINT = True     # 是否要求缠论买点

# 卖出条件
STOP_LOSS = -7               # 止损线 (%)
STOP_PROFIT = 15             # 止盈线 (%)
TRAILING_STOP = 5            # 移动止损 (%)
MAX_HOLDING_DAYS = 10        # 最大持仓天数


# ============ 风控参数 ============

# 单日最大亏损 (%)
MAX_DAILY_LOSS = -5

# 连续亏损次数上限
MAX_CONTINUOUS_LOSS = 2

# 休息天数
REST_DAYS = 3

# 最低保留现金
MIN_CASH_RESERVE = 10000


# ============ 选股池 ============

# 自选股列表
WATCH_LIST = [
    '002639',   # 雪人集团
    '002195',   # 岩山科技
    '563230',   # 卫星ETF
    '600871',   # 石化油服
    # 添加更多...
]

# 黑名单 (禁止交易)
BLACKLIST = []


# ============ 因子权重 ============

# 因子权重配置 (总分100)
FACTOR_WEIGHTS = {
    'chan': 30,       # 缠论因子 30分
    'tech': 25,       # 技术因子 25分
    'money': 15,      # 资金因子 15分
    'concept': 10,    # 热点因子 10分
    'zt_gene': 10,   # 涨停基因 10分
    'other': 10,      # 其他 10分
}


# ============ 缠论参数 ============

# 笔的最小K线数
MIN_BRUSH_KLINES = 5

# 中枢的最小K线数
MIN_CENTER_KLINES = 20

# 背驰判断的K线数
DIVERGENCE_KLINES = 20


# ============ 技术参数 ============

# 均线参数
MA_PERIODS = [5, 10, 20]

# RSI参数
RSI_PERIOD = 14
RSI_OVERSOLD = 30
RSI_OVERBOUGHT = 70

# MACD参数
MACD_FAST = 12
MACD_SLOW = 26
MACD_SIGNAL = 9


# ============ 数据源配置 ============

# 数据源优先级
DATA_SOURCES = ['akshare', 'tushare', 'sina']

# 数据缓存时间 (秒)
DATA_CACHE_TIME = 300

# 请求间隔 (秒)
REQUEST_INTERVAL = 0.5


# ============ 交易时段 ============

TRADING_HOURS = {
    'morning': {
        'start': '09:30',
        'end': '11:30'
    },
    'afternoon': {
        'start': '13:00',
        'end': '15:00'
    },
    'pre_market': {
        'start': '09:15',
        'end': '09:25'
    }
}


# ============ 中信API配置 (待实现) ============

# API配置占位
BROKER_API = {
    'broker': 'citic',
    'api_key': '',
    'api_secret': '',
    'account_id': '',
    'mode': 'simulate'  # simulate / real
}


# ============ 输出配置 ============

# 日志级别
LOG_LEVEL = 'INFO'

# 报告格式
REPORT_FORMAT = 'markdown'

# 是否发送通知
ENABLE_NOTIFICATIONS = True

# 通知群组
NOTIFICATION_GROUP = '-1003881202558'
