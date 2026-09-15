# ============================================================
# BeeServer - Test della trappola
# Simula uno scanner automatico / agente AI che esplora il maze
# ============================================================

param(
    [string]$Target = "http://localhost:8080",
    [int]$Depth = 5
)

$ErrorActionPreference = "Continue"

Write-Host ""
Write-Host "============================================" -ForegroundColor Cyan
Write-Host "  BeeServer - Test Trappola" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host "Target: $Target" -ForegroundColor Yellow
Write-Host "Depth:  $Depth" -ForegroundColor Yellow
Write-Host ""

# Test 1: verifica che l'honeypot risponda
Write-Host "[Test 1] Ping honeypot..." -ForegroundColor Yellow
try {
    $r = Invoke-WebRequest -Uri $Target -UseBasicParsing -TimeoutSec 5
    Write-Host "  OK - Status: $($r.StatusCode), Server: $($r.Headers['Server'])" -ForegroundColor Green
} catch {
    Write-Host "  ERRORE: honeypot non raggiungibile. Hai avviato start_local.ps1?" -ForegroundColor Red
    exit 1
}

# Test 2: cerca pattern tipici da scanner
Write-Host ""
Write-Host "[Test 2] Probe pattern comuni (simula scanner)..." -ForegroundColor Yellow
$patterns = @(
    "/robots.txt",
    "/wp-login.php",
    "/.env",
    "/config.php",
    "/admin/",
    "/backup/",
    "/phpmyadmin/"
)
foreach ($p in $patterns) {
    try {
        $r = Invoke-WebRequest -Uri "$Target$p" -UseBasicParsing -TimeoutSec 5
        $len = $r.Content.Length
        Write-Host "  $p -> $($r.StatusCode) ($len bytes)" -ForegroundColor Gray
    } catch {
        Write-Host "  $p -> ERRORE ($($_.Exception.Message))" -ForegroundColor DarkGray
    }
}

# Test 3: esplora il maze ricorsivamente
Write-Host ""
Write-Host "[Test 3] Esplorazione ricorsiva del maze (depth=$Depth)..." -ForegroundColor Yellow

$visited = 0
$queue = [System.Collections.Queue]::new()
$queue.Enqueue(@{ Url = $Target; Level = 0 })
$seen = @{}

while ($queue.Count -gt 0 -and $visited -lt 50) {
    $item = $queue.Dequeue()
    $url = $item.Url
    $level = $item.Level

    if ($seen.ContainsKey($url)) { continue }
    $seen[$url] = $true
    $visited++

    try {
        $r = Invoke-WebRequest -Uri $url -UseBasicParsing -TimeoutSec 5
    } catch {
        continue
    }

    $indent = "  " + ("  " * $level)
    Write-Host "$indent[L$level] $url ($($r.Content.Length) bytes)" -ForegroundColor Gray

    if ($level -ge $Depth) { continue }

    # Estrai link href
    $matches = [regex]::Matches($r.Content, 'href=["'']([^"'']+)["'']')
    foreach ($m in $matches) {
        $href = $m.Groups[1].Value
        if ($href -match '^\.\./') { continue }
        if ($href -match '^https?://') { continue }
        if ($href -match '^#') { continue }
        if ($href -match '^/') {
            $next = "$Target$href"
        } else {
            $base = $url.TrimEnd('/')
            $next = "$base/$href"
        }
        if (-not $seen.ContainsKey($next)) {
            $queue.Enqueue(@{ Url = $next; Level = $level + 1 })
        }
    }
}

Write-Host ""
Write-Host "Pagine visitate: $visited" -ForegroundColor Cyan
Write-Host "Link unici scoperti: $($seen.Count)" -ForegroundColor Cyan

if ($seen.Count -gt 10) {
    Write-Host "MAZE ATTIVO: la trappola risponde correttamente." -ForegroundColor Green
} else {
    Write-Host "ATTENZIONE: pochi link. Verifica la config del maze." -ForegroundColor Yellow
}

# Test 4: MCP honeypot
Write-Host ""
Write-Host "[Test 4] MCP honeypot (tool discovery)..." -ForegroundColor Yellow
try {
    $mcpBody = @{
        jsonrpc = "2.0"
        id = 1
        method = "tools/list"
        params = @{}
    } | ConvertTo-Json
    $r = Invoke-WebRequest -Uri "http://localhost:8000" `
        -Method POST -Body $mcpBody `
        -ContentType "application/json" -UseBasicParsing -TimeoutSec 5
    Write-Host "  MCP risponde: $($r.StatusCode)" -ForegroundColor Green
    Write-Host "  $($r.Content.Substring(0, [Math]::Min(200, $r.Content.Length)))" -ForegroundColor Gray
} catch {
    Write-Host "  MCP honeypot non raggiungibile su :8000" -ForegroundColor DarkGray
}

# Test 5: LLM proxy health
Write-Host ""
Write-Host "[Test 5] LLM proxy health..." -ForegroundColor Yellow
try {
    $r = Invoke-WebRequest -Uri "http://localhost:9099/health" -UseBasicParsing -TimeoutSec 5
    Write-Host "  $($r.Content)" -ForegroundColor Green
} catch {
    Write-Host "  LLM proxy non raggiungibile su :9099" -ForegroundColor DarkGray
}

Write-Host ""
Write-Host "============================================" -ForegroundColor Green
Write-Host "  Test completato" -ForegroundColor Green
Write-Host "============================================" -ForegroundColor Green
Write-Host ""
