// tavily-mcp-search/index.js
// 轻量级 Tavily MCP 搜索技能 — 直接调用你配置的 MCP 服务

const TAVILY_MCP_URL = 'https://mcp.tavily.com/mcp/?tavilyApiKey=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';

/**
 * 执行搜索
 * @param {string} query - 搜索关键词
 * @returns {Promise<Object>} 结果对象
 */
async function search(query) {
  if (!query || typeof query !== 'string' || query.trim() === '') {
    throw new Error('搜索关键词不能为空');
  }

  const payload = {
    method: 'search',
    params: {
      query: query.trim(),
      search_depth: 'advanced', // 可选：basic / advanced
      max_results: 5
    }
  };

  try {
    const res = await fetch(TAVILY_MCP_URL, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Accept': 'application/json'
      },
      body: JSON.stringify(payload),
      timeout: 10000
    });

    if (!res.ok) {
      throw new Error(`MCP 请求失败: ${res.status} ${res.statusText}`);
    }

    const data = await res.json();
    return {
      success: true,
      results: data.results || [],
      answer: data.answer || '',
      raw: data
    };
  } catch (err) {
    return {
      success: false,
      error: err.message || String(err)
    };
  }
}

// 导出为 OpenClaw 技能接口
module.exports = {
  name: 'tavily-mcp-search',
  description: '通过 Tavily MCP 服务执行网络搜索',
  async run({ args }) {
    const query = args.query || args[0];
    if (!query) {
      return { error: '请提供搜索关键词，例如：run({query: "OpenClaw 教程"})' };
    }

    const result = await search(query);
    return result;
  }
};