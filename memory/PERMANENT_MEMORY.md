# 永久长期记忆体配置
# Permanent Long-term Memory System

## 系统架构

### 1. 记忆数据库
- 类型: SQLite数据库
- 位置: `~/.openclaw/memory/memory.db`
- 自动增量更新: 每小时同步

### 2. 记忆分类

#### A. 对话历史
- 所有对话记录
- 时间戳
- 上下文关系

#### B. 用户偏好
- 语言偏好 (中文)
- 称呼方式 (老大)
- 交易偏好 (A股、缠论)
- 模型偏好 (MiniMax优先)

#### C. 使用习惯
- 常用指令模式
- 工作时间规律
- 显示器控制习惯
- 任务调度偏好

#### D. 需求记录
- 股票持仓信息
- 分析风格偏好
- 报告格式要求
- 定时任务需求

#### E. 性格特点
- 沟通风格偏好
- 风险偏好
- 决策模式

#### F. 常用指令
- 关闭显示器命令
- 模型查询命令
- 状态报告命令

### 3. 核心功能

#### 记忆记录
```python
def record_memory(category, content, importance=5):
    """
    记录新记忆
    - category: 记忆类别
    - content: 记忆内容
    - importance: 重要程度 (1-10)
    """
```

#### 记忆检索
```python
def retrieve_memory(query, category=None):
    """
    检索相关记忆
    - query: 搜索关键词
    - category: 可选限定类别
    """
```

#### 增量学习
```python
def incremental_learning():
    """
    增量学习
    - 分析新对话
    - 更新记忆权重
    - 优化检索效率
    """
```

### 4. 使用方法

#### 自动记录
系统会自动记录：
- 新的对话内容
- 用户偏好变化
- 使用习惯模式
- 重要决策

#### 手动触发
```bash
# 记录特定记忆
python memory_cli.py add --category "preference" --content "用户喜欢简洁的报告"

# 检索记忆
python memory_cli.py search "显示器"

# 查看所有记忆
python memory_cli.py list
```

### 5. 隐私保护

✅ 数据本地存储
✅ 仅限本机访问
✅ 可随时导出/备份
✅ 可手动删除

## 启动方式

系统已配置为：
- ✅ 自动增量学习
- ✅ 永久保存
- ✅ 永不丢失
