#!/usr/bin/env python3
"""
模型监控和自动切换脚本
检查各模型tokens使用情况，告警并自动切换
"""
import subprocess
import json
import sys
import os
from datetime import datetime

# 配置
ALERT_THRESHOLD = 0.80  # 80%使用率触发告警
AUTO_SWITCH = True
TELEGRAM_TARGET = "1962388375"

# 模型配置（按优先级）
MODELS = [
    {"id": "kimi-coding/k2p5", "name": "Kimi K2.5", "ctx": 262144, "priority": 1},
    {"id": "qwen-portal/coder-model", "name": "Qwen Coder", "ctx": 131072, "priority": 2},
    {"id": "zai/glm-4.7", "name": "GLM-4.7", "ctx": 200000, "priority": 3},
    {"id": "minimax/MiniMax-M2.1", "name": "Minimax M2.1", "ctx": 200000, "priority": 4},
]

def get_session_status():
    """获取当前会话状态"""
    try:
        # 使用 openclaw sessions list 获取会话状态
        result = subprocess.run(
            ['openclaw', 'sessions', 'list', '--active', '10', '--json'],
            capture_output=True,
            text=True,
            timeout=10
        )
        data = json.loads(result.stdout)
        
        # 找到主会话
        for session in data.get('sessions', []):
            if session.get('key') == 'agent:main:main':
                return session
        return None
    except Exception as e:
        print(f"获取会话状态失败: {e}")
        return None

def get_model_priority(model_name):
    """获取模型优先级"""
    model_lower = model_name.lower()
    for m in MODELS:
        if m['id'].lower() in model_lower or m['name'].lower() in model_lower:
            return m['priority'], m
    return 999, None

def send_alert(message):
    """发送告警到Telegram"""
    try:
        subprocess.run(
            ['openclaw', 'message', 'send', '--channel', 'telegram', 
             '--target', TELEGRAM_TARGET, '--message', message],
            capture_output=True,
            timeout=10
        )
    except Exception as e:
        print(f"发送告警失败: {e}")

def switch_model(model_id):
    """切换到指定模型"""
    try:
        subprocess.run(
            ['openclaw', 'models', 'set', model_id],
            capture_output=True,
            timeout=10
        )
        return True
    except Exception as e:
        print(f"切换模型失败: {e}")
        return False

def main():
    print(f"[{datetime.now()}] === 模型监控检查 ===")
    
    # 获取当前会话状态
    session = get_session_status()
    if not session:
        print(f"[{datetime.now()}] ❌ 无法获取会话状态")
        sys.exit(1)
    
    current_model = session.get('model', 'unknown')
    total_tokens = session.get('totalTokens', 0)
    context_tokens = session.get('contextTokens', 200000)
    
    # 计算使用率 (totalTokens / contextTokens)
    usage_ratio = total_tokens / context_tokens if context_tokens > 0 else 0
    
    print(f"[{datetime.now()}] 当前模型: {current_model}")
    print(f"[{datetime.now()}] 已用 Tokens: {total_tokens:,}")
    print(f"[{datetime.now()}] 上下文上限: {context_tokens:,}")
    print(f"[{datetime.now()}] 使用率: {usage_ratio*100:.1f}%")
    
    # 检查是否超过阈值
    if usage_ratio > ALERT_THRESHOLD:
        print(f"[{datetime.now()}] ⚠️ 警告: 上下文使用率超过 {ALERT_THRESHOLD*100:.0f}%")
        
        # 获取当前模型优先级
        current_priority, current_model_cfg = get_model_priority(current_model)
        
        # 找到下一个可用模型
        next_model = None
        for m in MODELS:
            if m['priority'] > current_priority:
                next_model = m
                break
        
        if next_model:
            alert_msg = f"⚠️ **模型告警**\n\n当前模型: {current_model}\n上下文使用: {usage_ratio*100:.1f}%\n即将耗尽，自动切换到: {next_model['name']}"
            
            print(f"[{datetime.now()}] {alert_msg}")
            send_alert(alert_msg)
            
            if AUTO_SWITCH:
                if switch_model(next_model['id']):
                    success_msg = f"✅ 已成功切换到 {next_model['name']}"
                    print(f"[{datetime.now()}] {success_msg}")
                    send_alert(success_msg)
                else:
                    fail_msg = f"❌ 切换模型失败"
                    print(f"[{datetime.now()}] {fail_msg}")
                    send_alert(fail_msg)
        else:
            alert_msg = f"⚠️ **模型告警**\n\n所有模型都已用尽！请检查配置。"
            print(f"[{datetime.now()}] {alert_msg}")
            send_alert(alert_msg)
    else:
        print(f"[{datetime.now()}] ✅ 模型状态正常，无需切换")

if __name__ == '__main__':
    main()
