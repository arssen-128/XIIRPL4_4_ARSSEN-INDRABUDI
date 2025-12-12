#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test script untuk debug Flask endpoint secara langsung
"""

import requests
import json
import time

def test_flask_endpoint():
    """Test Flask endpoint secara langsung"""
    
    BASE_URL = "http://localhost:5000"
    
    test_questions = [
        "Bagaimana cuaca hari ini?",
        "Cuaca di Jakarta bagaimana?", 
        "Ada gempa terbaru?",
        "Tentang BMKG",
        "Halo, apa kabar?"
    ]
    
    for i, question in enumerate(test_questions, 1):
        print(f"\n[{i}] Testing Flask endpoint: {question}")
        print("-" * 60)
        
        payload = {
            "message": question,
            "user_id": f"debug_user_{i}_{int(time.time())}",
            "location": None
        }
        
        try:
            response = requests.post(f"{BASE_URL}/chat", json=payload, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                response_text = data.get('response', '')
                status = data.get('status', 'unknown')
                
                print(f"Status: {status}")
                print(f"Response length: {len(response_text)}")
                print(f"Response preview: {response_text[:200]}...")
                
                # Check if response is the generic fallback
                if "Saya siap membantu Anda dengan informasi cuaca" in response_text:
                    print("WARNING: Generic fallback response detected!")
                else:
                    print("SUCCESS: Unique response detected!")
                    
            else:
                print(f"HTTP Error: {response.status_code}")
                print(f"Response: {response.text}")
                
        except Exception as e:
            print(f"ERROR: {str(e)}")
        
        time.sleep(1)

if __name__ == "__main__":
    test_flask_endpoint()
