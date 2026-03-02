# OpenClaw 迁移脚本使用说明

## 📋 概述

`migrate_openclaw.sh` 是一个用于将 OpenClaw 从 Windows 迁移到 Mac Mini（或任何其他平台）的一键迁移脚本。

## 🚀 快速开始

### 方式一：完整迁移流程

```bash
# 1. 在当前机器（Windows）上执行
cd ~/.openclaw/workspace/scripts
chmod +x migrate_openclaw.sh
./migrate_openclaw.sh
```

### 方式二：分步执行

```bash
# 步骤1: 仅创建备份
./migrate_openclaw.sh --backup-only

# 步骤2: 在目标机器上恢复
# 传输备份文件到目标机器后执行
./migrate_openclaw.sh --restore-only

# 步骤3: 验证迁移结果
./migrate_openclaw.sh --verify-only
```

## 📖 详细用法

```bash
./migrate_openclaw.sh [选项]

选项:
    --backup-only     仅创建备份，不传输
    --restore-only    仅恢复数据
    --verify-only     仅验证迁移结果
    --help, -h       显示帮助信息
```

## 📁 迁移内容

### ✅ 完整迁移

| 项目 | 说明 | 状态 |
|------|------|------|
| 配置文件 | `openclaw.json` | ✅ 自动 |
| API Keys | `auth-profiles.json` | ✅ 自动 |
| 长期记忆 | `MEMORY.md` | ✅ 自动 |
| 用户信息 | `USER.md` | ✅ 自动 |
| 每日记忆 | `memory/*.md` | ✅ 自动 |
| 自定义工具 | `tools/*` | ✅ 自动 |
| 自定义技能 | `skills/*` | ✅ 自动 |
| 脚本文件 | `scripts/*` | ✅ 自动 |

### ⚠️ 需手动配置

| 项目 | 说明 | 操作 |
|------|------|------|
| OpenClaw 安装 | CLI 工具 | `npm install -g openclaw` |
| 技能安装 | ClawHub 技能 | `clawhub install <skill-name>` |
| 定时任务 | Cron 配置 | 手动添加到 crontab |
| 系统服务 | Gateway 守护进程 | 手动配置 launchd |

## 📊 迁移流程

```
Windows                                    Mac Mini
  │                                           │
  ├─ 检测系统                                    │
  ├─ 检查依赖                                    │
  ├─ 备份数据 ────────────────────────────────►│
  │     • 配置文件                              │
  │     • 记忆文件                              │
  │     • 自定义工具                            │
  │     • 技能配置                              │
  │                                           │
  ├─ 传输备份 ────────────────────────────────►│
  │     • SCP 传输                             │
  │     • 或云盘传输                            │
  │     • 或本地复制                            │
  │                                           │
  │                                    ◄─────┼─ 环境准备
  │                                    │     │   • 安装 Homebrew
  │                                    │     │   • 安装 OpenClaw
  │                                    │     │   • 安装依赖
  │                                    │     │
  │                                    ◄─────┼─ 恢复数据
  │                                    │     │   • 解压备份
  │                                    │     │   • 恢复配置
  │                                    │     │   • 恢复记忆
  │                                    │     │
  │                                    ◄─────┼─ 配置定时任务
  │                                    │     │   • 添加 crontab
  │                                    │     │
  │                                    ◄─────┼─ 验证迁移
  │                                          │   • 检查文件
  │                                          │   • 测试功能
  │                                          │
  ▼                                          ▼
```

## 📝 crontab 配置

迁移完成后，在 Mac Mini 上执行：

```bash
# 编辑 crontab
crontab -e

# 添加以下内容:
```

```cron
# OpenClaw 定时任务

# 每日 00:00 - 午夜学习任务
0 0 * * * cd ~/.openclaw && openclaw cron run --name "daily-midnight-learning" >> ~/.openclaw/logs/midnight.log 2>&1

# 每日 09:00 - 持仓报告（A股日）
0 9 * * 1-5 cd ~/.openclaw && openclaw cron run --name "daily-stock-report" >> ~/.openclaw/logs/stock_report.log 2>&1

# 每日 10:00 - 热点推送
0 10 * * * cd ~/.openclaw && openclaw cron run --name "daily-hot-topics" >> ~/.openclaw/logs/hot_topics.log 2>&1

# 每日 14:00 - 午后指南（A股日）
0 14 * * 1-5 cd ~/.openclaw && openclaw cron run --name "daily-afternoon-trading-guide" >> ~/.openclaw/logs/trading_guide.log 2>&1

# 每日 23:00 - 问题回顾
0 23 * * * cd ~/.openclaw && openclaw cron run --name "daily-problem-review-and-fix" >> ~/.openclaw/logs/problem_review.log 2>&1

# 每 5 小时 - 增量学习
0 */5 * * * cd ~/.openclaw && openclaw cron run --name "memory-incremental-learning" >> ~/.openclaw/logs/incremental.log 2>&1
```

## 🔧 常见问题

### Q1: SSH 连接失败

```bash
# 检查 SSH 服务是否运行
systemctl status sshd

# 或在 macOS 上:
# 系统设置 → 共享 → 远程登录
```

### Q2: 权限问题

```bash
# 给脚本添加执行权限
chmod +x migrate_openclaw.sh

# 确保目录有写入权限
chmod -R u+w ~/.openclaw
```

### Q3: 传输中断

```bash
# 支持断点续传，使用 rsync:
rsync -avz --progress backup.tar.gz user@macmini:~/
```

### Q4: 回滚

```bash
# 1. 删除当前数据
rm -rf ~/.openclaw/*

# 2. 从备份恢复
tar -xzvf openclaw_backup_YYYYMMDD_HHMMSS.tar.gz -C ~/.openclaw/

# 3. 重启 Gateway
openclaw gateway restart
```

## 📦 技能安装

迁移后需要重新安装技能：

```bash
# 股票相关
clawhub install stock-watcher
clawhub install price-monitor
clawhub install portfolio-watcher
clawhub install technical-analyst

# 金融数据
clawhub install tushare-base
clawhub install finance-news

# 高级工具
clawhub install institutional-flow-tracker
clawhub install trading
clawhub install apex-trading

# 搜索
clawhub install tavily-search
```

## 🔒 安全提示

1. **API Keys**: 备份文件包含敏感信息，请妥善保管
2. **传输安全**: 建议使用 SCP 而非云盘传输
3. **删除备份**: 迁移完成后删除本地备份文件

## 📞 获取帮助

```bash
# 显示帮助信息
./migrate_openclaw.sh --help
```

## 📄 许可证

本脚本由 OpenClaw 用户社区提供。

---

**版本**: 1.0.0  
**最后更新**: 2026-02-17
