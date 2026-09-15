# ============================================================
# BeeServer - Avvia solo il proxy LLM in foreground
# ============================================================
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

Write-Host "Avvio BeeServer LLM Proxy su porta 9099..." -ForegroundColor Cyan
python llm/pi_provider.py
