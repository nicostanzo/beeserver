# ============================================================
# BeeServer - Stop local processes
# ============================================================
Write-Host "Stopping BeeServer processes..." -ForegroundColor Yellow

$killed = 0
foreach ($port in @(9099, 8080, 8000, 2112)) {
    $pids = netstat -ano | Select-String ":$port\s" | ForEach-Object {
        ($_.ToString().Trim() -split '\s+')[-1]
    } | Where-Object { $_ -match '^\d+$' -and $_ -ne '0' } | Sort-Object -Unique
    foreach ($procId in $pids) {
        taskkill /F /PID $procId 2>&1 | Out-Null
        Write-Host "  Killed PID $procId (port $port)" -ForegroundColor Gray
        $killed++
    }
}
Write-Host "Processes terminated: $killed" -ForegroundColor Green
