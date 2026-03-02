# Gateway Health Monitor Script (PowerShell Version)
# Checks if OpenClaw Gateway is running and restarts if necessary

Write-Output "[$(Get-Date)] Checking Gateway status..."

try {
    # Try to get gateway status
    $result = & npx openclaw gateway status 2>$null
    if ($LASTEXITCODE -ne 0) {
        Write-Output "Gateway appears to be down. Attempting restart..."
        
        # Stop gateway (in case it's in a hung state)
        Write-Output "Stopping gateway..."
        & npx openclaw gateway stop 2>$null
        
        # Wait 2 seconds
        Start-Sleep -Seconds 2
        
        # Start gateway
        Write-Output "Starting gateway..."
        & npx openclaw gateway start 2>$null
        
        # Log the restart event
        $logEntry = "[$(Get-Date)] Gateway was down and has been restarted."
        Add-Content -Path "gateway_restart_log.txt" -Value $logEntry
        
        Write-Output "Gateway restart completed."
    } else {
        Write-Output "Gateway is running normally."
    }
} catch {
    Write-Output "Error occurred while checking gateway status: $_"
}