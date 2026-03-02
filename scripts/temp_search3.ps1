$body = @{
    query = "US Federal Reserve interest rate monetary policy February 2026"
    max_results = 5
    search_depth = "basic"
    time_range = "day"
} | ConvertTo-Json

$response = Invoke-RestMethod -Uri "https://api.tavily.com/search" -Method Post -Header @{
    Authorization = "Bearer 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"
    "Content-Type" = "application/json"
} -Body $body

$response | ConvertTo-Json -Depth 10
