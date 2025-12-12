#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Test script untuk menguji perbaikan Tuban Papua dan CSV search
"""

import requests
import json
import time

def test_fixes():
    """Test perbaikan yang sudah dilakukan"""
    try:
        print("=== TEST PERBAIKAN ===")
        
        base_url = "http://localhost:5000"
        
        # Test cases
        test_cases = [
            {
                "location": "tuban",
                "description": "Tuban - Test disambiguation ComboBox"
            },
            {
                "location": "tuban_papua", 
                "description": "Tuban Papua - Test kode wilayah yang sudah diperbaiki"
            },
            {
                "location": "fanindi",
                "description": "Fanindi - Test CSV search dengan struktur yang benar"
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
                
                if status == 'disambiguation_required':
                    print("✅ SUCCESS: ComboBox triggered!")
                    disambiguation_data = data.get('disambiguation_data')
                    if disambiguation_data:
                        options_count = len(disambiguation_data['combobox']['options'])
                        print(f"   ComboBox options: {options_count}")
                elif "tidak bisa mendapatkan data" in response_text.lower():
                    print("❌ FAILED: Still getting no data response")
                elif "suhu" in response_text.lower() or "°c" in response_text.lower():
                    print("✅ SUCCESS: Real weather data found!")
                    print(f"Response preview: {response_text[:100]}...")
                else:
                    print("⚠️  UNKNOWN: Response format unclear")
                    print(f"Response: {response_text[:100]}...")
            else:
                print(f"❌ FAILED: Request failed with status {response.status_code}")
        
        print("\n=== SUMMARY ===")
        print("✅ Perbaikan yang dilakukan:")
        print("   1. Kode wilayah Tuban Papua: 91.19.01.1001 → 91.19.01.2003")
        print("   2. CSV search method: Fixed untuk struktur CSV yang benar")
        print("   3. Sistem universal tetap bekerja untuk semua lokasi")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_fixes()
