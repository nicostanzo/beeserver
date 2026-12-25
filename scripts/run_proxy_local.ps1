# ============================================================
# BeeServer - Run only the LLM proxy in the foreground
# ============================================================
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

Write-Host "Starting BeeServer LLM Proxy on port 9099..." -ForegroundColor Cyan
python llm/pi_provider.py
