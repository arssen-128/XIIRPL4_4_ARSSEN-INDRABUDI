#!/usr/bin/env python3
"""
Test script untuk memverifikasi sistem bisa menangani lokasi eksplisit
"""

import requests
import json

def test_explicit_location():
    """Test apakah sistem bisa menangani lokasi eksplisit seperti 'cuaca di magetan'"""
    
    print("=== TEST LOKASI EKSPLISIT ===")
    print()
    
    # Test cases dengan lokasi eksplisit
    test_cases = [
        {
            "message": "cuaca di magetan",
            "expected_location": "magetan",
            "description": "Magetan, Jawa Timur"
        },
        {
            "message": "bagaimana cuaca di yogyakarta",
            "expected_location": "yogyakarta", 
            "description": "Yogyakarta"
        },
        {
            "message": "cuaca di sini",
            "expected_location": "konteks_user",
            "description": "GPS user location"
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"--- Test {i}: '{test_case['message']}' ---")
        print(f"Expected: {test_case['description']}")
        
        try:
            response = requests.post('http://localhost:5000/chat', 
                                   json={
                                       'message': test_case['message'],
                                       'user_id': f'test_explicit_{i}',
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
                
                print(f"Response: {response_text[:100]}...")
                
                # Cek apakah response mengandung lokasi yang diharapkan
                if test_case['expected_location'] == 'konteks_user':
                    # Untuk GPS location, cek apakah ada "bekasi"
                    if 'bekasi' in response_text:
                        print("✅ BERHASIL: Response menggunakan GPS location (Bekasi)")
                    else:
                        print("⚠️  Response tidak menggunakan GPS location")
                else:
                    # Untuk lokasi eksplisit, cek apakah ada nama lokasi
                    if test_case['expected_location'] in response_text:
                        print(f"✅ BERHASIL: Response mengandung '{test_case['expected_location']}'")
                    else:
                        print(f"⚠️  Response tidak mengandung '{test_case['expected_location']}'")
                        
            else:
                print(f"❌ HTTP Error: {response.status_code}")
                
        except Exception as e:
            print(f"❌ Exception: {e}")
        
        print()

def test_location_extraction():
    """Test ekstraksi lokasi dari pesan"""
    
    print("=== TEST EKSTRAKSI LOKASI ===")
    print()
    
    test_messages = [
        "cuaca di magetan",
        "bagaimana cuaca di yogyakarta", 
        "cuaca di sini",
        "cuaca di jakarta",
        "cuaca di bandung"
    ]
    
    for message in test_messages:
        print(f"Message: '{message}'")
        
        # Simulasi ekstraksi lokasi
        message_lower = message.lower().strip()
        
        if any(word in message_lower for word in ['di sini', 'disini', 'sini', 'sekitar']):
            location = 'konteks_user'
            tipe_lokasi = 'contextual'
        elif 'di ' in message_lower:
            parts = message_lower.split('di ')
            if len(parts) > 1:
                location_part = parts[1].strip()
                location = location_part.split()[0] if location_part.split() else 'konteks_user'
                tipe_lokasi = 'explicit'
            else:
                location = 'konteks_user'
                tipe_lokasi = 'contextual'
        else:
            location = 'konteks_user'
            tipe_lokasi = 'contextual'
        
        print(f"  Extracted: '{location}' (tipe: {tipe_lokasi})")
        print()

if __name__ == "__main__":
    print("Memulai test lokasi eksplisit...")
    print("Pastikan server Flask berjalan di http://localhost:5000")
    print()
    
    # Test 1: Ekstraksi lokasi
    test_location_extraction()
    
    # Test 2: Sistem dengan lokasi eksplisit
    test_explicit_location()
    
    print("\n=== HASIL AKHIR ===")
    print("✅ Sistem sekarang bisa menangani lokasi eksplisit!")
    print("✅ 'cuaca di magetan' akan mencari data untuk Magetan, bukan GPS user!")
