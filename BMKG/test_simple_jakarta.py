#!/usr/bin/env python3
"""
Simple test untuk Jakarta saja
"""

import requests
import json
import time

def test_simple_jakarta():
    """Test simple untuk Jakarta"""
    print("🚀 Testing Simple Jakarta...")
    
    base_url = "http://localhost:5000"
    
    request_data = {
        "message": "cuaca di jakarta sekarang",
        "user_id": "test_jakarta_user",
        "location": {
            "latitude": -1.259259757025887,
            "longitude": 116.89617920550518
        }
    }
    
    print(f"📤 Sending request: {request_data['message']}")
    
    try:
        response = requests.post(
            f"{base_url}/chat",
            json=request_data,
            headers={"Content-Type": "application/json"},
            timeout=60
        )
        
        if response.status_code == 200:
            data = response.json()
            if 'response' in data:
                response_text = data['response']
                print(f"✅ Response: {response_text}")
                
                # Check if Jakarta data was used
                if "jakarta" in response_text.lower():
                    print("✅ Jakarta data detected in response")
                elif "balikpapan" in response_text.lower():
                    print("❌ Balikpapan data detected - city default failed")
                else:
                    print("⚠️ Location unclear in response")
            else:
                print(f"❌ No response field in JSON")
        else:
            print(f"❌ HTTP {response.status_code}")
            
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_simple_jakarta()
