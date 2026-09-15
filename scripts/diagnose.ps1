# ============================================================
# BeeServer - Diagnostica prerequisiti
# Verifica Python, dipendenze, backend LLM e porte
# ============================================================

$ErrorActionPreference = "Continue"

Write-Host ""
Write-Host "============================================" -ForegroundColor Cyan
Write-Host "  BeeServer - Diagnostica di Sistema" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan

# 1. Python & FastAPI
Write-Host ""
Write-Host "[1] Ambiente Python" -ForegroundColor Yellow
$py = Get-Command python -ErrorAction SilentlyContinue
if ($py) {
    $pyv = python --version 2>&1
    Write-Host "  $pyv ($($py.Source))" -ForegroundColor Green
    $fastapi = python -c "import fastapi; print('v' + fastapi.__version__)" 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "  FastAPI: $fastapi" -ForegroundColor Green
    } else {
        Write-Host "  FastAPI: NON installato (esegui: pip install -r llm/requirements.txt)" -ForegroundColor Red
    }
    $uvicorn = python -c "import uvicorn; print('v' + uvicorn.__version__)" 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "  Uvicorn: $uvicorn" -ForegroundColor Green
    } else {
        Write-Host "  Uvicorn: NON installato" -ForegroundColor Red
    }
} else {
    Write-Host "  Python: NON TROVATO nel PATH!" -ForegroundColor Red
}

# 2. Verifica .env
Write-Host ""
Write-Host "[2] File di Configurazione (.env)" -ForegroundColor Yellow
$Root = Split-Path -Parent $PSScriptRoot
$envFile = Join-Path $Root ".env"
if (Test-Path $envFile) {
    Write-Host "  .env: PRESENTE" -ForegroundColor Green
} else {
    Write-Host "  .env: ASSENTE! (copia .env.example come .env e imposta le tue chiavi)" -ForegroundColor Yellow
}

# 3. Porte in uso
Write-Host ""
Write-Host "[3] Controllo Porte (8080, 8000, 2112, 9099)" -ForegroundColor Yellow
$ports = @(8080, 8000, 2112, 9099)
foreach ($p in $ports) {
    $conn = Get-NetTCPConnection -LocalPort $p -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($conn) {
        $proc = Get-Process -Id $conn.OwningProcess -ErrorAction SilentlyContinue
        Write-Host "  Porta $p -> IN USO da $($proc.ProcessName) (PID $($conn.OwningProcess))" -ForegroundColor Yellow
    } else {
        Write-Host "  Porta $p -> LIBERA" -ForegroundColor Green
    }
}

# 4. Ollama (opzionale per LLM_BACKEND=ollama)
Write-Host ""
Write-Host "[4] Ollama locale (opzionale)" -ForegroundColor Yellow
$ol = Get-Command ollama -ErrorAction SilentlyContinue
if ($ol) {
    Write-Host "  Binario: $($ol.Source)" -ForegroundColor Green
    try {
        $r = Invoke-WebRequest -Uri "http://localhost:11434/api/tags" -UseBasicParsing -TimeoutSec 3
        Write-Host "  Server Ollama: ATTIVO" -ForegroundColor Green
    } catch {
        Write-Host "  Server Ollama: Non attivo (avvia con 'ollama serve' se usi backend ollama)" -ForegroundColor DarkGray
    }
} else {
    Write-Host "  Ollama non installato (necessario solo se intendi usare backend locale gratuito)" -ForegroundColor DarkGray
}

Write-Host ""
Write-Host "============================================" -ForegroundColor Cyan
Write-Host "  Diagnostica completata" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""
