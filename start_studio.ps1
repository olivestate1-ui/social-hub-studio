param(
    [switch]$OpenBrowser,
    [switch]$NoWait
)

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$logDir = Join-Path $root "backend\data"
if (!(Test-Path $logDir)) { New-Item -ItemType Directory -Path $logDir -Force | Out-Null }

$pyExe = Join-Path $root "backend\.venv\Scripts\python.exe"
$frontendOut = Join-Path $root "frontend\out\index.html"

if (!(Test-Path $pyExe)) {
    Write-Host "ERROR: Python venv not found at $pyExe" -ForegroundColor Red
    exit 1
}
if (!(Test-Path $frontendOut)) {
    Write-Host "ERROR: Static frontend build missing at $frontendOut. Run 'npm run build' in frontend." -ForegroundColor Red
    exit 1
}

# Stop any legacy server still listening on 8000
$legacy8000 = Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction SilentlyContinue
foreach ($c in $legacy8000) {
    if ($c.OwningProcess -gt 0) {
        Stop-Process -Id $c.OwningProcess -Force -ErrorAction SilentlyContinue
    }
}

$busy3000 = Get-NetTCPConnection -LocalPort 3000 -State Listen -ErrorAction SilentlyContinue
if (-not $busy3000) {
    Write-Host "Starting Unified Olive AI Studio Server (http://localhost:3000)..." -ForegroundColor Green
    Start-Process -FilePath $pyExe `
        -ArgumentList "-m uvicorn app.main:app --host 127.0.0.1 --port 3000" `
        -WorkingDirectory (Join-Path $root "backend") `
        -WindowStyle Hidden `
        -RedirectStandardOutput (Join-Path $logDir "studio.out.log") `
        -RedirectStandardError (Join-Path $logDir "studio.err.log") | Out-Null
} else {
    Write-Host "Olive AI Studio already running on http://localhost:3000." -ForegroundColor Cyan
}

if (-not $NoWait) {
    Write-Host "Waiting for Olive AI Studio (http://127.0.0.1:3000) to become ready..." -ForegroundColor Yellow
    $ready = $false
    for ($i = 1; $i -le 20; $i++) {
        Start-Sleep -Seconds 1
        try {
            $h = Invoke-WebRequest -Uri "http://127.0.0.1:3000/api/health" -UseBasicParsing -TimeoutSec 5
            $u = Invoke-WebRequest -Uri "http://127.0.0.1:3000/" -UseBasicParsing -TimeoutSec 5
            if ($h.StatusCode -eq 200 -and $u.StatusCode -eq 200) {
                $ready = $true
                break
            }
        } catch {
            # keep polling up to 20s
        }
    }
    if (-not $ready) {
        Write-Host "ERROR: Studio server did not respond within 20s. Check logs in $logDir" -ForegroundColor Red
        exit 1
    }
}

Write-Host "Olive AI Studio is LIVE (Single Server) at http://localhost:3000" -ForegroundColor Green
if ($OpenBrowser) {
    Start-Process "http://localhost:3000"
}
