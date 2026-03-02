$KIMI_API_KEY = "sk-kimiddMhBU"

$headers = @{
    "Authorization" = "Bearer $KIMI_API_KEY"
    "Content-Type" = "application/json"
}

try {
    # 尝试获取账户信息
    $response = Invoke-RestMethod -Uri "https://api.kimi-coding.com/v1/account" -Headers $headers -Method Get
    
    Write-Output "📊 Kimi API 账户信息"
    Write-Output "===================================="
    Write-Output "账户余额: $($response.balance)"
    Write-Output "已用额度: $($response.usage)"
    Write-Output "剩余额度: $($response.remaining)"
    
} catch {
    Write-Output "❌ 获取账户信息失败: $_"
    Write-Output ""
    Write-Output "请登录 Kimi 官网查看详细用量:"
    Write-Output "https://platform.kimi-coding.com"
}