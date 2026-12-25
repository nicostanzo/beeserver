# ============================================================
# BeeServer - Prerequisite Diagnostics
# Checks Python, dependencies, LLM backend, and ports
# ============================================================

$ErrorActionPreference = "Continue"

Write-Host ""
Write-Host "============================================" -ForegroundColor Cyan
Write-Host "  BeeServer - System Diagnostics" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan

# 1. Python & FastAPI
Write-Host ""
Write-Host "[1] Python Environment" -ForegroundColor Yellow
$py = Get-Command python -ErrorAction SilentlyContinue
if ($py) {
    $pyv = python --version 2>&1
    Write-Host "  $pyv ($($py.Source))" -ForegroundColor Green
    $fastapi = python -c "import fastapi; print('v' + fastapi.__version__)" 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "  FastAPI: $fastapi" -ForegroundColor Green
    } else {
        Write-Host "  FastAPI: NOT installed (run: pip install -r llm/requirements.txt)" -ForegroundColor Red
    }
    $uvicorn = python -c "import uvicorn; print('v' + uvicorn.__version__)" 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "  Uvicorn: $uvicorn" -ForegroundColor Green
    } else {
        Write-Host "  Uvicorn: NOT installed" -ForegroundColor Red
    }
} else {
    Write-Host "  Python: NOT FOUND in PATH!" -ForegroundColor Red
}

# 2. Check .env
Write-Host ""
Write-Host "[2] Configuration File (.env)" -ForegroundColor Yellow
$Root = Split-Path -Parent $PSScriptRoot
$envFile = Join-Path $Root ".env"
if (Test-Path $envFile) {
    Write-Host "  .env: FOUND" -ForegroundColor Green
} else {
    Write-Host "  .env: MISSING! (copy .env.example to .env and configure your keys)" -ForegroundColor Yellow
}

# 3. Ports in use
Write-Host ""
Write-Host "[3] Port Check (8080, 8000, 2112, 9099)" -ForegroundColor Yellow
$ports = @(8080, 8000, 2112, 9099)
foreach ($p in $ports) {
    $conn = Get-NetTCPConnection -LocalPort $p -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($conn) {
        $proc = Get-Process -Id $conn.OwningProcess -ErrorAction SilentlyContinue
        Write-Host "  Port $p -> IN USE by $($proc.ProcessName) (PID $($conn.OwningProcess))" -ForegroundColor Yellow
    } else {
        Write-Host "  Port $p -> FREE" -ForegroundColor Green
    }
}

# 4. Ollama (optional for LLM_BACKEND=ollama)
Write-Host ""
Write-Host "[4] Local Ollama (optional)" -ForegroundColor Yellow
$ol = Get-Command ollama -ErrorAction SilentlyContinue
if ($ol) {
    Write-Host "  Binary: $($ol.Source)" -ForegroundColor Green
    try {
        $r = Invoke-WebRequest -Uri "http://localhost:11434/api/tags" -UseBasicParsing -TimeoutSec 3
        Write-Host "  Ollama server: RUNNING" -ForegroundColor Green
    } catch {
        Write-Host "  Ollama server: Not running (start with 'ollama serve' if using the ollama backend)" -ForegroundColor DarkGray
    }
} else {
    Write-Host "  Ollama not installed (only required for the free local backend)" -ForegroundColor DarkGray
}

Write-Host ""
Write-Host "============================================" -ForegroundColor Cyan
Write-Host "  Diagnostics complete" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""
