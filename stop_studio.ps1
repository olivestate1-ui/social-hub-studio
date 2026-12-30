foreach ($port in @(3000, 8000)) {
    $conns = Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue
    foreach ($c in $conns) {
        if ($c.OwningProcess -gt 0) {
            Stop-Process -Id $c.OwningProcess -Force -ErrorAction SilentlyContinue
            Write-Host "Stopped Olive AI Studio server on port $port (PID=$($c.OwningProcess))." -ForegroundColor Yellow
        }
    }
}
Write-Host "Olive AI Studio stopped." -ForegroundColor Green
