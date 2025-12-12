#!/usr/bin/env python3
"""
Test Jakarta dengan fix skip Stage 3
"""

import requests
import json
import time

def test_jakarta_fixed():
    """Test Jakarta dengan fix skip Stage 3"""
    print("🚀 Testing Jakarta dengan Fix Skip Stage 3...")
    
    base_url = "http://localhost:5000"
    
    request_data = {
        "message": "cuaca jakarta",
        "user_id": "test_jakarta_fixed",
        "location": {
            "latitude": -1.259259757025887,  # Balikpapan GPS
            "longitude": 116.89617920550518
        }
    }
    
    print(f"📤 Sending request: {request_data['message']}")
    print(f"📍 GPS Location: Balikpapan (should be ignored)")
    print(f"🎯 Expected: Jakarta data with code 31.71.01.1001")
    print(f"⚡ Expected: Skip Stage 3 (City Default)")
    
    try:
        response = requests.post(
            f"{base_url}/chat",
            json=request_data,
            headers={"Content-Type": "application/json"},
            timeout=30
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
                    
                # Check for skip stage 3 indicators
                if "skip" in response_text.lower() or "city default" in response_text.lower():
                    print("✅ Skip Stage 3 detected")
                else:
                    print("⚠️ No skip Stage 3 indicators")
            else:
                print(f"❌ No response field in JSON")
        else:
            print(f"❌ HTTP {response.status_code}")
            
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_jakarta_fixed()
