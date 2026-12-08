@echo off
pushd "%~dp0"
echo Menyalakan Spermie ClickFX (Efek Ripple Klik & Double-Click)...
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\start_clickfx.ps1"
if %errorlevel% neq 0 (
    echo.
    echo [ERROR] Gagal menjalankan ClickFX.
    popd
    pause
    exit /b %errorlevel%
)
echo.
echo ClickFX berjalan di System Tray!
timeout /t 2 >nul 2>&1
popd
