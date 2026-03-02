# Test MiniMax API with correct token
$headers = @{
    "Authorization" = "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkpvaG4gRG9lIiwiaWF0IjoxNTE2MjM5MDIyfQ.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c"
    "Content-Type" = "application/json"
}

$body = @{
    "model" = "MiniMax-M2.1"
    "messages" = @(@{"role" = "user"; "content" = "Hi"})
    "max_tokens" = 10
} | ConvertTo-Json

Write-Host "[MiniMax API Test]" -ForegroundColor Yellow
try {
    $r = Invoke-RestMethod -Uri "https://api.minimaxi.com/v1/chat/completions" -Method Post -Headers $headers -Body $body -ContentType "application/json" -TimeoutSec 15
    Write-Host "Status: OK" -ForegroundColor Green
    Write-Host "Response:" $r.choices[0].message.content
} catch {
    $status = $_.Exception.Response.StatusCode.Value__
    Write-Host "Status: FAILED ($status)" -ForegroundColor Red
    Write-Host "Error:" $_.Exception.Message
}

Write-Host ""
Write-Host "[Tavily API Test]" -ForegroundColor Yellow
$body2 = @{
    "api_key" = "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"
    "query" = "stock market"
    "search_depth" = "basic"
} | ConvertTo-Json

try {
    $r2 = Invoke-RestMethod -Uri "https://api.tavily.com/search" -Method Post -Body $body2 -ContentType "application/json" -TimeoutSec 15
    Write-Host "Status: OK" -ForegroundColor Green
    Write-Host "Results:" $r2.results.Count
} catch {
    Write-Host "Status: FAILED" -ForegroundColor Red
    Write-Host "Error:" $_.Exception.Message
}
