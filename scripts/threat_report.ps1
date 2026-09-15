# ============================================================
# BeeServer - Report Threat Intelligence
# Analizza i log e genera un report degli attacchi rilevati
# ============================================================
param(
    [string]$LogDir = "C:\Users\nicol\BeeServer\logs",
    [switch]$Live
)

$ErrorActionPreference = "Continue"

function Show-Section($title) {
    Write-Host ""
    Write-Host ("=" * 60) -ForegroundColor Cyan
    Write-Host "  $title" -ForegroundColor Cyan
    Write-Host ("=" * 60) -ForegroundColor Cyan
}

function Read-Jsonl($path) {
    if (-not (Test-Path $path)) { return @() }
    $entries = @()
    Get-Content $path -ErrorAction SilentlyContinue | ForEach-Object {
        if ($_.Trim()) {
            try { $entries += ($_ | ConvertFrom-Json) } catch { }
        }
    }
    return $entries
}

Show-Section "BeeServer - Threat Intelligence Report"
Write-Host "Log dir: $LogDir"
Write-Host "Generato: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')"

$attacks = Read-Jsonl (Join-Path $LogDir "attacks.jsonl")
$threats = Read-Jsonl (Join-Path $LogDir "threat_intel.jsonl")
$responses = Read-Jsonl (Join-Path $LogDir "responses.jsonl")

Write-Host ""
Write-Host "Totale richieste:   $($attacks.Count)" -ForegroundColor White
Write-Host "Attacchi rilevati:  $($threats.Count)" -ForegroundColor Yellow
Write-Host "Risposte generate:  $($responses.Count)" -ForegroundColor White

if ($threats.Count -eq 0) {
    Write-Host ""
    Write-Host "Nessun attacco rilevato nei log." -ForegroundColor Green
    exit 0
}

# --- Raggruppa per severita' ---
Show-Section "Attacchi per Severita'"
$threats | Group-Object severity | Sort-Object Name | ForEach-Object {
    $color = switch ($_.Name) {
        "critical" { "Red" }
        "high" { "Magenta" }
        "medium" { "Yellow" }
        default { "Gray" }
    }
    Write-Host "  $($_.Name.PadRight(10)) : $($_.Count)" -ForegroundColor $color
}

# --- Raggruppa per categoria ---
Show-Section "Attacchi per Categoria"
$threats | ForEach-Object { $_.categories } | Group-Object | Sort-Object Count -Descending | ForEach-Object {
    Write-Host "  $($_.Name.PadRight(22)) : $($_.Count)" -ForegroundColor Yellow
}

# --- Top IP attaccanti ---
Show-Section "Top IP Attaccanti"
$threats | Group-Object client | Sort-Object Count -Descending | Select-Object -First 10 | ForEach-Object {
    Write-Host "  $($_.Name.PadRight(20)) : $($_.Count) richieste" -ForegroundColor Red
}

# --- Path piu' colpiti ---
Show-Section "Top 10 Path Attaccati"
$threats | Group-Object path | Sort-Object Count -Descending | Select-Object -First 10 | ForEach-Object {
    Write-Host "  $($_.Name.PadRight(45)) : $($_.Count)" -ForegroundColor Gray
}

# --- User-Agent sospetti ---
Show-Section "User-Agent Sospetti (scanner/AI agent)"
$threats | Where-Object { $_.ua -match 'sqlmap|nikto|nmap|gobuster|ffuf|wpscan|gpt|claude|llm|agent|python-requests|curl' } |
    Group-Object ua | Sort-Object Count -Descending | Select-Object -First 10 | ForEach-Object {
    $ua = if ($_.Name.Length -gt 60) { $_.Name.Substring(0, 60) + "..." } else { $_.Name }
    Write-Host "  $ua" -ForegroundColor Magenta
    Write-Host "    occorrenze: $($_.Count)" -ForegroundColor DarkGray
}

# --- Timeline attacchi critici ---
Show-Section "Ultimi 10 Attacchi CRITICAL"
$critical = $threats | Where-Object { $_.severity -eq "critical" } | Select-Object -Last 10
if ($critical.Count -eq 0) {
    Write-Host "  Nessun attacco critical." -ForegroundColor Green
} else {
    $critical | ForEach-Object {
        Write-Host "  [$($_.iso_ts)] $($_.client) -> $($_.path)" -ForegroundColor Red
        Write-Host "    categorie: $($_.categories -join ', ')" -ForegroundColor DarkRed
    }
}

# --- File di output ---
Show-Section "File di Log"
foreach ($f in @("attacks.jsonl", "responses.jsonl", "threat_intel.jsonl", "beeserver.jsonl")) {
    $fp = Join-Path $LogDir $f
    if (Test-Path $fp) {
        $size = (Get-Item $fp).Length
        $lines = (Get-Content $fp -ErrorAction SilentlyContinue | Measure-Object -Line).Lines
        Write-Host "  $($f.PadRight(22)) : $lines righe, $size byte" -ForegroundColor Gray
    } else {
        Write-Host "  $($f.PadRight(22)) : (non esiste)" -ForegroundColor DarkGray
    }
}

Write-Host ""
Write-Host ("=" * 60) -ForegroundColor Cyan
Write-Host "  Fine report" -ForegroundColor Cyan
Write-Host ("=" * 60) -ForegroundColor Cyan
Write-Host ""
