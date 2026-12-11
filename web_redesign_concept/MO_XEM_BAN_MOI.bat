@echo off
cd /d "%~dp0"
title Xem thu Giao dien Moi - Tram Huong Thanh Hang

echo ============================================================
echo   BAN THIET KE MOI - TRAM HUONG THANH HANG (DOC LAP)
echo ============================================================
echo.
echo Dang mo may chu xem truoc tai http://localhost:8090 ...
echo Bam Ctrl+C hoac dong cua so nay khi xem xong.
echo.

start "" cmd /c "timeout /t 2 /nobreak >nul && start "" http://localhost:8090"
py -3 -m http.server 8090 --bind 127.0.0.1
if errorlevel 1 (
    python -m http.server 8090 --bind 127.0.0.1
)
pause
