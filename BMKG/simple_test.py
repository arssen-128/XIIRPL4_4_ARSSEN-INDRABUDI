#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Simple test script untuk menguji pertanyaan kunci pada BMKG AI Chatbot
"""

import requests
import json
import time
import sys
import os

# Set UTF-8 encoding untuk Windows
if sys.platform == "win32":
    os.system("chcp 65001 >nul")

# Konfigurasi
BASE_URL = "http://localhost:5000"
TEST_USER_ID = "test_user_123"

# Pertanyaan kunci untuk diuji
KEY_QUESTIONS = [
    "Bagaimana cuaca hari ini?",
    "Cuaca di Jakarta bagaimana?", 
    "Ada gempa terbaru?",
    "Tentang BMKG",
    "Halo, apa kabar?",
    "Cuaca di Mars",  # Edge case
    "asdfghjkl",      # Random text
    "Cuaca di kota yang tidak ada",  # Invalid location
]

def test_simple(question, user_id):
    """Test satu pertanyaan dengan output sederhana"""
    try:
        print(f"\nTesting: {question}")
        
        payload = {
            "message": question,
            "user_id": user_id,
            "location": None
        }
        
        response = requests.post(f"{BASE_URL}/chat", json=payload, timeout=15)
        
        if response.status_code == 200:
            data = response.json()
            response_text = data.get('response', '')
            status = data.get('status', 'unknown')
            
            print(f"Status: {status}")
            
            # Handle encoding issues
            try:
                response_preview = response_text[:150]
                print(f"Response: {response_preview}...")
            except UnicodeEncodeError:
                # Fallback untuk karakter yang tidak bisa di-encode
                response_preview = response_text[:150].encode('ascii', 'ignore').decode('ascii')
                print(f"Response: {response_preview}...")
            
            # Simple quality check
            if len(response_text) < 20:
                print("QUALITY: LOW - Response terlalu pendek")
            elif "maaf" in response_text.lower() or "error" in response_text.lower():
                print("QUALITY: LOW - Response mengandung error")
            else:
                print("QUALITY: OK")
                
        else:
            print(f"ERROR: HTTP {response.status_code}")
            
    except Exception as e:
        print(f"ERROR: {str(e)}")

def main():
    """Main function"""
    print("BMKG AI Chatbot - Simple Test")
    print("=" * 50)
    
    # Check server
    try:
        health_response = requests.get(f"{BASE_URL}/health", timeout=5)
        if health_response.status_code != 200:
            print("Server tidak sehat!")
            return
    except:
        print("Server tidak berjalan!")
        return
    
    print("Server OK, starting tests...")
    
    for i, question in enumerate(KEY_QUESTIONS, 1):
        print(f"\n[{i}/{len(KEY_QUESTIONS)}]")
        user_id = f"test_user_{i}_{int(time.time())}"
        test_simple(question, user_id)
        time.sleep(1)  # Delay untuk menghindari konflik
    
    print(f"\n{'='*50}")
    print("Test completed!")

if __name__ == "__main__":
    main()
