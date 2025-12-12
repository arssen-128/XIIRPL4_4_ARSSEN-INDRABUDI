#!/usr/bin/env python3
"""
Test script untuk mencari kode wilayah yang benar untuk Bekasi
"""

import requests
import time

def test_bekasi_codes():
    """Test berbagai kode wilayah untuk Bekasi"""
    
    print("=== TEST KODE WILAYAH BEKASI ===")
    print()
    
    # Kode wilayah yang mungkin untuk Bekasi
    test_codes = [
        "32.75.01.1001",  # Kota Bekasi (dari 32.75)
        "32.75.01.1002",  # Kota Bekasi
        "32.75.01.1003",  # Kota Bekasi
        "32.75.01.1004",  # Kota Bekasi
        "32.75.01.1005",  # Kota Bekasi
        "32.16.01.2001",  # Kabupaten Bekasi (dari city_default_codes.json)
        "32.16.01.2002",  # Kabupaten Bekasi
        "32.16.01.2003",  # Kabupaten Bekasi
        "32.16.01.2004",  # Kabupaten Bekasi
        "32.16.01.2005",  # Kabupaten Bekasi
        "32.16.02.2001",  # Kabupaten Bekasi
        "32.16.02.2002",  # Kabupaten Bekasi
        "32.16.03.2001",  # Kabupaten Bekasi
        "32.16.03.2002",  # Kabupaten Bekasi
        "32.16.04.2001",  # Kabupaten Bekasi
    ]
    
    valid_codes = []
    
    for code in test_codes:
        print(f"Testing kode: {code}")
        
        try:
            url = f"https://data.bmkg.go.id/DataMKG/MEWS/DigitalForecast/DigitalForecast-{code}.xml"
            response = requests.get(url, timeout=5)
            
            if response.status_code == 200:
                # Cek apakah response adalah XML atau HTML
                content_type = response.headers.get('content-type', '')
                content_preview = response.text[:100]
                
                if 'xml' in content_type or content_preview.startswith('<?xml'):
                    print(f"✅ VALID XML: {code}")
                    valid_codes.append(code)
                else:
                    print(f"❌ HTML Response: {code} (Content-Type: {content_type})")
            else:
                print(f"❌ HTTP Error: {code} (Status: {response.status_code})")
                
        except Exception as e:
            print(f"❌ Exception: {code} - {e}")
        
        time.sleep(0.5)  # Jeda antar request
    
    print()
    print("=== HASIL VALIDASI ===")
    print(f"Total kode yang ditest: {len(test_codes)}")
    print(f"Kode yang valid: {len(valid_codes)}")
    
    if valid_codes:
        print("Kode wilayah yang valid:")
        for code in valid_codes:
            print(f"  ✅ {code}")
    else:
        print("❌ Tidak ada kode wilayah yang valid untuk Bekasi")
    
    return valid_codes

if __name__ == "__main__":
    print("Memulai test kode wilayah Bekasi...")
    print("Mencari kode wilayah yang valid untuk Bekasi...")
    print()
    
    valid_codes = test_bekasi_codes()
    
    print("\n=== KESIMPULAN ===")
    if valid_codes:
        print("✅ Ditemukan kode wilayah yang valid!")
        print("✅ Sistem bisa diperbaiki!")
    else:
        print("❌ Tidak ada kode wilayah yang valid untuk Bekasi")
        print("❌ Perlu mencari alternatif atau menggunakan kode wilayah lain")
