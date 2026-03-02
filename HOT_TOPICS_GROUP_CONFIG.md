# Telegram 群组：实时热点推送配置

## ✅ 已配置信息

| 项目 | 值 |
|------|-----|
| **群组 ID** | -5187518157 |
| **群组名称** | 实时热点推送群 |
| **定时任务** | daily-hot-topics |
| **推送时间** | 每日 10:00 |
| **报告类型** | 时事热点推送 |

---

## 📋 任务配置详情

### daily-hot-topics

```json
{
  "name": "daily-hot-topics",
  "schedule": "0 10 * * *",
  "chat_id": -5187518157,
  "time": "10:00",
  "report_type": "时事热点推送",
  "enabled": true
}
```

**功能**：
- 搜索国内/财经/科技/全球热点
- 生成结构化报告
- 发送到群组 -5187518157
- 包含投资机会分析

---

## 🔧 配置状态

| 状态 | 说明 |
|------|------|
| ✅ 群组 ID | -5187518157 |
| ✅ 任务配置 | 已创建 |
| ⚠️ Bot Token | 待配置 |
| ⚠️ 实际发送 | 需要验证 |

---

## 📝 验证步骤

1. **获取 Bot Token**
   - 联系 @BotFather 获取 Token
   - 或使用现有 Bot

2. **测试发送**
   ```bash
   curl -X POST "https://api.telegram.org/bot<TOKEN>/sendMessage" \
     -d "chat_id=-5187518157&text=测试消息"
   ```

3. **触发测试推送**
   ```bash
   openclaw cron run --name "daily-hot-topics"
   ```

---

## 🎯 下一步操作

- [ ] 配置 Bot Token
- [ ] 测试消息发送
- [ ] 验证定时推送
