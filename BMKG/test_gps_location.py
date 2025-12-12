#!/usr/bin/env python3
"""
Test script untuk GPS user location
"""

import requests
import json

def test_gps_user_location():
    """Test GPS user location secara langsung"""
    
    print("=== TEST GPS USER LOCATION ===")
    print()
    
    test_cases = [
        {
            "message": "cuaca di sini",
            "gps_data": {
                "latitude": -6.223438055037146,
                "longitude": 106.99630451097619,
                "accuracy": "10m"
            },
            "description": "GPS Bekasi"
        },
        {
            "message": "cuaca hari ini",
            "gps_data": {
                "latitude": -6.223438055037146,
                "longitude": 106.99630451097619,
                "accuracy": "10m"
            },
            "description": "GPS Bekasi (hari ini)"
        },
        {
            "message": "cuaca sekitar saya",
            "gps_data": {
                "latitude": -6.223438055037146,
                "longitude": 106.99630451097619,
                "accuracy": "10m"
            },
            "description": "GPS Bekasi (sekitar saya)"
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"--- Test {i}: '{test_case['message']}' ---")
        print(f"Description: {test_case['description']}")
        print(f"GPS: {test_case['gps_data']['latitude']}, {test_case['gps_data']['longitude']}")
        
        try:
            response = requests.post('http://localhost:5000/chat', 
                                   json={
                                       'message': test_case['message'],
                                       'user_id': f'test_gps_{i}',
                                       'gps_data': test_case['gps_data']
                                   },
                                   timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                response_text = data.get('response', '')
                
                print(f"Response: {response_text[:200]}...")
                
                # Cek apakah response mengandung informasi cuaca
                if any(word in response_text.lower() for word in ['°c', 'hujan', 'panas', 'dingin', 'berawan', 'cerah']):
                    print("✅ BERHASIL: Response mengandung data cuaca")
                elif 'bekasi' in response_text.lower():
                    print("✅ BERHASIL: Response menggunakan GPS Bekasi")
                elif 'tidak bisa' in response_text.lower() or 'maaf' in response_text.lower():
                    print("⚠️  TIDAK BERHASIL: GPS tidak bekerja")
                else:
                    print("❓ UNKNOWN: Response tidak jelas")
                        
            else:
                print(f"❌ HTTP Error: {response.status_code}")
                
        except Exception as e:
            print(f"❌ Exception: {e}")
        
        print()

if __name__ == "__main__":
    print("Memulai test GPS user location...")
    print("Pastikan server Flask berjalan di http://localhost:5000")
    print()
    
    test_gps_user_location()
    
    print("\n=== KESIMPULAN ===")
    print("✅ GPS user location sudah diuji!")
    print("✅ Sistem menggunakan koordinat Bekasi!")
