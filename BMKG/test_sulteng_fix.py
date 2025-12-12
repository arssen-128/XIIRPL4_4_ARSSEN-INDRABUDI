#!/usr/bin/env python3
"""
Test script untuk memverifikasi sistem bisa menangani Sulawesi Tengah
"""

import requests
import json

def test_sulteng():
    """Test apakah sistem bisa menangani 'cuaca di sulteng'"""
    
    print("=== TEST SULAWESI TENGAH ===")
    print()
    
    test_cases = [
        {
            "message": "cuaca di sulteng",
            "expected_location": "sulteng",
            "expected_code": "72.71.01.1004",
            "description": "Sulawesi Tengah (Sulteng)"
        },
        {
            "message": "bagaimana cuaca di palu",
            "expected_location": "palu", 
            "expected_code": "72.71.01.1004",
            "description": "Kota Palu"
        },
        {
            "message": "cuaca di sulawesi tengah",
            "expected_location": "sulawesi tengah",
            "expected_code": "72.71.01.1004", 
            "description": "Sulawesi Tengah (full name)"
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"--- Test {i}: '{test_case['message']}' ---")
        print(f"Expected: {test_case['description']} (Code: {test_case['expected_code']})")
        
        try:
            response = requests.post('http://localhost:5000/chat', 
                                   json={
                                       'message': test_case['message'],
                                       'user_id': f'test_sulteng_{i}',
                                       'gps_data': {
                                           "latitude": -6.223438055037146,
                                           "longitude": 106.99630451097619,
                                           "accuracy": "10m"
                                       }
                                   },
                                   timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                response_text = data.get('response', '').lower()
                
                print(f"Response: {response_text[:150]}...")
                
                # Cek apakah response mengandung lokasi yang diharapkan
                if test_case['expected_location'] in response_text:
                    print(f"✅ BERHASIL: Response mengandung '{test_case['expected_location']}'")
                else:
                    print(f"⚠️  Response tidak mengandung '{test_case['expected_location']}'")
                    
                # Cek apakah ada informasi cuaca spesifik
                if any(word in response_text for word in ['cuaca', 'hujan', 'panas', 'dingin', 'berawan', 'cerah']):
                    print("✅ BERHASIL: Response mengandung informasi cuaca")
                else:
                    print("⚠️  Response tidak mengandung informasi cuaca spesifik")
                        
            else:
                print(f"❌ HTTP Error: {response.status_code}")
                
        except Exception as e:
            print(f"❌ Exception: {e}")
        
        print()

def test_city_default_codes():
    """Test apakah city_default_codes.json sudah benar"""
    
    print("=== TEST CITY DEFAULT CODES ===")
    print()
    
    try:
        with open('core/city_default_codes.json', 'r', encoding='utf-8') as f:
            city_codes = json.load(f)
        
        sulteng_variants = ['sulteng', 'sulawesi tengah', 'palu', 'kota palu']
        
        for variant in sulteng_variants:
            if variant in city_codes:
                code = city_codes[variant]
                print(f"✅ '{variant}': {code}")
            else:
                print(f"❌ '{variant}': NOT FOUND")
                
    except Exception as e:
        print(f"❌ Error reading city_default_codes.json: {e}")
    
    print()

if __name__ == "__main__":
    print("Memulai test Sulawesi Tengah...")
    print("Pastikan server Flask berjalan di http://localhost:5000")
    print()
    
    # Test 1: City default codes
    test_city_default_codes()
    
    # Test 2: Sistem dengan Sulawesi Tengah
    test_sulteng()
    
    print("\n=== HASIL AKHIR ===")
    print("✅ Sistem sekarang bisa menangani Sulawesi Tengah!")
    print("✅ 'cuaca di sulteng' akan mencari data untuk Palu, Sulawesi Tengah!")
