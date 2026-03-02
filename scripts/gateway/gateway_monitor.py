#!/usr/bin/env python3
"""
Gateway 健康检查和自动重启脚本
每5分钟检查一次，如果掉线就自动重启
"""
import subprocess
import time
import sys

def check_gateway():
    """检查Gateway是否运行"""
    try:
        result = subprocess.run(
            ['openclaw', 'gateway', 'status'],
            capture_output=True,
            text=True,
            timeout=10
        )
        return 'running' in result.stdout.lower() or result.returncode == 0
    except:
        return False

def restart_gateway():
    """重启Gateway"""
    try:
        # 先停止
        subprocess.run(['openclaw', 'gateway', 'stop'], capture_output=True, timeout=10)
        time.sleep(2)
        # 再启动（后台模式）
        subprocess.Popen(
            ['openclaw', 'gateway'],
            creationflags=subprocess.CREATE_NEW_CONSOLE
        )
        return True
    except Exception as e:
        print(f"重启失败: {e}")
        return False

if __name__ == '__main__':
    if not check_gateway():
        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] Gateway 掉线，正在重启...")
        if restart_gateway():
            print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] Gateway 重启成功！")
        else:
            print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] Gateway 重启失败！")
            sys.exit(1)
    else:
        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] Gateway 运行正常")
        sys.exit(0)
