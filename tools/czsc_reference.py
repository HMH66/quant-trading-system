#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
czsc 参考工具 - 用于验证手工缠论分析结果
"""

import subprocess
import json

def analyze_stock(stock_code):
    """
    使用 czsc 分析股票，返回缠论分析结果
    """
    try:
        # 调用 czsc 分析
        cmd = [
            'python', '-c',
            '''
import czsc
from czsc import analyze

# 示例：分析股票
result = analyze("''' + stock_code + '''")
print(json.dumps(result, ensure_ascii=False))
'''
        ]
        
        output = subprocess.run(cmd, capture_output=True, text=True)
        
        if output.returncode == 0:
            return json.loads(output.stdout)
        else:
            return None
            
    except Exception as e:
        print(f"czsc分析失败: {e}")
        return None

def compare_analysis(manual_analysis, czsc_result):
    """
    对比手工分析和czsc分析结果
    """
    comparison = {
        "一致点": [],
        "差异点": [],
        "验证结论": ""
    }
    
    # 对比分型识别
    if manual_analysis.get("分型") == czsc_result.get("分型"):
        comparison["一致点"].append("分型识别一致")
    else:
        comparison["差异点"].append(f"分型识别差异: 手工={manual_analysis.get('分型')}, czsc={czsc_result.get('分型')}")
    
    # 对比笔的方向
    if manual_analysis.get("笔方向") == czsc_result.get("笔方向"):
        comparison["一致点"].append("笔方向一致")
    else:
        comparison["差异点"].append(f"笔方向差异: 手工={manual_analysis.get('笔方向')}, czsc={czsc_result.get('笔方向')}")
    
    # 生成验证结论
    if len(comparison["差异点"]) == 0:
        comparison["验证结论"] = "✅ 完全一致"
    elif len(comparison["差异点"]) <= 2:
        comparison["验证结论"] = "⚠️ 基本一致"
    else:
        comparison["验证结论"] = "❌ 存在差异"
    
    return comparison

if __name__ == "__main__":
    print("czsc 参考工具已就绪")
    print("用法: python czsc_reference.py")
