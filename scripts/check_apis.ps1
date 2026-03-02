# API Status Check Script

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "API Status Check - $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

$results = @()

# 1. Telegram API
Write-Host "[1] Testing Telegram API..." -ForegroundColor Yellow
try {
    $r = Invoke-RestMethod -Uri "https://api.telegram.org/bot8233014199:AAGBweym3TxtBG-N1KGehyRXb3AdPqo_9Yg/getMe" -TimeoutSec 10
    if ($r.ok) {
        Write-Host "   ✅ Telegram: OK (Bot: $($r.result.username))" -ForegroundColor Green
        $results += @{name="Telegram"; status="OK"}
    }
} catch {
    Write-Host "   ❌ Telegram: FAILED - $($_.Exception.Message)" -ForegroundColor Red
    $results += @{name="Telegram"; status="FAILED"}
}

# 2. Tavily Search API
Write-Host "[2] Testing Tavily Search API..." -ForegroundColor Yellow
try {
    $body = @{
        api_key = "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"
        query = "test"
        search_depth = "basic"
    } | ConvertTo-Json
    $r = Invoke-RestMethod -Uri "https://api.tavily.com/search" -Method Post -Body $body -ContentType "application/json" -TimeoutSec 15
    if ($r.answer) {
        Write-Host "   ✅ Tavily: OK" -ForegroundColor Green
        $results += @{name="Tavily"; status="OK"}
    }
} catch {
    Write-Host "   ❌ Tavily: FAILED - $($_.Exception.Message)" -ForegroundColor Red
    $results += @{name="Tavily"; status="FAILED"}
}

# 3. MiniMax API (test with simple request)
Write-Host "[3] Testing MiniMax API..." -ForegroundColor Yellow
$minimax_key = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9"
try {
    $headers = @{
        "Authorization" = "Bearer $minimax_key"
        "Content-Type" = "application/json"
    }
    $body = @{
        model = "MiniMax-M2.1"
        messages = @(@{role = "user"; content = "Hi"})
        max_tokens = 10
    } | ConvertTo-Json
    $r = Invoke-RestMethod -Uri "https://api.minimaxi.com/v1/chat/completions" -Method Post -Headers $headers -Body $body -ContentType "application/json" -TimeoutSec 15
    if ($r.choices) {
        Write-Host "   ✅ MiniMax: OK" -ForegroundColor Green
        $results += @{name="MiniMax"; status="OK"}
    }
} catch {
    Write-Host "   ❌ MiniMax: FAILED - $($_.Exception.Message)" -ForegroundColor Red
    $results += @{name="MiniMax"; status="FAILED"}
}

# 4. Kimi API (kimi-coding)
Write-Host "[4] Testing Kimi API (kimi-coding)..." -ForegroundColor Yellow
try {
    $headers = @{
        "Authorization" = "Bearer test"
        "Content-Type" = "application/json"
    }
    $body = @{query = "test"} | ConvertTo-Json
    $r = Invoke-RestMethod -Uri "https://kimi.moonshot.cn/api/auth/token" -Method Post -Headers $headers -Body $body -ContentType "application/json" -TimeoutSec 15 -ErrorAction Stop
    Write-Host "   ✅ Kimi: OK" -ForegroundColor Green
    $results += @{name="Kimi"; status="OK"}
} catch {
    Write-Host "   ❌ Kimi: FAILED - $($_.Exception.Message)" -ForegroundColor Red
    $results += @{name="Kimi"; status="FAILED"}
}

# Summary
Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Summary:" -ForegroundColor Cyan
$ok_count = ($results | Where-Object {$_.status -eq "OK"}).Count
$fail_count = ($results | Where-Object {$_.status -eq "FAILED"}).Count
Write-Host "   OK: $ok_count | Failed: $fail_count" -ForegroundColor $(if ($fail_count -eq 0) { "Green" } else { "Red" })
Write-Host "========================================" -ForegroundColor Cyan
