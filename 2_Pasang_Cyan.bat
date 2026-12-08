@echo off
pushd "%~dp0"
echo Memasang Spermie Cursor (Cyan)...
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\apply_cursor.ps1" -Variant cyan
if %errorlevel% neq 0 (
    echo.
    echo [ERROR] Gagal memasang cursor.
    popd
    pause
    exit /b %errorlevel%
)
echo.
echo Selesai! Kursor baru sudah aktif.
timeout /t 2 >nul 2>&1
popd
