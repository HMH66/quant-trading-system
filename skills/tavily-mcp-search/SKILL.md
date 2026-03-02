# tavily-mcp-search

一个通过你配置的 Tavily MCP 服务执行网络搜索的轻量技能

## 使用方式
- 在对话中直接说：“用 tavily-mcp 搜索 XXX”
- 或调用：`sessions_spawn --agent=tavily-mcp-search --task="搜索关键词"`

## 依赖
- 无需额外安装依赖
- 自动读取 `TOOLS.md` 中的 `tavily-mcp` URL（已预填）

## 安全
- 不存储 API Key 明文（URL 中已含 key，仅本地使用）
- 所有请求由 OpenClaw 网关转发，不暴露给外部

> ⚠️ 注意: 此技能仅用于你授权的 Tavily MCP 服务，不可用于其他 endpoint。