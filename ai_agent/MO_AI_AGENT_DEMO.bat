@echo off
cd /d "%~dp0"
title AI Agent Demo B10 - Tram Huong Thanh Hang (Nhom 06)

echo ============================================================
echo   AI AGENT B10 - TRAM HUONG THANH HANG (ODOO 18 + TELEGRAM)
echo ============================================================
echo.
echo Dang mo giao dien AI Agent tai http://127.0.0.1:8095 ...
echo.

start "" cmd /c "timeout /t 2 /nobreak >nul && start "" http://127.0.0.1:8095"
py -3 demo_web.py
if errorlevel 1 (
    python demo_web.py
)
pause
