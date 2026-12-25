# ============================================================
# BeeServer - Service Status
# ============================================================
Write-Host ""
Write-Host "=== BeeServer - Status ===" -ForegroundColor Cyan
Write-Host ""

Write-Host "[PowerShell Jobs]" -ForegroundColor Yellow
Get-Job -Name 'BeeServer-*' -ErrorAction SilentlyContinue | Format-Table Name, State, HasMoreData -AutoSize

Write-Host "[Listening Ports]" -ForegroundColor Yellow
foreach ($port in @(9099, 8080, 8000, 2112)) {
    $line = netstat -ano | Select-String ":$port\s" | Select-Object -First 1
    if ($line) {
        Write-Host "  $port -> $($line.ToString().Trim())" -ForegroundColor Green
    } else {
        Write-Host "  $port -> NOT LISTENING" -ForegroundColor Red
    }
}

Write-Host ""
Write-Host "[Health check]" -ForegroundColor Yellow
try {
    $h = (Invoke-WebRequest -Uri 'http://127.0.0.1:9099/health' -UseBasicParsing -TimeoutSec 5).Content
    Write-Host "  LLM proxy: $h" -ForegroundColor Green
} catch {
    Write-Host "  LLM proxy: DOWN" -ForegroundColor Red
}
try {
    $r = Invoke-WebRequest -Uri 'http://127.0.0.1:8080/' -UseBasicParsing -TimeoutSec 5
    Write-Host "  HTTP maze: OK ($($r.StatusCode))" -ForegroundColor Green
} catch {
    Write-Host "  HTTP maze: DOWN" -ForegroundColor Red
}
Write-Host ""
