# ============================================================
# BeeServer - Ferma i processi locali
# ============================================================
Write-Host "Fermo i processi BeeServer..." -ForegroundColor Yellow

$killed = 0
foreach ($port in @(9099, 8080, 8000, 2112)) {
    $pids = netstat -ano | Select-String ":$port\s" | ForEach-Object {
        ($_.ToString().Trim() -split '\s+')[-1]
    } | Where-Object { $_ -match '^\d+$' -and $_ -ne '0' } | Sort-Object -Unique
    foreach ($procId in $pids) {
        taskkill /F /PID $procId 2>&1 | Out-Null
        Write-Host "  Kill PID $procId (porta $port)" -ForegroundColor Gray
        $killed++
    }
}
Write-Host "Processi terminati: $killed" -ForegroundColor Green
