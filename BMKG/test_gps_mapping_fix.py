#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Test script untuk menguji perbaikan GPS mapping dan BMKG API
"""

import requests
import json
import time

def test_gps_mapping_fix():
    """Test perbaikan GPS mapping dan BMKG API"""
    try:
        print("=== TEST PERBAIKAN GPS MAPPING ===")
        
        base_url = "http://localhost:5000"
        
        # Test cases dengan koordinat yang berbeda
        test_cases = [
            {
                "message": "cuaca di sini",
                "location": {"latitude": -6.2234, "longitude": 106.9963, "accuracy": 10},
                "description": "Test Bekasi GPS mapping"
            },
            {
                "message": "bagaimana cuaca sekarang",
                "location": {"latitude": -6.1913, "longitude": 106.8393, "accuracy": 10},
                "description": "Test Jakarta GPS mapping"
            },
            {
                "message": "suhu udara hari ini",
                "location": {"latitude": -6.9, "longitude": 107.6, "accuracy": 10},
                "description": "Test Bandung GPS mapping"
            }
        ]
        
        for test_case in test_cases:
            print(f"\n--- Testing: {test_case['description']} ---")
            print(f"Coordinates: {test_case['location']['latitude']}, {test_case['location']['longitude']}")
            
            payload = {
                "message": test_case["message"],
                "user_id": f"test_gps_{int(time.time())}",
                "location": test_case["location"]
            }
            
            response = requests.post(f"{base_url}/chat", json=payload)
            
            if response.status_code == 200:
                data = response.json()
                status = data.get('status')
                response_text = data.get('response', '')
                
                print(f"Status: {status}")
                print(f"Response preview: {response_text[:150]}...")
                
                if "tidak bisa mendapatkan data" in response_text.lower():
                    print("❌ FAILED: Masih tidak bisa mendapatkan data cuaca!")
                elif "suhu" in response_text.lower() or "°c" in response_text.lower():
                    print("✅ SUCCESS: Data cuaca berhasil didapatkan!")
                else:
                    print("⚠️  UNKNOWN: Response tidak jelas")
            else:
                print(f"❌ FAILED: Request failed with status {response.status_code}")
        
        print("\n=== SUMMARY ===")
        print("✅ Perbaikan yang dilakukan:")
        print("   1. GPS fallback mapping dengan coordinate-based lookup")
        print("   2. Known valid codes untuk kota besar")
        print("   3. Direct BMKG API call dengan kode ADM4 yang valid")
        print("   4. Fallback ke Bekasi/Jakarta/Bandung berdasarkan GPS")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_gps_mapping_fix()
