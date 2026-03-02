$h = @{
    "Authorization" = "Bearer sk-cp-uVcCjzztBZN3Lv62aS8v_5_uiaqUe6z6wVbCyba8A1vxoVq2_ERO4AaLG28agBl1leGiSyT3-hEswpqaaTTl31cPpjkz_k6UocwSYzgcf2enCARonZMSRGc"
    "Content-Type" = "application/json"
}
$b = @{
    "model" = "MiniMax-M2.1"
    "messages" = @(@{"role" = "user"; "content" = "Hi"})
    "max_tokens" = 10
} | ConvertTo-Json

Write-Host "Testing MiniMax..." -ForegroundColor Yellow
try {
    $r = Invoke-RestMethod -Uri "https://api.minimaxi.com/v1/chat/completions" -Method Post -Headers $h -Body $b -ContentType "application/json" -TimeoutSec 15
    Write-Host "✅ MiniMax: OK" -ForegroundColor Green
    Write-Host "Response:" $r.choices[0].message.content
} catch {
    $status = $_.Exception.Response.StatusCode.Value__
    Write-Host "❌ MiniMax Failed: $status" -ForegroundColor Red
}

Write-Host ""
Write-Host "Testing Kimi..." -ForegroundColor Yellow
$h2 = @{
    "Authorization" = "Bearer sk-kimi-swd6Pb7CWWUoAuAT89eWkeaq5tPsQPwgd4cxZZ9M9necMmwSbLriPziOOmddMhBU"
    "Content-Type" = "application/json"
}
$b2 = @{
    "model" = "k2.5"
    "messages" = @(@{"role" = "user"; "content" = "Hi"})
    "max_tokens" = 10
} | ConvertTo-Json

try {
    $r2 = Invoke-RestMethod -Uri "https://api.moonshot.ai/v1/chat/completions" -Method Post -Headers $h2 -Body $b2 -ContentType "application/json" -TimeoutSec 15
    Write-Host "✅ Kimi: OK" -ForegroundColor Green
} catch {
    $status2 = $_.Exception.Response.StatusCode.Value__
    Write-Host "❌ Kimi Failed: $status2" -ForegroundColor Red
}
