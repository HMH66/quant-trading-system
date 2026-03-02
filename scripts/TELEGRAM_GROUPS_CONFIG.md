# Telegram 群组配置指南

## 🎯 目标

配置多个 Telegram 群组，每个群组对应不同的定时任务报告：

| 群组名称 | 群组 ID | 定时任务 | 报告内容 |
|----------|----------|----------|----------|
| 投资报告群 | @investment_reports | daily-stock-report | 每日持仓分析 |
| 热点资讯群 | @hot_topics | daily-hot-topics | 时事热点推送 |
| 问题反馈群 | @debug_logs | daily-problem-review | 系统问题回顾 |

---

## 📱 第一步：创建 Telegram 群组

### 方式一：通过手机端

1. **打开 Telegram**
2. 点击右上角 **"+"** → **"新建群组"**
3. 输入群组名称（如："投资报告群"）
4. 添加 Bot 为群组成员

### 方式二：通过桌面端

1. **打开 Telegram Desktop**
2. 点击左上角 **"三横线"** → **"新建群组"**
3. 输入群组名称
4. 搜索并添加 Bot

---

## 🤖 第二步：添加 Bot 到群组

### 创建专门的报告 Bot（推荐）

**步骤 1：创建新 Bot**

1. 打开 Telegram，搜索 **@BotFather**
2. 发送 `/newbot`
3. 输入 Bot 名称：如 `OpenClaw Reports`
4. 输入用户名：如 `openclaw_reports_bot`
5. **保存好 API Token**

**步骤 2：配置 Bot**

```
/setprivacy disable   # 允许读取所有消息
/setcommands         # 设置命令列表
```

**步骤 3：添加 Bot 到群组**

1. 打开群组
2. 点击群组名称 → **"添加成员"**
3. 搜索您的 Bot
4. 添加为管理员

---

## 🔑 第三步：获取群组 ID

### 方法一：通过 Bot 拉取

**方式 1：发送消息给 Bot**

1. 在群组中 @您的 Bot
2. Bot 会收到消息
3. 访问：`https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getUpdates`
4. 找到 `chat.id`（群组 ID，通常是负数）

**方式 2：使用 @userinfobot**

1. 在群组中添加 **@userinfobot**
2. 发送任意消息
3. Bot 会回复群组信息，包含 ID

**方式 3：通过群组链接**

```
t.me/c/1234567890   # 1234567890 就是群组 ID
```

---

## ⚙️ 第四步：配置 OpenClaw

### 配置文件结构

编辑 `~/.openclaw/openclaw.json`：

```json
{
  "telegram": {
    "default_account": "default",
    "accounts": {
      "default": {
        "bot_token": "YOUR_BOT_TOKEN",
        "allowed_chats": [
          {
            "id": -1001234567890,
            "name": "投资报告群",
            "type": "group"
          },
          {
            "id": -1009876543210,
            "name": "热点资讯群",
            "type": "group"
          }
        ]
      }
    }
  }
}
```

---

## 📋 第五步：配置定时任务

### 方式一：通过 CLI 创建

```bash
# 创建发送到特定群组的定时任务
openclaw cron add \
  --name "daily-stock-report" \
  --schedule "0 9 * * 1-5" \
  --model "minimax/MiniMax-M2.1" \
  --delivery "telegram" \
  --chat-id "-1001234567890"
```

### 方式二：手动配置 Cron

```bash
# 编辑 crontab
crontab -e

# 添加以下内容：

# 每日 09:00 - 持仓报告（发送到投资报告群）
0 9 * * 1-5 cd ~/.openclaw && openclaw cron run --name "daily-stock-report" --chat-id "-1001234567890" >> ~/.openclaw/logs/stock_report.log 2>&1

# 每日 10:00 - 热点推送（发送到热点资讯群）
0 10 * * * cd ~/.openclaw && openclaw cron run --name "daily-hot-topics" --chat-id "-1009876543210" >> ~/.openclaw/logs/hot_topics.log 2>&1

# 每日 23:00 - 问题回顾（发送到调试日志群）
0 23 * * * cd ~/.openclaw && openclaw cron run --name "daily-problem-review-and-fix" --chat-id "-1005555555555" >> ~/.openclaw/logs/problem_review.log 2>&1
```

---

## 📊 群组配置模板

### 配置文件示例

**~/.openclaw/telegram_groups.json**：

```json
{
  "version": "1.0",
  "updated": "2026-02-17",
  "accounts": {
    "default": {
      "bot_token": "123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11",
      "groups": [
        {
          "id": -1001234567890,
          "name": "投资报告群",
          "description": "接收每日持仓分析和选股推荐",
          "tasks": ["daily-stock-report", "daily-afternoon-trading-guide"],
          "chat_id": "-1001234567890"
        },
        {
          "id": -1009876543210,
          "name": "热点资讯群",
          "description": "接收时事热点和财经新闻",
          "tasks": ["daily-hot-topics"],
          "chat_id": "-1009876543210"
        },
        {
          "id": -1005555555555,
          "name": "系统监控群",
          "description": "接收系统问题和调试日志",
          "tasks": ["daily-problem-review-and-fix", "tavily-usage-monitor"],
          "chat_id": "-1005555555555"
        }
      ]
    }
  }
}
```

---

## 🔧 高级配置

### 多 Bot 配置

```json
{
  "telegram": {
    "accounts": {
      "investment_bot": {
        "bot_token": "BOT_TOKEN_1",
        "groups": [
          {
            "id": -1001234567890,
            "name": "投资报告群"
          }
        ]
      },
      "news_bot": {
        "bot_token": "BOT_TOKEN_2",
        "groups": [
          {
            "id": -1009876543210,
            "name": "热点资讯群"
          }
        ]
      }
    }
  }
}
```

---

## 📝 常用群组操作

### 查看所有群组

```bash
# 列出所有可用的群组
openclaw telegram list-groups
```

### 测试群组发送

```bash
# 发送测试消息到指定群组
openclaw telegram send -c "-1001234567890" -m "测试消息"
```

### 查看群组消息

```bash
# 获取群组最新消息
openclaw telegram get-updates -c "-1001234567890"
```

---

## ⚠️ 注意事项

1. **群组 ID 格式**：必须是负数，如 `-1001234567890`
2. **Bot 权限**：Bot 需要是群组管理员才能发送消息
3. **隐私设置**：确保 Bot 的隐私模式已禁用
4. **API 限制**：Telegram 有发送频率限制

---

## 🛠️ 故障排查

### Bot 无法发送消息

```bash
# 检查 Bot Token
curl -s "https://api.telegram.org/bot<YOUR_TOKEN>/getMe"

# 检查群组权限
curl -s "https://api.telegram.org/bot<YOUR_TOKEN>/getChat?chat_id=<GROUP_ID>"
```

### 群组 ID 获取失败

```bash
# 访问此链接（替换 YOUR_TOKEN）
https://api.telegram.org/botYOUR_TOKEN/getUpdates
```

### 消息发送失败

```bash
# 检查 API 响应
curl -X POST "https://api.telegram.org/bot<YOUR_TOKEN>/sendMessage" \
  -d "chat_id=-1001234567890&text=测试"
```

---

## 📋 快速配置清单

- [ ] 创建 Telegram 群组
- [ ] 创建或选择 Bot
- [ ] 获取群组 ID
- [ ] 配置 openclaw.json
- [ ] 测试 Bot 发送
- [ ] 配置定时任务
- [ ] 验证报告发送

---

## 📞 获取帮助

```bash
# 查看 Telegram 配置帮助
openclaw telegram --help

# 查看群组管理帮助
openclaw telegram groups --help
```

---

**版本**: 1.0  
**最后更新**: 2026-02-17
