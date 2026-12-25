# ============================================================
# BeeServer - Threat Intelligence Report
# Parses logs and prints a summary of detected attacks
# ============================================================
param(
    [string]$LogDir = (Join-Path (Split-Path -Parent $PSScriptRoot) "logs"),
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
Write-Host "Log dir:   $LogDir"
Write-Host "Generated: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')"

$attacks = Read-Jsonl (Join-Path $LogDir "attacks.jsonl")
$threats = Read-Jsonl (Join-Path $LogDir "threat_intel.jsonl")
$responses = Read-Jsonl (Join-Path $LogDir "responses.jsonl")

Write-Host ""
Write-Host "Total requests:    $($attacks.Count)" -ForegroundColor White
Write-Host "Detected attacks:  $($threats.Count)" -ForegroundColor Yellow
Write-Host "Responses served:  $($responses.Count)" -ForegroundColor White

if ($threats.Count -eq 0) {
    Write-Host ""
    Write-Host "No attacks detected in logs." -ForegroundColor Green
    exit 0
}

# --- Group by severity ---
Show-Section "Attacks by Severity"
$threats | Group-Object severity | Sort-Object Name | ForEach-Object {
    $color = switch ($_.Name) {
        "critical" { "Red" }
        "high" { "Magenta" }
        "medium" { "Yellow" }
        default { "Gray" }
    }
    Write-Host "  $($_.Name.PadRight(10)) : $($_.Count)" -ForegroundColor $color
}

# --- Group by category ---
Show-Section "Attacks by Category"
$threats | ForEach-Object { $_.categories } | Group-Object | Sort-Object Count -Descending | ForEach-Object {
    Write-Host "  $($_.Name.PadRight(22)) : $($_.Count)" -ForegroundColor Yellow
}

# --- Top attacker IPs ---
Show-Section "Top Attacker IPs"
$threats | Group-Object client | Sort-Object Count -Descending | Select-Object -First 10 | ForEach-Object {
    Write-Host "  $($_.Name.PadRight(20)) : $($_.Count) requests" -ForegroundColor Red
}

# --- Most targeted paths ---
Show-Section "Top 10 Targeted Paths"
$threats | Group-Object path | Sort-Object Count -Descending | Select-Object -First 10 | ForEach-Object {
    Write-Host "  $($_.Name.PadRight(45)) : $($_.Count)" -ForegroundColor Gray
}

# --- Suspicious User-Agents ---
Show-Section "Suspicious User-Agents (scanner / AI agent)"
$threats | Where-Object { $_.ua -match 'sqlmap|nikto|nmap|gobuster|ffuf|wpscan|gpt|claude|llm|agent|python-requests|curl' } |
    Group-Object ua | Sort-Object Count -Descending | Select-Object -First 10 | ForEach-Object {
    $ua = if ($_.Name.Length -gt 60) { $_.Name.Substring(0, 60) + "..." } else { $_.Name }
    Write-Host "  $ua" -ForegroundColor Magenta
    Write-Host "    count: $($_.Count)" -ForegroundColor DarkGray
}

# --- Critical attack timeline ---
Show-Section "Last 10 CRITICAL Attacks"
$critical = $threats | Where-Object { $_.severity -eq "critical" } | Select-Object -Last 10
if ($critical.Count -eq 0) {
    Write-Host "  No critical attacks." -ForegroundColor Green
} else {
    $critical | ForEach-Object {
        Write-Host "  [$($_.iso_ts)] $($_.client) -> $($_.path)" -ForegroundColor Red
        Write-Host "    categories: $($_.categories -join ', ')" -ForegroundColor DarkRed
    }
}

# --- Log files ---
Show-Section "Log Files"
foreach ($f in @("attacks.jsonl", "responses.jsonl", "threat_intel.jsonl", "beeserver.jsonl")) {
    $fp = Join-Path $LogDir $f
    if (Test-Path $fp) {
        $size = (Get-Item $fp).Length
        $lines = (Get-Content $fp -ErrorAction SilentlyContinue | Measure-Object -Line).Lines
        Write-Host "  $($f.PadRight(22)) : $lines lines, $size bytes" -ForegroundColor Gray
    } else {
        Write-Host "  $($f.PadRight(22)) : (missing)" -ForegroundColor DarkGray
    }
}

Write-Host ""
Write-Host ("=" * 60) -ForegroundColor Cyan
Write-Host "  End of report" -ForegroundColor Cyan
Write-Host ("=" * 60) -ForegroundColor Cyan
Write-Host ""
