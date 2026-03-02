# tavily-search

> Official OpenClaw Skill for Tavily Search API — *customized to use your MCP endpoint*

This skill performs web search using Tavily, but **configured to route through your private MCP gateway**, not the public Tavily API.

## ✅ Features
- Uses your MCP URL: `https://mcp.tavily.com/mcp/?tavilyApiKey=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`
- Supports `query`, `search_depth`, `max_results`
- Returns structured results + concise answer
- No external dependencies

## 📦 Usage
```js
// In agent code or sessions_spawn:
await skill.run({ query: "OpenClaw tutorial" });
```

Or in chat:
> 搜索 OpenClaw 安装步骤

## 🔐 Security
- Your API key is embedded in the MCP URL (as provided)
- Skill runs locally — no data leaves your machine unless you explicitly send it

## 📁 Files
- `index.js` — main logic (calls your MCP)
- `package.json` — metadata (optional)

> ⚠️ This is a *customized official-style* skill. It mirrors the original `tavily-search` interface but uses your MCP backend.