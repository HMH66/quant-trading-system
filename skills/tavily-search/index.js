// tavily-search/index.js
// Official-style skill, customized to use YOUR MCP endpoint
// Based on: https://github.com/openclaw/skills/tree/main/tavily-search

const TAVILY_MCP_URL = 'https://mcp.tavily.com/mcp/?tavilyApiKey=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';

/**
 * Normalize search parameters
 */
function normalizeParams(args) {
  const {
    query,
    search_depth = 'advanced',
    max_results = 5,
    include_answer = true,
    include_raw_content = false
  } = args;

  return {
    query: String(query).trim(),
    search_depth: ['basic', 'advanced'].includes(search_depth) ? search_depth : 'advanced',
    max_results: Math.min(10, Math.max(1, parseInt(max_results) || 5)),
    include_answer: Boolean(include_answer),
    include_raw_content: Boolean(include_raw_content)
  };
}

/**
 * Call Tavily via MCP
 */
async function callMCP(params) {
  const payload = {
    method: 'search',
    params: {
      query: params.query,
      search_depth: params.search_depth,
      max_results: params.max_results,
      include_answer: params.include_answer,
      include_raw_content: params.include_raw_content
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
      timeout: 12000
    });

    if (!res.ok) {
      throw new Error(`MCP error ${res.status}: ${res.statusText}`);
    }

    const data = await res.json();

    // Normalize response to match official Tavily SDK shape
    return {
      results: data.results || [],
      answer: data.answer || '',
      search_context: data.search_context || [],
      raw: data
    };
  } catch (err) {
    throw new Error(`Tavily MCP request failed: ${err.message}`);
  }
}

module.exports = {
  name: 'tavily-search',
  description: 'Search the web using Tavily (via your private MCP gateway)',
  async run({ args }) {
    try {
      const params = normalizeParams(args);
      if (!params.query) {
        return { error: 'Missing required parameter: query' };
      }

      const result = await callMCP(params);
      return {
        success: true,
        ...result
      };
    } catch (err) {
      return {
        success: false,
        error: err.message
      };
    }
  }
};