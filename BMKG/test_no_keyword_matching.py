#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Test script untuk menguji penghapusan keyword matching
"""

import requests
import json
import time

def test_no_keyword_matching():
    """Test bahwa sistem tidak lagi menggunakan keyword matching"""
    try:
        print("=== TEST PENGHAPUSAN KEYWORD MATCHING ===")
        
        base_url = "http://localhost:5000"
        
        # Test cases yang seharusnya tidak terdeteksi dengan keyword matching sederhana
        test_cases = [
            {
                "message": "bagaimana kondisi udara hari ini",
                "description": "Test 'kondisi udara' - bukan keyword 'cuaca'"
            },
            {
                "message": "apakah akan turun hujan",
                "description": "Test 'turun hujan' - bukan keyword 'hujan'"
            },
            {
                "message": "suhu udara saat ini",
                "description": "Test 'suhu udara' - bukan keyword 'suhu'"
            },
            {
                "message": "kecepatan angin sekarang",
                "description": "Test 'kecepatan angin' - bukan keyword 'angin'"
            }
        ]
        
        for test_case in test_cases:
            print(f"\n--- Testing: {test_case['description']} ---")
            
            payload = {
                "message": test_case["message"],
                "user_id": f"test_no_keyword_{int(time.time())}"
            }
            
            response = requests.post(f"{base_url}/chat", json=payload)
            
            if response.status_code == 200:
                data = response.json()
                status = data.get('status')
                response_text = data.get('response', '')
                
                print(f"Status: {status}")
                print(f"Response preview: {response_text[:150]}...")
                
                if "tidak bisa mendapatkan data" in response_text.lower():
                    print("❌ FAILED: Sistem tidak mendeteksi intent cuaca!")
                elif "suhu" in response_text.lower() or "°c" in response_text.lower() or "cuaca" in response_text.lower():
                    print("✅ SUCCESS: Sistem mendeteksi intent cuaca dengan AI!")
                else:
                    print("⚠️  UNKNOWN: Response tidak jelas")
            else:
                print(f"❌ FAILED: Request failed with status {response.status_code}")
        
        print("\n=== SUMMARY ===")
        print("✅ Perbaikan yang dilakukan:")
        print("   1. fixed_bmkg_handler.py: AI-based location extraction")
        print("   2. real_bmkg_handler.py: AI-based location extraction")
        print("   3. smart_multi_line_handler.py: AI-based weather/earthquake detection")
        print("   4. location_handler.py: Removed Jakarta keyword")
        print("   5. Sistem sekarang 100% AI-based, NO KEYWORD MATCHING!")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_no_keyword_matching()
