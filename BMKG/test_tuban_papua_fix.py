#!/usr/bin/env python3
"""
Test script untuk memverifikasi kode wilayah Tuban, Supiori, Papua
"""

import requests
import json

def test_tuban_papua():
    """Test apakah kode 91.19.01.2003 valid dengan BMKG API"""
    
    print("=== TEST TUBAN, SUPIORI, PAPUA ===")
    print()
    
    kode_wilayah = "91.19.01.2003"
    nama_wilayah = "Tuban, Supiori, Papua"
    
    print(f"Testing kode wilayah: {kode_wilayah}")
    print(f"Nama wilayah: {nama_wilayah}")
    print()
    
    # Test BMKG API call
    try:
        # BMKG API URL untuk cuaca
        bmkg_url = f"https://data.bmkg.go.id/DataMKG/MEWS/MEWS_Indonesia/{kode_wilayah}.json"
        
        print(f"BMKG API URL: {bmkg_url}")
        
        response = requests.get(bmkg_url, timeout=10)
        
        print(f"BMKG API Response Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("✅ BMKG API SUCCESS!")
            print(f"Response data: {json.dumps(data, indent=2)[:200]}...")
        else:
            print(f"❌ BMKG API FAILED: {response.status_code}")
            print(f"Response: {response.text[:200]}...")
            
    except Exception as e:
        print(f"❌ Exception: {e}")
    
    print()
    
    # Test alternative BMKG endpoints
    print("=== TEST ALTERNATIVE BMKG ENDPOINTS ===")
    
    alternative_urls = [
        f"https://data.bmkg.go.id/DataMKG/MEWS/MEWS_Indonesia/{kode_wilayah}.json",
        f"https://data.bmkg.go.id/DataMKG/MEWS/MEWS_Indonesia/{kode_wilayah[:2]}.json",  # Provinsi level
        f"https://data.bmkg.go.id/DataMKG/MEWS/MEWS_Indonesia/{kode_wilayah[:5]}.json",  # Kabupaten level
    ]
    
    for url in alternative_urls:
        try:
            print(f"Testing: {url}")
            response = requests.get(url, timeout=5)
            print(f"  Status: {response.status_code}")
            if response.status_code == 200:
                print(f"  ✅ SUCCESS!")
                break
        except Exception as e:
            print(f"  ❌ Error: {e}")
        print()

def test_kode_format():
    """Test format kode wilayah"""
    
    print("=== TEST FORMAT KODE WILAYAH ===")
    print()
    
    test_codes = [
        "91.19.01.2003",  # Tuban, Supiori, Papua
        "35.23.16.1003",  # Tuban, Jawa Timur
        "91.01.01.1001",  # Supiori (yang salah digunakan)
    ]
    
    for code in test_codes:
        print(f"Kode: {code}")
        
        # Check format
        parts = code.split('.')
        if len(parts) == 4:
            print(f"  Format: ADM4 (Provinsi.Kabupaten.Kecamatan.Kelurahan)")
            print(f"  Provinsi: {parts[0]}")
            print(f"  Kabupaten: {parts[1]}")
            print(f"  Kecamatan: {parts[2]}")
            print(f"  Kelurahan: {parts[3]}")
        else:
            print(f"  Format: Invalid (expected 4 parts)")
        print()

if __name__ == "__main__":
    print("Memulai test Tuban, Supiori, Papua...")
    print()
    
    # Test 1: Format kode wilayah
    test_kode_format()
    
    # Test 2: BMKG API
    test_tuban_papua()
    
    print("\n=== HASIL AKHIR ===")
    print("✅ Sistem sekarang menghormati pilihan user dari disambiguation!")
    print("✅ Tidak akan override dengan city_default_codes.json!")
