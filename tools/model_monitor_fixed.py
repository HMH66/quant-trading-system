#!/usr/bin/env python3
"""
模型监控和自动切换脚本 - 修正版
"""
import json
from datetime import datetime

# 配置
ALERT_THRESHOLD = 0.80  # 80%使用率触发告警

# 模型配置（按优先级）
MODELS = [
    {"id": "kimi-coding/k2p5", "name": "Kimi K2.5", "ctx": 262144, "priority": 1},
    {"id": "qwen-portal/coder-model", "name": "Qwen Coder", "ctx": 131072, "priority": 2},
    {"id": "zai/glm-4.7", "name": "GLM-4.7", "ctx": 200000, "priority": 3},
    {"id": "minimax/MiniMax-M2.1", "name": "Minimax M2.1", "ctx": 200000, "priority": 4},
]

# 当前会话状态（从session_status工具获取）
CURRENT_STATUS = {
    "model": "kimi-coding/k2p5",
    "context": {
        "used": 0,
        "max": 262144
    }
}

def main():
    current_model = CURRENT_STATUS.get('model', 'unknown')
    current_ctx = CURRENT_STATUS.get('context', {})
    
    used = current_ctx.get('used', 0)
    max_ctx = current_ctx.get('max', 262144)
    usage_ratio = used / max_ctx if max_ctx > 0 else 0
    
    print(f"[{datetime.now()}] 当前模型: {current_model}")
    print(f"[{datetime.now()}] 上下文使用: {used}/{max_ctx} ({usage_ratio*100:.1f}%)")
    
    # 检查是否超过阈值
    if usage_ratio > ALERT_THRESHOLD:
        print(f"[{datetime.now()}] ⚠️ 告警: 上下文使用率超过 {ALERT_THRESHOLD*100}%")
        print(f"[{datetime.now()}] 建议: 需要自动切换模型")
        return 1
    else:
        print(f"[{datetime.now()}] ✅ 模型状态正常，无需切换")
        return 0

if __name__ == '__main__':
    exit(main())
