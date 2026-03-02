# Test Kimi API
$headers = @{
    "Content-Type" = "application/json"
}

$body = @{
    "query" = "test"
} | ConvertTo-Json

Write-Host "[Kimi API (kimi-coding) Test]" -ForegroundColor Yellow
try {
    # Kimi uses OAuth, test with the token endpoint
    $r = Invoke-RestMethod -Uri "https://kimi.moonshot.cn/api/auth/token-status" -Method Get -Headers $headers -TimeoutSec 15
    Write-Host "Status: OK" -ForegroundColor Green
} catch {
    # Try alternative endpoint
    try {
        $r2 = Invoke-RestMethod -Uri "https://api.moonshot.ai/v1/chat/completions" -Method Post -Headers $headers -Body $body -ContentType "application/json" -TimeoutSec 15
        Write-Host "Status: OK (alternative)" -ForegroundColor Green
    } catch {
        Write-Host "Status: FAILED" -ForegroundColor Red
        Write-Host "Error:" $_.Exception.Message
    }
}
