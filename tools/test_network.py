#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简单测试 - 检查网络连通性
"""

import requests
import time

def test_connectivity():
    """测试各数据源连通性"""
    sources = [
        ("新浪财经", "https://hq.sinajs.cn/list=sh000001"),
        ("腾讯财经", "https://qt.gtimg.cn/q=sh000001"),
        ("东方财富", "https://push2.eastmoney.com/api/qt/ul/np.get?secid=1.000001"),
        ("GitHub", "https://api.github.com"),
    ]
    
    print("="*60)
    print("网络连通性测试")
    print("="*60)
    
    for name, url in sources:
        print(f"\n📡 {name}:", end=" ")
        try:
            start = time.time()
            response = requests.get(url, timeout=5)
            elapsed = time.time() - start
            
            if response.status_code == 200:
                print(f"✅ 成功 ({elapsed:.2f}秒)")
            else:
                print(f"⚠️ 状态码: {response.status_code}")
        except requests.exceptions.Timeout:
            print(f"❌ 超时")
        except requests.exceptions.ConnectionError as e:
            print(f"❌ 连接失败: {str(e)[:50]}")
        except Exception as e:
            print(f"❌ 错误: {str(e)[:30]}")
    
    print("\n" + "="*60)

if __name__ == "__main__":
    test_connectivity()
