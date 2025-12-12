#!/usr/bin/env python3
"""
Test script untuk debug GPS processing
"""

import requests
import json

def test_gps_processing():
    """Test GPS processing secara detail"""
    
    print("=== TEST GPS PROCESSING ===")
    print()
    
    # Test dengan GPS data yang sama seperti user
    gps_data = {
        "latitude": -6.223438055037146,
        "longitude": 106.99630451097619,
        "accuracy": "10m"
    }
    
    print(f"GPS Data: {gps_data}")
    print()
    
    # Test 1: Cek apakah GPS data diterima
    try:
        response = requests.post('http://localhost:5000/chat', 
                               json={
                                   'message': 'cuaca di sini',
                                   'user_id': 'test_gps_user',
                                   'gps_data': gps_data
                               },
                               timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Request berhasil")
            print(f"Response: {data.get('response', 'No response')[:200]}...")
            print()
            
            # Cek apakah ada error atau warning
            if 'error' in data:
                print(f"❌ Error dalam response: {data['error']}")
            
            return True
        else:
            print(f"❌ HTTP Error: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Exception: {e}")
        return False

def test_direct_coordinate_mapping():
    """Test mapping koordinat langsung"""
    
    print("=== TEST DIRECT COORDINATE MAPPING ===")
    print()
    
    # Koordinat user
    lat = -6.223438055037146
    lon = 106.99630451097619
    
    print(f"Koordinat: {lat}, {lon}")
    print()
    
    # Test range Bekasi
    bekasi_range = {
        'lat_min': -6.35,
        'lat_max': -6.1,
        'lon_min': 106.9,
        'lon_max': 107.3
    }
    
    print(f"Range Bekasi: {bekasi_range}")
    
    in_bekasi = (bekasi_range['lat_min'] <= lat <= bekasi_range['lat_max'] and 
                 bekasi_range['lon_min'] <= lon <= bekasi_range['lon_max'])
    
    print(f"Koordinat masuk Bekasi: {in_bekasi}")
    print()
    
    # Test range Jakarta (baru)
    jakarta_range = {
        'lat_min': -6.4,
        'lat_max': -6.15,
        'lon_min': 106.7,
        'lon_max': 106.85
    }
    
    print(f"Range Jakarta: {jakarta_range}")
    
    in_jakarta = (jakarta_range['lat_min'] <= lat <= jakarta_range['lat_max'] and 
                  jakarta_range['lon_min'] <= lon <= jakarta_range['lon_max'])
    
    print(f"Koordinat masuk Jakarta: {in_jakarta}")
    print()
    
    if in_bekasi and not in_jakarta:
        print("✅ Koordinat akan diarahkan ke Bekasi")
        return True
    elif in_jakarta and not in_bekasi:
        print("❌ Koordinat akan diarahkan ke Jakarta")
        return False
    else:
        print("⚠️  Koordinat ambigu")
        return False

if __name__ == "__main__":
    print("Memulai test GPS processing...")
    print()
    
    # Test 1: Direct coordinate mapping
    mapping_ok = test_direct_coordinate_mapping()
    print()
    
    # Test 2: GPS processing
    gps_ok = test_gps_processing()
    print()
    
    print("=== HASIL AKHIR ===")
    if mapping_ok and gps_ok:
        print("✅ GPS processing berfungsi dengan benar")
    else:
        print("❌ Ada masalah dengan GPS processing")
