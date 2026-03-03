#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VPN自动控制脚本 - 断开VPN获取股票数据 - 重连VPN
用于解决VPN阻断中国财经API的问题
"""

import subprocess
import time
import requests
import sys

def run_cmd(cmd):
    """执行系统命令"""
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    return result.returncode, result.stdout, result.stderr

def disconnect_vpn():
    """断开VPN"""
    print("🔌 断开VPN连接...")
    code, out, err = run_cmd('netsh interface set interface "APNetwork" disable')
    if code == 0:
        print("  ✅ VPN已断开")
        time.sleep(2)  # 等待网络稳定
        return True
    else:
        print(f"  ❌ 断开失败: {err}")
        return False

def connect_vpn():
    """重新连接VPN"""
    print("🔗 重新连接VPN...")
    code, out, err = run_cmd('netsh interface set interface "APNetwork" enable')
    if code == 0:
        print("  ✅ VPN已连接")
        time.sleep(3)  # 等待VPN建立
        return True
    else:
        print(f"  ❌ 连接失败: {err}")
        return False

def get_stock_data():
    """获取股票数据"""
    print("📡 尝试获取股票数据...")
    
    sources = [
        ("新浪财经", "https://hq.sinajs.cn/list=sh000001"),
        ("腾讯财经", "https://qt.gtimg.cn/q=sh000001"),
        ("东方财富", "https://push2.eastmoney.com/api/qt/ul/np.get?secid=1.000001"),
    ]
    
    for name, url in sources:
        try:
            print(f"  尝试 {name}...", end=" ")
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                print(f"✅ 成功!")
                return True
            else:
                print(f"⚠️ 状态码: {response.status_code}")
        except Exception as e:
            print(f"❌ 失败")
    
    return False

def main():
    print("="*60)
    print("VPN自动控制 - 股票数据获取")
    print("="*60)
    
    # 步骤1: 断开VPN
    if not disconnect_vpn():
        print("❌ 无法断开VPN，退出")
        return False
    
    # 步骤2: 获取数据
    success = get_stock_data()
    
    # 步骤3: 重新连接VPN
    connect_vpn()
    
    if success:
        print("\n✅ 数据获取成功!")
    else:
        print("\n❌ 数据获取失败（VPN断开后仍然失败）")
    
    print("="*60)
    return success

if __name__ == "__main__":
    main()
