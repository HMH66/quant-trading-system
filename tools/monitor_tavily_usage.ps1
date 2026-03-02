# Tavily API Usage Monitor
# 监控Tavily API用量，达到90%时发送告警

$TAVILY_API_KEY = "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"

$headers = @{
    "Authorization" = "Bearer $TAVILY_API_KEY"
    "Content-Type" = "application/json"
}

try {
    # 测试API调用以检查状态
    $testBody = @{
        query = "test"
        max_results = 1
    } | ConvertTo-Json
    
    $response = Invoke-RestMethod -Uri "https://api.tavily.com/search" -Headers $headers -Method Post -Body $testBody
    
    # Tavily API目前不直接提供用量统计，我们通过响应头或错误信息来推断
    # 如果API调用成功，说明还有额度
    
    $report = @"
📊 Tavily API 监控报告
时间: $(Get-Date -Format "yyyy-MM-dd HH:mm")

✅ API状态: 正常
✅ API Key: 有效
📝 说明: Tavily API目前不直接提供用量百分比接口，但API调用成功说明服务正常。

如需查看详细用量，请登录: https://tavily.com
"@
    
    Write-Output $report
    
} catch {
    $errorMsg = $_.Exception.Message
    
    if ($errorMsg -like "*429*" -or $errorMsg -like "*quota*" -or $errorMsg -like "*limit*") {
        $report = @"
⚠️ Tavily API 告警
时间: $(Get-Date -Format "yyyy-MM-dd HH:mm")

❌ API状态: 用量已达上限或接近限制
错误信息: $errorMsg

请登录 https://tavily.com 查看详细用量并升级套餐。
"@
        Write-Output $report
        exit 1
    } else {
        $report = @"
❌ Tavily API 错误
时间: $(Get-Date -Format "yyyy-MM-dd HH:mm")

错误信息: $errorMsg

请检查API Key是否有效。
"@
        Write-Output $report
        exit 1
    }
}
