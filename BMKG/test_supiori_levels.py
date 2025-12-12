#!/usr/bin/env python3
"""
Test script untuk memverifikasi kode wilayah Supiori di berbagai level
"""

import requests
import json

def test_supiori_levels():
    """Test berbagai level kode wilayah Supiori"""
    
    print("=== TEST SUPIORI DI BERBAGAI LEVEL ===")
    print()
    
    test_codes = [
        ("91.19.01.2003", "Fanindi, Supiori Selatan", "ADM4 - Kelurahan"),
        ("91.19.01", "Supiori Selatan", "ADM3 - Kecamatan"),
        ("91.19", "Kabupaten Supiori", "ADM2 - Kabupaten"),
        ("91", "Papua", "ADM1 - Provinsi"),
    ]
    
    for code, name, level in test_codes:
        print(f"Testing: {code} - {name} ({level})")
        
        try:
            # BMKG API URL untuk cuaca
            bmkg_url = f"https://data.bmkg.go.id/DataMKG/MEWS/MEWS_Indonesia/{code}.json"
            
            response = requests.get(bmkg_url, timeout=10)
            
            print(f"  BMKG API Status: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                print(f"  ✅ SUCCESS! Data tersedia")
                print(f"  Response preview: {str(data)[:100]}...")
                return code, name, level  # Return yang pertama berhasil
            else:
                print(f"  ❌ FAILED: {response.status_code}")
                
        except Exception as e:
            print(f"  ❌ Exception: {e}")
        
        print()
    
    return None, None, None

def test_papua_alternatives():
    """Test alternatif kode wilayah Papua yang mungkin ada data"""
    
    print("=== TEST ALTERNATIF PAPUA ===")
    print()
    
    # Coba beberapa kode Papua yang mungkin ada data
    papua_codes = [
        ("91.71.01.1001", "Jayapura", "Kota Jayapura"),
        ("91.01.01.1001", "Supiori", "Kabupaten Supiori (alternatif)"),
    ]
    
    for code, name, description in papua_codes:
        print(f"Testing: {code} - {name} ({description})")
        
        try:
            bmkg_url = f"https://data.bmkg.go.id/DataMKG/MEWS/MEWS_Indonesia/{code}.json"
            response = requests.get(bmkg_url, timeout=10)
            
            print(f"  Status: {response.status_code}")
            
            if response.status_code == 200:
                print(f"  ✅ SUCCESS! Bisa digunakan sebagai fallback")
                return code, name
            else:
                print(f"  ❌ FAILED")
                
        except Exception as e:
            print(f"  ❌ Exception: {e}")
        
        print()
    
    return None, None

if __name__ == "__main__":
    print("Memulai test Supiori di berbagai level...")
    print()
    
    # Test 1: Berbagai level Supiori
    working_code, working_name, working_level = test_supiori_levels()
    
    if working_code:
        print(f"✅ FOUND WORKING CODE: {working_code} - {working_name} ({working_level})")
    else:
        print("❌ Tidak ada level Supiori yang bekerja")
        
        # Test 2: Alternatif Papua
        alt_code, alt_name = test_papua_alternatives()
        
        if alt_code:
            print(f"✅ FOUND ALTERNATIVE: {alt_code} - {alt_name}")
        else:
            print("❌ Tidak ada alternatif Papua yang bekerja")
    
    print("\n=== REKOMENDASI ===")
    print("1. Gunakan kode level yang lebih tinggi jika ADM4 tidak ada")
    print("2. Implementasikan fallback ke provinsi/kabupaten terdekat")
    print("3. Berikan pesan yang lebih informatif kepada user")
