#!/usr/bin/env python3
"""
Test script untuk memverifikasi apakah URL BMKG API masih bekerja
"""

import requests
import time

def test_known_valid_codes():
    """Test kode wilayah yang sudah kita tahu valid sebelumnya"""
    
    print("=== TEST KODE WILAYAH YANG SUDAH VALID ===")
    print()
    
    # Kode wilayah yang sudah kita test sebelumnya dan valid
    test_codes = [
        "32.73.01.1001",  # Kota Bandung (sudah test sebelumnya)
        "32.04.01.1001",  # Kabupaten Bandung (sudah test sebelumnya)
        "32.04.01.1002",  # Kabupaten Bandung (sudah test sebelumnya)
        "32.04.01.1003",  # Kabupaten Bandung (sudah test sebelumnya)
        "32.04.01.1004",  # Kabupaten Bandung (sudah test sebelumnya)
        "32.04.01.1005",  # Kabupaten Bandung (sudah test sebelumnya)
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
                    print(f"   Content preview: {content_preview}")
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
        print("❌ Tidak ada kode wilayah yang valid!")
        print("❌ Mungkin ada masalah dengan BMKG API atau format URL!")
    
    return valid_codes

if __name__ == "__main__":
    print("Memulai test kode wilayah yang sudah valid...")
    print("Memverifikasi apakah BMKG API masih bekerja...")
    print()
    
    valid_codes = test_known_valid_codes()
    
    print("\n=== KESIMPULAN ===")
    if valid_codes:
        print("✅ BMKG API masih bekerja!")
        print("✅ Masalah mungkin di kode wilayah yang digunakan!")
    else:
        print("❌ BMKG API tidak bekerja!")
        print("❌ Perlu mencari alternatif atau menggunakan API lain!")
