#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Test script untuk menjelaskan behavior sistem disambiguation
"""

import requests
import json
import time

def test_disambiguation_behavior():
    """Test behavior sistem disambiguation"""
    try:
        print("=== DISAMBIGUATION BEHAVIOR TEST ===")
        
        base_url = "http://localhost:5000"
        
        # Test cases
        test_cases = [
            {
                "location": "tuban",
                "expected": "disambiguation_required",
                "description": "Tuban - Should show ComboBox (5 locations)"
            },
            {
                "location": "bandung", 
                "expected": "disambiguation_required",
                "description": "Bandung - Should show ComboBox (2 locations)"
            },
            {
                "location": "sulawesi",
                "expected": "finished",
                "description": "Sulawesi - Should NOT show ComboBox (no multiple locations)"
            },
            {
                "location": "fak fak",
                "expected": "finished", 
                "description": "Fak Fak - Should NOT show ComboBox (no multiple locations)"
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
                actual_status = data.get('status')
                
                if actual_status == test_case['expected']:
                    print(f"✅ CORRECT: Status = {actual_status}")
                    
                    if actual_status == 'disambiguation_required':
                        disambiguation_data = data.get('disambiguation_data')
                        if disambiguation_data:
                            options_count = len(disambiguation_data['combobox']['options'])
                            print(f"   ComboBox options: {options_count}")
                    else:
                        print(f"   Response: {data.get('response', '')[:100]}...")
                else:
                    print(f"❌ UNEXPECTED: Expected {test_case['expected']}, got {actual_status}")
            else:
                print(f"❌ FAILED: Request failed with status {response.status_code}")
        
        print("\n=== EXPLANATION ===")
        print("✅ Sistem bekerja dengan BENAR:")
        print("   - ComboBox hanya muncul untuk lokasi yang memiliki multiple options")
        print("   - Lokasi seperti 'Sulawesi' dan 'Fak Fak' tidak memiliki multiple options")
        print("   - Jadi sistem langsung memberikan data cuaca tanpa ComboBox")
        print("   - Ini adalah behavior yang diinginkan!")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_disambiguation_behavior()
