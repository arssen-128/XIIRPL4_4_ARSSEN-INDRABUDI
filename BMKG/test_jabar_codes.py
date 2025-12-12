#!/usr/bin/env python3
"""
Test script untuk mencari kode wilayah yang valid di Jawa Barat
"""

import requests
import time

def test_jabar_codes():
    """Test berbagai kode wilayah untuk Jawa Barat"""
    
    print("=== TEST KODE WILAYAH JAWA BARAT ===")
    print()
    
    # Kode wilayah yang mungkin untuk Jawa Barat
    test_codes = [
        "32.73.01.1001",  # Kota Bandung
        "32.73.01.1002",  # Kota Bandung
        "32.73.01.1003",  # Kota Bandung
        "32.73.01.1004",  # Kota Bandung
        "32.73.01.1005",  # Kota Bandung
        "32.71.01.1001",  # Kota Bogor
        "32.71.01.1002",  # Kota Bogor
        "32.71.01.1003",  # Kota Bogor
        "32.71.01.1004",  # Kota Bogor
        "32.71.01.1005",  # Kota Bogor
        "32.74.01.1001",  # Kota Cirebon
        "32.74.01.1002",  # Kota Cirebon
        "32.74.01.1003",  # Kota Cirebon
        "32.74.01.1004",  # Kota Cirebon
        "32.74.01.1005",  # Kota Cirebon
        "32.72.01.1001",  # Kota Sukabumi
        "32.72.01.1002",  # Kota Sukabumi
        "32.72.01.1003",  # Kota Sukabumi
        "32.72.01.1004",  # Kota Sukabumi
        "32.72.01.1005",  # Kota Sukabumi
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
        print("❌ Tidak ada kode wilayah yang valid untuk Jawa Barat")
    
    return valid_codes

if __name__ == "__main__":
    print("Memulai test kode wilayah Jawa Barat...")
    print("Mencari kode wilayah yang valid untuk Jawa Barat...")
    print()
    
    valid_codes = test_jabar_codes()
    
    print("\n=== KESIMPULAN ===")
    if valid_codes:
        print("✅ Ditemukan kode wilayah yang valid!")
        print("✅ Sistem bisa diperbaiki!")
    else:
        print("❌ Tidak ada kode wilayah yang valid untuk Jawa Barat")
        print("❌ Perlu mencari alternatif atau menggunakan kode wilayah lain")
