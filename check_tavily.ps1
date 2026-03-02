$r = Invoke-RestMethod -Uri "https://api.tavily.com/usage" -Method Get -Headers @{"Authorization" = "Bearer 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"}
$r | ConvertTo-Json -Depth 5
