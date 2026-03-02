$headers = @{
    'Authorization' = 'Bearer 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'
    'Content-Type' = 'application/json'
}

$body = @{
    query = 'GitHub trending AI agent Python automation tools 2026'
    max_results = 10
    search_depth = 'advanced'
    include_domains = @('github.com')
    time_range = 'month'
} | ConvertTo-Json

$result = Invoke-RestMethod -Uri 'https://api.tavily.com/search' -Method Post -Headers $headers -Body $body
$result | ConvertTo-Json -Depth 10
