#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
多源实时行情获取工具 - 自动切换 + 失败重试
支持: 新浪财经、腾讯财经、东方财富、AkShare
"""

import requests
import json
import time
from datetime import datetime

class MultiSourceStockData:
    """多源股票数据获取器"""
    
    def __init__(self):
        self.results = {}  # 存储各数据源结果
        self.errors = {}   # 存储错误信息
        self.sources_tried = []
    
    # ==================== 新浪财经 ====================
    def get_sina(self, stock_code):
        """新浪财经API"""
        try:
            # 判断沪深
            if stock_code.startswith('6'):
                code = 'sh' + stock_code
            else:
                code = 'sz' + stock_code
            
            url = f'https://hq.sinajs.cn/list={code}'
            headers = {
                'Referer': 'https://finance.sina.com.cn',
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            response = requests.get(url, headers=headers, timeout=5)
            response.encoding = 'gb2312'
            
            data = response.text
            if '=' in data and len(data.split('=')) > 1:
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
            self.errors['sina'] = str(e)
            return None
    
    # ==================== 腾讯财经 ====================
    def get_tencent(self, stock_code):
        """腾讯财经API"""
        try:
            # 判断沪深
            if stock_code.startswith('6'):
                code = 'sh' + stock_code
            else:
                code = 'sz' + stock_code
            
            url = f'https://qt.gtimg.cn/q={code}'
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            response = requests.get(url, timeout=5)
            response.encoding = 'utf-8'
            
            data = response.text
            if data and '=' in data:
                raw_data = data.split('=')[1].replace('"', '').replace(';', '')
                parts = raw_data.split('~')
                
                if len(parts) > 40:
                    return {
                        'code': stock_code,
                        'name': parts[1],
                        'open': float(parts[5]) if parts[5] else 0,
                        'pre_close': float(parts[4]) if parts[4] else 0,
                        'price': float(parts[3]) if parts[3] else 0,
                        'high': float(parts[33]) if parts[33] else 0,
                        'low': float(parts[34]) if parts[34] else 0,
                        'volume': int(parts[6]) if parts[6] else 0,
                        'amount': float(parts[37]) if parts[37] else 0,
                        'source': '腾讯财经'
                    }
            return None
        except Exception as e:
            self.errors['tencent'] = str(e)
            return None
    
    # ==================== 东方财富 ====================
    def get_eastmoney(self, stock_code):
        """东方财富API"""
        try:
            # 判断沪深 (1=上海, 0=深圳)
            if stock_code.startswith('6'):
                secid = f'1.{stock_code}'
            else:
                secid = f'0.{stock_code}'
            
            url = f'https://push2.eastmoney.com/api/qt/stock/get?secid={secid}&fields=f43,f44,f45,f47,f48,f57,f58,f60,f169,f170,f171,f173,f177,f178,f187,f188,f189,f190,f191,f192,f193,f194,f195,f196,f197,f198,f199'
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            response = requests.get(url, headers=headers, timeout=5)
            data = response.json()
            
            if data.get('data'):
                d = data['data']
                return {
                    'code': stock_code,
                    'name': d.get('f58', ''),
                    'price': d.get('f43', 0) / 1000,
                    'pre_close': d.get('f60', 0) / 1000,
                    'open': d.get('f44', 0) / 1000,
                    'high': d.get('f45', 0) / 1000,
                    'low': d.get('f47', 0) / 1000,
                    'volume': d.get('f48', 0),
                    'amount': d.get('f57', 0),
                    'change_pct': d.get('f170', 0) / 100,
                    'source': '东方财富'
                }
            return None
        except Exception as e:
            self.errors['eastmoney'] = str(e)
            return None
    
    # ==================== 网易财经 ====================
    def get_163(self, stock_code):
        """网易财经API"""
        try:
            # 判断沪深
            if stock_code.startswith('6'):
                code = '1' + stock_code
            else:
                code = '0' + stock_code
            
            url = f'http://quotes.money.163.com/service/chddata.html?code={code}&fields=TCLOSE;HIGH;LOW;TOPEN;LCLOSE;CHG;PCHG;TURNOVER;VOTURNOVER;VATURNOVER'
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            response = requests.get(url, headers=headers, timeout=5)
            response.encoding = 'gb2312'
            
            # 网易返回CSV格式，取最新一行
            lines = response.text.strip().split('\n')
            if len(lines) > 1:
                last_line = lines[-1]
                parts = last_line.split(',')
                if len(parts) >= 10:
                    return {
                        'code': stock_code,
                        'name': parts[2],
                        'price': float(parts[3]) if parts[3] else 0,
                        'pre_close': float(parts[6]) if parts[6] else 0,
                        'source': '网易财经'
                    }
            return None
        except Exception as e:
            self.errors['163'] = str(e)
            return None
    
    # ==================== 主函数：自动多源获取 ====================
    def get_realtime(self, stock_code, max_retries=2):
        """
        多源自动获取实时行情
        优先级: 新浪 → 腾讯 → 东方财富 → 网易
        """
        sources = [
            ('sina', self.get_sina),
            ('tencent', self.get_tencent),
            ('eastmoney', self.get_eastmoney),
            ('163', self.get_163),
        ]
        
        result = None
        
        for source_name, source_func in sources:
            for retry in range(max_retries):
                self.sources_tried.append(source_name)
                print(f"  📡 尝试 {source_name} ({retry+1}/{max_retries})...", end=" ")
                
                result = source_func(stock_code)
                
                if result:
                    print(f"✅ 成功!")
                    self.results[source_name] = result
                    return result
                else:
                    print(f"❌ 失败")
                    time.sleep(0.5)  # 短暂等待后重试
        
        # 所有源都失败
        print(f"  ⚠️ 所有数据源均失败")
        return None
    
    def get_index(self, index_code='sh000001'):
        """获取大盘指数"""
        # 上证指数: sh000001, 深证成指: sz399001
        index_map = {
            'sh000001': ('1.000001', '上证指数'),
            'sz399001': ('0.399001', '深证成指'),
            'sz399006': ('0.399006', '创业板指'),
        }
        
        if index_code not in index_map:
            return None
        
        secid, name = index_map[index_code]
        
        try:
            url = f'https://push2.eastmoney.com/api/qt/ul/np.get?secid={secid}'
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            response = requests.get(url, headers=headers, timeout=5)
            data = response.json()
            
            if data.get('data'):
                d = data['data']
                return {
                    'code': index_code,
                    'name': name,
                    'price': d.get('ul', 0),
                    'change_pct': d.get('ur', 0),
                    'source': '东方财富'
                }
        except Exception as e:
            print(f"获取指数失败: {e}")
        
        # 备用: 新浪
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
                    'source': '新浪'
                }
        except Exception as e:
            print(f"备用指数获取也失败: {e}")
        
        return None


def test_multi_source():
    """测试多源获取"""
    print("="*70)
    print("多源实时行情测试")
    print("="*70)
    
    client = MultiSourceStockData()
    
    # 测试持仓股票
    test_stocks = [
        ('002639', '雪人集团'),
        ('002195', '岩山科技'),
        ('563230', '卫星ETF'),
    ]
    
    print("\n📈 个股行情:")
    for code, name in test_stocks:
        print(f"\n  {name}({code}):")
        result = client.get_realtime(code)
        if result:
            change = ((result['price'] - result.get('pre_close', result['price'])) / result.get('pre_close', 1) * 100)
            print(f"    💰 价格: ¥{result['price']:.3f}")
            print(f"    📊 涨跌: {change:+.2f}%")
            print(f"    📦 来源: {result['source']}")
        else:
            print(f"    ❌ 获取失败")
            print(f"    错误: {client.errors}")
    
    # 测试大盘指数
    print("\n\n📊 大盘指数:")
    indices = [
        ('sh000001', '上证指数'),
        ('sz399001', '深证成指'),
    ]
    
    for code, name in indices:
        print(f"\n  {name}({code}):")
        result = client.get_index(code)
        if result:
            print(f"    💰 价格: ¥{result['price']:.2f}")
            print(f"    📊 涨跌: {result['change_pct']:+.2f}%")
            print(f"    📦 来源: {result['source']}")
        else:
            print(f"    ❌ 获取失败")
    
    print("\n" + "="*70)
    print(f"尝试的数据源: {client.sources_tried}")
    print("="*70)


if __name__ == "__main__":
    test_multi_source()
