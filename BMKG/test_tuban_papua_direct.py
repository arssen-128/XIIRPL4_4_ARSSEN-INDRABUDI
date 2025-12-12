#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Test script untuk menguji Tuban Papua setelah perbaikan
"""

import requests
import json
import time

def test_tuban_papua_direct():
    """Test Tuban Papua langsung dengan kode yang sudah diperbaiki"""
    try:
        print("=== TEST TUBAN PAPUA LANGSUNG ===")
        
        base_url = "http://localhost:5000"
        
        # Test 1: Trigger ComboBox untuk Tuban
        print("\n--- Test 1: Trigger ComboBox untuk Tuban ---")
        payload1 = {
            "message": "cuaca di tuban sekarang",
            "user_id": f"test_tuban_{int(time.time())}"
        }
        
        response1 = requests.post(f"{base_url}/chat", json=payload1)
        
        if response1.status_code == 200:
            data1 = response1.json()
            if data1.get('status') == 'disambiguation_required':
                print("✅ SUCCESS: ComboBox triggered!")
                
                # Test 2: Pilih Tuban Papua
                print("\n--- Test 2: Pilih Tuban Papua ---")
                payload2 = {
                    "message": "tuban_papua",
                    "user_id": f"test_tuban_{int(time.time())}",
                    "session_data": data1.get('disambiguation_data', {}).get('session_data')
                }
                
                response2 = requests.post(f"{base_url}/chat", json=payload2)
                
                if response2.status_code == 200:
                    data2 = response2.json()
                    response_text = data2.get('response', '')
                    
                    print(f"Status: {data2.get('status')}")
                    
                    if "tidak bisa mendapatkan data" in response_text.lower():
                        print("❌ FAILED: Still getting no data response")
                        print(f"Response: {response_text}")
                    elif "suhu" in response_text.lower() or "°c" in response_text.lower():
                        print("✅ SUCCESS: Real weather data found!")
                        print(f"Response preview: {response_text[:150]}...")
                    else:
                        print("⚠️  UNKNOWN: Response format unclear")
                        print(f"Response: {response_text[:150]}...")
                else:
                    print(f"❌ FAILED: Request 2 failed with status {response2.status_code}")
            else:
                print("❌ FAILED: ComboBox not triggered")
        else:
            print(f"❌ FAILED: Request 1 failed with status {response1.status_code}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_tuban_papua_direct()
