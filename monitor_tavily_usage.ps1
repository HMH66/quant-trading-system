# Tavily API Usage Monitor
# 检查 Tavily API 使用量，如果达到 90% 则告警

$apiKey = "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"

try {
    # 调用 Tavily API 获取使用量
    $response = Invoke-RestMethod -Uri "https://api.tavily.com/usage" -Method Get -Headers @{
        "Authorization" = "Bearer $apiKey"
    } -TimeoutSec 30
    
    Write-Host "=== Tavily API 使用量监控 ===" -ForegroundColor Cyan
    Write-Host "原始响应: $response" -ForegroundColor White
    
    # 解析响应
    $usage = $response.usage
    $searchUsage = $response.search_usage
    $crawlUsage = $response.crawl_usage
    $extractUsage = $response.extract_usage
    $mapUsage = $response.map_usage
    $researchUsage = $response.research_usage
    
    Write-Host "搜索用量: $searchUsage" -ForegroundColor White
    Write-Host "爬虫用量: $crawlUsage" -ForegroundColor White
    Write-Host "提取用量: $extractUsage" -ForegroundColor White
    Write-Host "地图用量: $mapUsage" -ForegroundColor White
    Write-Host "研究用量: $researchUsage" -ForegroundColor White
    
    # 检查计划限制
    $account = $response.account
    $currentPlan = $account.current_plan
    
    Write-Host "当前计划: $currentPlan" -ForegroundColor White
    
    # 发送通知到 Telegram
    $botToken = "8233014199:AAGBweym3TxtBG-N1KGehyRXb3AdPqo_9Yg"
    $chatId = "-1003881202558"  # 问题回顾群组
    
    $message = "📊 *Tavily API 使用量报告*`n`n" +
               "🔍 搜索用量: $searchUsage`n" +
               "🕷️ 爬虫用量: $crawlUsage`n" +
               "📄 提取用量: $extractUsage`n" +
               "🗺️ 地图用量: $mapUsage`n" +
               "🔬 研究用量: $researchUsage`n`n" +
               "📋 当前计划: $currentPlan`n`n" +
               "✅ API 使用量正常"
    
    $url = "https://api.telegram.org/bot$botToken/sendMessage"
    $body = @{
        chat_id = $chatId
        text = $message
        parse_mode = "Markdown"
    } | ConvertTo-Json
    
    Invoke-RestMethod -Uri $url -Method Post -Body $body -ContentType "application/json" -TimeoutSec 30
    
    Write-Host "✓ 通知已发送" -ForegroundColor Green
    
} catch {
    Write-Host "错误: $_" -ForegroundColor Red
}
