@echo off
title BMKG AI Chatbot
color 0A
chcp 65001 >nul

echo.
echo ========================================
echo    BMKG AI CHATBOT - STARTUP SCRIPT
echo ========================================
echo.

echo [1/4] Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python tidak ditemukan!
    echo Silakan install Python dari https://python.org
    pause
    exit /b 1
)
echo ✓ Python terdeteksi

echo.
echo [2/4] Creating virtual environment...
if not exist "venv" (
    echo Membuat virtual environment...
    python -m venv venv
    echo ✓ Virtual environment dibuat
) else (
    echo ✓ Virtual environment sudah ada
)

echo.
echo [3/4] Activating virtual environment...
call venv\Scripts\activate.bat
echo ✓ Virtual environment diaktifkan

echo.
echo [4/4] Installing dependencies...
pip install -r requirements.txt
echo ✓ Dependencies terinstall

echo.
echo ========================================
echo    STARTING BMKG AI CHATBOT...
echo ========================================
echo.
echo Features:
echo    - Multi-stage AI intent detection
echo    - Natural language processing
echo    - Real-time BMKG data integration
echo    - Smart location detection
echo    - Context-aware responses
echo.
echo Tips:
echo    - Buka browser ke http://localhost:5000
echo    - Tanyakan langsung: 'Bagaimana cuaca hari ini?'
echo    - Atau: 'Ada gempa terbaru?'
echo    - AI akan otomatis deteksi dan ambil data BMKG
echo    - Tekan Ctrl+C untuk menghentikan
echo.
echo ========================================
echo.

set PYTHONUNBUFFERED=1
set PYTHONIOENCODING=utf-8

rem Jalankan viewer log jika Node.js tersedia
where node >nul 2>&1
if %errorlevel%==0 (
    start "Log Viewer" cmd /k node log_viewer.js
) else (
    echo Node.js tidak terdeteksi, melewati log viewer.
)

python -u app.py

echo.
echo Chatbot dihentikan.
pause