@echo off
pushd "%~dp0"
echo Mematikan Spermie ClickFX...
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\stop_clickfx.ps1"
if %errorlevel% neq 0 (
    echo.
    echo [ERROR] Gagal mematikan ClickFX.
    popd
    pause
    exit /b %errorlevel%
)
timeout /t 2 >nul 2>&1
popd
