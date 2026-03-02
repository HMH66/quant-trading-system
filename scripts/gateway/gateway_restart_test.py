#!/usr/bin/env python3
"""
Gateway 重启后连接测试脚本
每30分钟发送一次测试消息，直到用户回复
"""
import subprocess
import time
import os

TELEGRAM_TARGET = "1962388375"
TEST_MESSAGE = "老大，Gateway 刚重启，测试连接是否正常！请回复任意消息确认。"
CHECK_FILE = "C:\\Users\\86139\\.openclaw\\workspace\\.gateway_test_ack"

def send_test_message():
    """发送测试消息"""
    try:
        subprocess.run(
            ['openclaw', 'message', 'send', '--channel', 'telegram',
             '--target', TELEGRAM_TARGET, '--message', TEST_MESSAGE],
            capture_output=True,
            timeout=30
        )
        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] 测试消息已发送")
        return True
    except Exception as e:
        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] 发送失败: {e}")
        return False

def check_user_ack():
    """检查用户是否已确认"""
    return os.path.exists(CHECK_FILE)

def main():
    # 首次发送
    if not check_user_ack():
        send_test_message()
    
    # 循环检查，每30分钟发送一次，直到用户确认
    while not check_user_ack():
        time.sleep(1800)  # 等待30分钟
        if not check_user_ack():
            send_test_message()
    
    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] 用户已确认，测试完成")

if __name__ == '__main__':
    main()
