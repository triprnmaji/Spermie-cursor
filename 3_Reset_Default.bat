@echo off
pushd "%~dp0"
echo Mengembalikan cursor ke setelan awal Windows...
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\reset_cursor.ps1"
if %errorlevel% neq 0 (
    echo.
    echo [ERROR] Gagal mereset cursor.
    popd
    pause
    exit /b %errorlevel%
)
echo.
echo Selesai! Kursor sudah kembali ke default.
timeout /t 2 >nul 2>&1
popd
