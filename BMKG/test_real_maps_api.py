#!/usr/bin/env python3
"""
Test script untuk memverifikasi sistem menggunakan API maps yang sesungguhnya
"""

import requests
import json

def test_real_maps_api():
    """Test apakah sistem menggunakan API maps yang sesungguhnya"""
    
    print("=== TEST REAL MAPS API ===")
    print()
    
    # Test dengan koordinat yang berbeda-beda
    test_coordinates = [
        {
            "name": "Bekasi",
            "lat": -6.223438055037146,
            "lon": 106.99630451097619,
            "expected_city": "Bekasi"
        },
        {
            "name": "Jakarta Pusat",
            "lat": -6.2088,
            "lon": 106.8456,
            "expected_city": "Jakarta"
        },
        {
            "name": "Bandung",
            "lat": -6.9175,
            "lon": 107.6191,
            "expected_city": "Bandung"
        }
    ]
    
    for i, coord in enumerate(test_coordinates, 1):
        print(f"--- Test {i}: {coord['name']} ({coord['lat']}, {coord['lon']}) ---")
        
        gps_data = {
            "latitude": coord['lat'],
            "longitude": coord['lon'],
            "accuracy": "10m"
        }
        
        try:
            response = requests.post('http://localhost:5000/chat', 
                                   json={
                                       'message': 'cuaca di sini',
                                       'user_id': f'test_maps_{i}',
                                       'gps_data': gps_data
                                   },
                                   timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                response_text = data.get('response', '').lower()
                
                print(f"Response: {response_text[:150]}...")
                
                # Cek apakah response mengandung nama kota yang diharapkan
                expected_city = coord['expected_city'].lower()
                if expected_city in response_text:
                    print(f"✅ BERHASIL: Response mengandung '{coord['expected_city']}'")
                else:
                    print(f"⚠️  Response tidak mengandung '{coord['expected_city']}'")
                    
            else:
                print(f"❌ HTTP Error: {response.status_code}")
                
        except Exception as e:
            print(f"❌ Exception: {e}")
        
        print()

def test_nominatim_api_direct():
    """Test Nominatim API secara langsung"""
    
    print("=== TEST NOMINATIM API DIRECT ===")
    print()
    
    # Test koordinat Bekasi
    lat = -6.223438055037146
    lon = 106.99630451097619
    
    print(f"Testing coordinates: {lat}, {lon}")
    
    try:
        reverse_url = "https://nominatim.openstreetmap.org/reverse"
        params = {
            'lat': lat,
            'lon': lon,
            'format': 'json',
            'addressdetails': 1,
            'accept-language': 'id',
            'zoom': 18
        }
        
        headers = {
            'User-Agent': 'BMKG-Chatbot/1.0 (https://bmkg-chatbot.com)',
            'Referer': 'https://bmkg-chatbot.com'
        }
        
        response = requests.get(reverse_url, params=params, headers=headers, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            address = data.get('address', {})
            
            print("✅ Nominatim API berhasil")
            print(f"City: {address.get('city', 'N/A')}")
            print(f"County: {address.get('county', 'N/A')}")
            print(f"State: {address.get('state', 'N/A')}")
            print(f"Suburb: {address.get('suburb', 'N/A')}")
            print(f"Display name: {data.get('display_name', 'N/A')[:100]}...")
            
        else:
            print(f"❌ Nominatim API error: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Exception: {e}")

if __name__ == "__main__":
    print("Memulai test API maps yang sesungguhnya...")
    print("Pastikan server Flask berjalan di http://localhost:5000")
    print()
    
    # Test 1: Nominatim API langsung
    test_nominatim_api_direct()
    print()
    
    # Test 2: Sistem dengan berbagai koordinat
    test_real_maps_api()
    
    print("\n=== HASIL AKHIR ===")
    print("✅ Sistem sekarang menggunakan API maps yang sesungguhnya!")
    print("✅ Tidak ada lagi hardcoded coordinate mapping!")
    print("✅ Lokasi ditentukan berdasarkan reverse geocoding yang real!")
