#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Test script untuk menguji kecepatan response cuaca
"""

import requests
import json
import time

def test_speed_optimization():
    """Test optimasi kecepatan response cuaca"""
    try:
        print("=== TEST OPTIMASI KECEPATAN ===")
        
        base_url = "http://localhost:5000"
        
        # Test cases untuk menguji kecepatan
        test_cases = [
            {
                "message": "cuaca di sini",
                "description": "Test quick detection - contextual location"
            },
            {
                "message": "bagaimana cuaca sekarang",
                "description": "Test quick detection - general weather"
            },
            {
                "message": "hujan nggak ya",
                "description": "Test quick detection - rain parameter"
            },
            {
                "message": "suhu udara hari ini",
                "description": "Test quick detection - temperature"
            }
        ]
        
        total_time = 0
        success_count = 0
        
        for i, test_case in enumerate(test_cases, 1):
            print(f"\n--- Test {i}: {test_case['description']} ---")
            print(f"Message: '{test_case['message']}'")
            
            start_time = time.time()
            
            payload = {
                "message": test_case["message"],
                "user_id": f"test_speed_{int(time.time())}",
                "location": {"latitude": -6.2234, "longitude": 106.9963, "accuracy": 10}
            }
            
            try:
                response = requests.post(f"{base_url}/chat", json=payload, timeout=30)
                end_time = time.time()
                response_time = end_time - start_time
                total_time += response_time
                
                if response.status_code == 200:
                    data = response.json()
                    status = data.get('status')
                    response_text = data.get('response', '')
                    
                    print(f"Status: {status}")
                    print(f"Response time: {response_time:.2f} seconds")
                    print(f"Response preview: {response_text[:100]}...")
                    
                    if "tidak bisa mendapatkan data" in response_text.lower():
                        print("❌ FAILED: Masih tidak bisa mendapatkan data cuaca!")
                    elif "suhu" in response_text.lower() or "°c" in response_text.lower():
                        print("✅ SUCCESS: Data cuaca berhasil didapatkan!")
                        success_count += 1
                    else:
                        print("⚠️  UNKNOWN: Response tidak jelas")
                else:
                    print(f"❌ FAILED: Request failed with status {response.status_code}")
                    
            except requests.exceptions.Timeout:
                print("❌ FAILED: Request timeout!")
            except Exception as e:
                print(f"❌ FAILED: Error - {e}")
        
        # Summary
        avg_time = total_time / len(test_cases)
        print(f"\n=== SUMMARY ===")
        print(f"Total tests: {len(test_cases)}")
        print(f"Successful: {success_count}")
        print(f"Average response time: {avg_time:.2f} seconds")
        
        if avg_time < 5:
            print("✅ EXCELLENT: Response time sangat cepat!")
        elif avg_time < 10:
            print("✅ GOOD: Response time cukup cepat")
        else:
            print("⚠️  SLOW: Response time masih lambat")
        
        print(f"\n=== OPTIMASI YANG DILAKUKAN ===")
        print("✅ 1. Reduced AI timeout dari 30s ke 10s")
        print("✅ 2. Quick detection untuk pertanyaan sederhana")
        print("✅ 3. Skip multiple AI calls untuk pattern recognition")
        print("✅ 4. Direct GPS mapping tanpa OSM calls")
        print("✅ 5. Known valid BMKG codes untuk kota besar")
        
        return success_count == len(test_cases)
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_speed_optimization()
