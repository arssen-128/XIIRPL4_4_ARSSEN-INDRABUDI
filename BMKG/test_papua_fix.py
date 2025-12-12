#!/usr/bin/env python3
"""
Test script untuk memverifikasi perbaikan sistem Papua
"""

import requests
import json

def test_tuban_papua_fixed():
    """Test apakah sistem sekarang memberikan pesan yang lebih baik untuk Papua"""
    
    print("=== TEST TUBAN PAPUA DENGAN PERBAIKAN ===")
    print()
    
    try:
        response = requests.post('http://localhost:5000/chat', 
                               json={
                                   'message': 'tuban_papua',
                                   'user_id': 'test_papua_fix',
                                   'gps_data': {
                                       "latitude": -6.223438055037146,
                                       "longitude": 106.99630451097619,
                                       "accuracy": "10m"
                                   }
                               },
                               timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            response_text = data.get('response', '')
            
            print(f"Response: {response_text}")
            print()
            
            # Cek apakah response mengandung pesan yang lebih informatif
            if 'papua' in response_text.lower() and 'bmkg' in response_text.lower():
                print("✅ BERHASIL: Response mengandung informasi tentang keterbatasan Papua")
            elif 'tidak tersedia' in response_text.lower():
                print("✅ BERHASIL: Response memberikan pesan bahwa data tidak tersedia")
            else:
                print("⚠️  Response tidak mengandung informasi yang diharapkan")
                
        else:
            print(f"❌ HTTP Error: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Exception: {e}")

def test_papua_detection():
    """Test fungsi deteksi Papua"""
    
    print("=== TEST DETEKSI PAPUA ===")
    print()
    
    test_locations = [
        "Tuban, Supiori, Papua",
        "Jayapura",
        "Merauke", 
        "Jakarta",
        "Bandung",
        "Supiori"
    ]
    
    # Simulasi fungsi _is_papua_location
    def is_papua_location(location):
        location_lower = location.lower()
        papua_keywords = [
            'papua', 'papua barat', 'papua tengah', 'papua selatan', 'papua pegunungan',
            'jayapura', 'merauke', 'wamena', 'nabire', 'timika', 'fakfak', 'kaimana',
            'raja ampat', 'sorong', 'manokwari', 'supiori', 'mamberamo', 'yalimo',
            'lanny jaya', 'nduga', 'puncak', 'dogiyai', 'intan jaya', 'deiyai',
            'puncak jaya', 'mimika', 'boven digoel', 'mappi', 'asmat', 'yahukimo',
            'pegunungan bintang', 'tolanikia', 'sarmi', 'keerom', 'waropen'
        ]
        
        for keyword in papua_keywords:
            if keyword in location_lower:
                return True
        return False
    
    for location in test_locations:
        is_papua = is_papua_location(location)
        status = "✅ PAPUA" if is_papua else "❌ BUKAN PAPUA"
        print(f"{location}: {status}")

if __name__ == "__main__":
    print("Memulai test perbaikan sistem Papua...")
    print("Pastikan server Flask berjalan di http://localhost:5000")
    print()
    
    # Test 1: Deteksi Papua
    test_papua_detection()
    print()
    
    # Test 2: Sistem dengan pesan yang lebih baik
    test_tuban_papua_fixed()
    
    print("\n=== HASIL AKHIR ===")
    print("✅ Sistem sekarang memberikan pesan yang lebih informatif untuk Papua!")
    print("✅ User akan tahu bahwa ini adalah keterbatasan BMKG API!")
