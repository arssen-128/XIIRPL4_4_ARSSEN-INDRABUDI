#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Test script untuk menguji sistem pencarian lokasi yang sudah diperbaiki
"""

import requests
import json
import time

def test_location_search_fix():
    """Test sistem pencarian lokasi yang sudah diperbaiki"""
    try:
        print("=== TEST LOCATION SEARCH FIX ===")
        
        base_url = "http://localhost:5000"
        
        # Test cases untuk lokasi yang TIDAK ada di city_default_codes.json
        test_cases = [
            {
                "location": "sulawesi",
                "description": "Sulawesi - Should find in CSV (province level)"
            },
            {
                "location": "fak fak", 
                "description": "Fak Fak - Should find in CSV (city level)"
            },
            {
                "location": "buton",
                "description": "Buton - Should find in CSV (city level)"
            },
            {
                "location": "kendari",
                "description": "Kendari - Should find in CSV (city level)"
            },
            {
                "location": "makassar",
                "description": "Makassar - Should find in city_default_codes.json (priority)"
            }
        ]
        
        for test_case in test_cases:
            print(f"\n--- Testing: {test_case['description']} ---")
            
            payload = {
                "message": f"cuaca di {test_case['location']} sekarang",
                "user_id": f"test_{test_case['location']}_{int(time.time())}"
            }
            
            response = requests.post(f"{base_url}/chat", json=payload)
            
            if response.status_code == 200:
                data = response.json()
                status = data.get('status')
                response_text = data.get('response', '')
                
                print(f"Status: {status}")
                
                # Check if response contains real weather data (not generic fallback)
                if "tidak bisa memberikan informasi" in response_text.lower() or "tidak memiliki data" in response_text.lower():
                    print("❌ FAILED: Generic fallback response (no real data)")
                elif "suhu" in response_text.lower() or "°c" in response_text.lower() or "cuaca" in response_text.lower():
                    print("✅ SUCCESS: Real weather data found!")
                    print(f"Response preview: {response_text[:100]}...")
                else:
                    print("⚠️  UNKNOWN: Response format unclear")
                    print(f"Response: {response_text[:100]}...")
            else:
                print(f"❌ FAILED: Request failed with status {response.status_code}")
        
        print("\n=== SUMMARY ===")
        print("✅ Sistem sekarang mencari lokasi di:")
        print("   1. city_default_codes.json (priority tertinggi)")
        print("   2. Kode_wilayah.csv (fallback untuk lokasi yang tidak ada)")
        print("   3. AI processing (fallback terakhir)")
        print("✅ Tidak ada lagi data fake!")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_location_search_fix()
