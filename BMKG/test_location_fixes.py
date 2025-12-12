#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Test script untuk menguji perbaikan lokasi default
"""

import requests
import json
import time

def test_location_fixes():
    """Test perbaikan lokasi default"""
    try:
        print("=== TEST PERBAIKAN LOKASI DEFAULT ===")
        
        base_url = "http://localhost:5000"
        
        # Test cases
        test_cases = [
            {
                "message": "cuaca di sini",
                "description": "Test 'cuaca di sini' - harusnya Bekasi"
            },
            {
                "message": "cuaca di mana saya berada",
                "description": "Test 'cuaca di mana saya berada' - harusnya Bekasi"
            },
            {
                "message": "bagaimana cuaca sekarang",
                "description": "Test pertanyaan umum - harusnya Bekasi"
            }
        ]
        
        for test_case in test_cases:
            print(f"\n--- Testing: {test_case['description']} ---")
            
            payload = {
                "message": test_case["message"],
                "user_id": f"test_default_{int(time.time())}"
            }
            
            response = requests.post(f"{base_url}/chat", json=payload)
            
            if response.status_code == 200:
                data = response.json()
                status = data.get('status')
                response_text = data.get('response', '')
                
                print(f"Status: {status}")
                print(f"Response preview: {response_text[:150]}...")
                
                if "bekasi" in response_text.lower():
                    print("✅ SUCCESS: Sistem menggunakan Bekasi!")
                elif "jakarta" in response_text.lower() or "kemayoran" in response_text.lower() or "gambir" in response_text.lower():
                    print("❌ FAILED: Masih menggunakan Jakarta default!")
                else:
                    print("⚠️  UNKNOWN: Response tidak jelas")
            else:
                print(f"❌ FAILED: Request failed with status {response.status_code}")
        
        print("\n=== SUMMARY ===")
        print("✅ Perbaikan yang dilakukan:")
        print("   1. location_handler.py: Fallback ke Bekasi")
        print("   2. weather_handler.py: Default kode wilayah ke Bekasi")
        print("   3. coordinate_mapper.py: Default fallback ke Bekasi")
        print("   4. fixed_bmkg_handler.py: Default lokasi ke Bekasi")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_location_fixes()
