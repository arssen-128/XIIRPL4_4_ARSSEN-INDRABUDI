@echo off
echo ========================================
echo    SETUP OLLAMA UNTUK BMKG CHATBOT
echo ========================================
echo.

echo 1. Checking if Ollama is already installed...
ollama --version >nul 2>&1
if %errorlevel% == 0 (
    echo ✅ Ollama sudah terinstall!
    goto :start_ollama
)

echo 2. Downloading Ollama...
powershell -Command "& {[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; Invoke-WebRequest -Uri 'https://ollama.ai/download/ollama-windows-amd64.exe' -OutFile 'ollama.exe'}"
if %errorlevel% neq 0 (
    echo ❌ Gagal download Ollama
    echo Silakan download manual dari: https://ollama.ai/download
    pause
    exit /b 1
)

echo 3. Installing Ollama...
ollama.exe install
if %errorlevel% neq 0 (
    echo ❌ Gagal install Ollama
    pause
    exit /b 1
)

:start_ollama
echo 4. Starting Ollama service...
start /B ollama.exe serve

echo 5. Waiting for Ollama to start...
timeout /t 5 /nobreak >nul

echo 6. Pulling Gemma model...
ollama.exe pull gemma2:latest
if %errorlevel% neq 0 (
    echo ⚠️ Gagal pull model, tapi Ollama mungkin sudah running
)

echo 7. Testing connection...
curl http://localhost:11434/api/tags
if %errorlevel% == 0 (
    echo ✅ Ollama connection successful!
) else (
    echo ⚠️ Ollama mungkin masih starting up
)

echo.
echo ========================================
echo    OLLAMA SETUP SELESAI!
echo ========================================
echo.
echo Sekarang Anda bisa menjalankan:
echo python app.py
echo.
echo Atau gunakan start.bat
echo.
pause 