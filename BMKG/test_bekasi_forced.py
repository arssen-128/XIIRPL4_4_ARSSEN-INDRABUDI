#!/usr/bin/env python3
"""
Test script untuk memaksa sistem menggunakan Bekasi
"""

import requests
import json

def test_bekasi_forced():
    """Test dengan memaksa sistem menggunakan Bekasi"""
    
    print("=== TEST BEKASI FORCED ===")
    print()
    
    # Test dengan pesan yang lebih spesifik
    test_cases = [
        "cuaca di bekasi hari ini",
        "bagaimana kondisi udara di bekasi",
        "prakiraan cuaca bekasi",
        "cuaca di sini"  # dengan GPS Bekasi
    ]
    
    gps_data = {
        "latitude": -6.223438055037146,
        "longitude": 106.99630451097619,
        "accuracy": "10m"
    }
    
    for i, message in enumerate(test_cases, 1):
        print(f"--- Test {i}: '{message}' ---")
        
        try:
            response = requests.post('http://localhost:5000/chat', 
                                   json={
                                       'message': message,
                                       'user_id': f'test_bekasi_{i}',
                                       'gps_data': gps_data
                                   },
                                   timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                response_text = data.get('response', '').lower()
                
                print(f"Response: {response_text[:100]}...")
                
                # Cek apakah response mengandung lokasi yang benar
                if 'bekasi' in response_text:
                    print("✅ BERHASIL: Response mengandung 'Bekasi'")
                elif 'gambir' in response_text:
                    print("❌ GAGAL: Response mengandung 'Gambir'")
                elif 'jakarta' in response_text:
                    print("⚠️  Response mengandung 'Jakarta'")
                else:
                    print("⚠️  Response tidak mengandung lokasi spesifik")
                    
            else:
                print(f"❌ HTTP Error: {response.status_code}")
                
        except Exception as e:
            print(f"❌ Exception: {e}")
        
        print()

if __name__ == "__main__":
    test_bekasi_forced()
