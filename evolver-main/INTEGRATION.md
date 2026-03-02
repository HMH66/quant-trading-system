# EvoMap 自我进化集成

## 功能
- 分析 OpenClaw 运行日志
- 识别问题模式
- 生成修复建议
- 发送报告给用户

## 使用方法

```bash
# 1. 进入目录
cd C:\Users\86139\.openclaw\workspace\evolver-main

# 2. 设置日志路径
$env:SESSION_LOGS_PATH = "C:\Users\86139\.openclaw\agents\main\sessions"

# 3. 运行分析
node index.js run
```

## 定时任务
- 每天 23:30 执行
- 分析当日日志
- 生成报告发送到 Telegram
