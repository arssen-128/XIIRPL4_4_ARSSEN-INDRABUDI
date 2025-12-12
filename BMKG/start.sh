#!/bin/bash

# BMKG AI Chatbot Startup Script
# Untuk Linux dan macOS

echo ""
echo "========================================"
echo "   BMKG AI CHATBOT - STARTUP SCRIPT"
echo "========================================"
echo ""

# Check Python installation
echo "[1/4] Checking Python installation..."
if command -v python3 &> /dev/null; then
    echo "✓ Python3 terdeteksi"
    PYTHON_CMD="python3"
elif command -v python &> /dev/null; then
    echo "✓ Python terdeteksi"
    PYTHON_CMD="python"
else
    echo "ERROR: Python tidak ditemukan!"
    echo "Silakan install Python dari https://python.org"
    exit 1
fi

echo ""
echo "[2/4] Creating virtual environment..."
if [ ! -d "venv" ]; then
    echo "Membuat virtual environment..."
    $PYTHON_CMD -m venv venv
    echo "✓ Virtual environment dibuat"
else
    echo "✓ Virtual environment sudah ada"
fi

echo ""
echo "[3/4] Activating virtual environment..."
source venv/bin/activate
echo "✓ Virtual environment diaktifkan"

echo ""
echo "[4/4] Installing dependencies..."
pip install -r requirements.txt
echo "✓ Dependencies terinstall"

echo ""
echo "========================================"
echo "   STARTING BMKG AI CHATBOT..."
echo "========================================"
echo ""
echo "🤖 Features:"
echo "   - Dynamic AI responses"
echo "   - Command-based system"
echo "   - Non-monotonous interactions"
echo "   - Context-aware AI"
echo ""
echo "📝 Tips:"
echo "   - Buka browser ke http://localhost:5000"
echo "   - Mulai dengan /start"
echo "   - Tekan Ctrl+C untuk menghentikan"
echo ""
echo "========================================"
echo ""

$PYTHON_CMD app.py

echo ""
echo "Chatbot dihentikan." 