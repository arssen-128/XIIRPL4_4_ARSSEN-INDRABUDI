@echo off
echo ========================================
echo    BMKG Admin Dashboard Starter
echo ========================================
echo.

echo [1/3] Checking Python installation...
python --version
if %errorlevel% neq 0 (
    echo ERROR: Python not found! Please install Python first.
    pause
    exit /b 1
)

echo [2/3] Installing dependencies...
pip install pandas matplotlib seaborn flask

echo [3/3] Starting Admin Dashboard...
echo.
echo ========================================
echo    Admin Dashboard Information 
echo ========================================

echo URL: http://localhost:5001
echo Username: admin
echo Password: bmkg2025
echo.   
echo Press Ctrl+C to stop the server
echo ========================================
echo. 

cd /d "%~dp0"
python admin_app.py

pause

