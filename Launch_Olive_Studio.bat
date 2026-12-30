@echo off
cd /d "%~dp0"
echo Launching Olive AI Studio...
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0start_studio.ps1" -OpenBrowser
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo Failed to start Olive AI Studio. See errors above.
    pause
)
