# Test APIs with REAL keys

# MiniMax
$headers1 = @{
    "Authorization" = "Bearer sk-cp-uVcCjzztBZN3Lv62aS8v_5_uiaqUe6z6wVbCyba8A1vxoVq2_ERO4AaLG28agBl1leGiSyT3-hEswpqaaTTl31cPpjkz_k6UocwSYzgcf2enCARonZMSRGc"
    "Content-Type" = "application/json"
}

$body1 = @{
    "model" = "MiniMax-M2.1"
    "messages" = @(@{"role" = "user"; "content" = "Hi"})
    "max_tokens" = 10
} | ConvertTo-Json

Write-Host "[MiniMax API - REAL KEY]" -ForegroundColor Yellow
try {
    $r = Invoke-RestMethod -Uri "https://api.minimaxi.com/v1/chat/completions" -Method Post -Headers $headers1 -Body $body1 -ContentType "application/json" -TimeoutSec 15
    Write-Host "Status: OK" -ForegroundColor Green
    Write-Host "Response:" $r.choices[0].message.content
} catch {
    $status = $_.Exception.Response.StatusCode.Value__
    Write-Host "Status: FAILED ($status)" -ForegroundColor Red
}

Write-Host ""

# Kimi
$headers2 = @{
    "Authorization" = "Bearer sk-kimi-swd6Pb7CWWUoAuAT89eWkeaq5tPsQPwgd4cxZZ9M9necMmwSbLriPziOOmddMhBU"
    "Content-Type" = "application/json"
}

$body2 = @{
    "model" = "k2.5"
    "messages" = @(@{"role" = "user"; "content" = "Hi"})
    "max_tokens" = 10
} | ConvertTo-Json

Write-Host "[Kimi API - REAL KEY]" -ForegroundColor Yellow
try {
    $r2 = Invoke-RestMethod -Uri "https://api.moonshot.ai/v1/chat/completions" -Method Post -Headers $headers2 -Body $body2 -ContentType "application/json" -TimeoutSec 15
    Write-Host "Status: OK" -ForegroundColor Green
} catch {
    $status = $_.Exception.Response.StatusCode.Value__
    Write-Host "Status: FAILED ($status)" -ForegroundColor Red
    Write-Host "Error:" $_.Exception.Message
}
