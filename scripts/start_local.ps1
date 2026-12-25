# ============================================================
# BeeServer - Local startup (no Docker)
# Uses Start-Process with -WindowStyle Minimized (reliable on Windows)
# ============================================================
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

Write-Host ""
Write-Host "=== BeeServer - Local Startup ===" -ForegroundColor Cyan
Write-Host ""

if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    Write-Host "ERROR: 'python' not found in PATH." -ForegroundColor Red
    exit 1
}

# Create logs directory
New-Item -ItemType Directory -Force -Path "$Root\logs" | Out-Null

Write-Host "Starting LLM proxy..." -ForegroundColor Yellow
$p1 = Start-Process python -ArgumentList 'llm/pi_provider.py' `
    -WorkingDirectory $Root `
    -RedirectStandardOutput "$Root\logs\proxy.out.log" `
    -RedirectStandardError "$Root\logs\proxy.err.log" `
    -WindowStyle Minimized -PassThru
Write-Host "  PID: $($p1.Id)" -ForegroundColor Gray
Start-Sleep -Seconds 6

Write-Host "Starting honeypot..." -ForegroundColor Yellow
$p2 = Start-Process python -ArgumentList 'honeypot/beeserver_local.py' `
    -WorkingDirectory $Root `
    -RedirectStandardOutput "$Root\logs\honeypot.out.log" `
    -RedirectStandardError "$Root\logs\honeypot.err.log" `
    -WindowStyle Minimized -PassThru
Write-Host "  PID: $($p2.Id)" -ForegroundColor Gray
Start-Sleep -Seconds 4

# Verify health
Write-Host ""
Write-Host "=== Health Check ===" -ForegroundColor Yellow
try {
    $h = (Invoke-WebRequest -Uri 'http://127.0.0.1:9099/health' -UseBasicParsing -TimeoutSec 10).Content
    Write-Host "  LLM proxy: OK -> $h" -ForegroundColor Green
} catch {
    Write-Host "  LLM proxy: UNREACHABLE" -ForegroundColor Red
}
try {
    $r = Invoke-WebRequest -Uri 'http://127.0.0.1:8080/admin/' -UseBasicParsing -TimeoutSec 10
    Write-Host "  HTTP maze: OK (status $($r.StatusCode))" -ForegroundColor Green
} catch {
    Write-Host "  HTTP maze: UNREACHABLE" -ForegroundColor Red
}
try {
    $body = '{"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}}'
    $r = Invoke-WebRequest -Uri 'http://127.0.0.1:8000' -Method POST -Body $body -ContentType 'application/json' -UseBasicParsing -TimeoutSec 10
    Write-Host "  MCP tools: OK (status $($r.StatusCode))" -ForegroundColor Green
} catch {
    Write-Host "  MCP tools: UNREACHABLE" -ForegroundColor Red
}

Write-Host ""
Write-Host "=== BeeServer STARTED ===" -ForegroundColor Green
Write-Host "  HTTP maze:  http://localhost:8080" -ForegroundColor Cyan
Write-Host "  MCP tools:  http://localhost:8000" -ForegroundColor Cyan
Write-Host "  Metrics:    http://localhost:2112/metrics" -ForegroundColor Cyan
Write-Host "  LLM proxy:  http://localhost:9099/health" -ForegroundColor Cyan
Write-Host ""
Write-Host "Processes run in minimized windows. To stop them: .\scripts\stop_local.ps1" -ForegroundColor Yellow
Write-Host "Logs: $Root\logs\" -ForegroundColor Yellow
Write-Host ""
