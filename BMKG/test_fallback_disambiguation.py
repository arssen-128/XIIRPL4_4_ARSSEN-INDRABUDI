#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Test script untuk menguji fallback disambiguation handler
"""

import requests
import json
import time

def test_fallback_disambiguation():
    """Test fallback disambiguation handler"""
    try:
        print("=== TEST FALLBACK DISAMBIGUATION ===")
        
        base_url = "http://localhost:5000"
        
        # Test 1: Send disambiguation response without session_data (fallback)
        print("\n--- Test 1: Send 'tuban_bali' (fallback) ---")
        
        payload = {
            "message": "tuban_bali",
            "user_id": f"test_fallback_{int(time.time())}"
        }
        
        response = requests.post(f"{base_url}/chat", json=payload)
        
        if response.status_code == 200:
            data = response.json()
            print(f"Status: {data.get('status')}")
            print(f"Response: {data.get('response')}")
            
            if "Tuban" in data.get('response', '') and "Bali" in data.get('response', ''):
                print("✅ SUCCESS: Fallback handler processed tuban_bali correctly!")
            else:
                print("❌ FAILED: Fallback handler did not process correctly")
                
        else:
            print(f"❌ FAILED: Request failed with status {response.status_code}")
            print(f"Response: {response.text}")
        
        # Test 2: Send numeric selection (fallback)
        print(f"\n--- Test 2: Send '2' (numeric selection fallback) ---")
        
        payload_2 = {
            "message": "2",
            "user_id": f"test_numeric_{int(time.time())}"
        }
        
        response_2 = requests.post(f"{base_url}/chat", json=payload_2)
        
        if response_2.status_code == 200:
            data_2 = response_2.json()
            print(f"Status: {data_2.get('status')}")
            print(f"Response: {data_2.get('response')}")
            
            if "Tuban" in data_2.get('response', ''):
                print("✅ SUCCESS: Numeric selection fallback worked!")
            else:
                print("❌ FAILED: Numeric selection fallback did not work")
        else:
            print(f"❌ FAILED: Numeric request failed with status {response_2.status_code}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_fallback_disambiguation()
