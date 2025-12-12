#!/usr/bin/env python3
"""
Test script untuk mencari kode wilayah yang benar untuk Kabupaten Bandung
"""

import requests
import time

def test_bandung_codes():
    """Test berbagai kode wilayah untuk Bandung"""
    
    print("=== TEST KODE WILAYAH BANDUNG ===")
    print()
    
    # Kode wilayah yang mungkin untuk Bandung
    test_codes = [
        "32.73.01.1001",  # Kota Bandung
        "32.04.01.1001",  # Kabupaten Bandung (yang gagal)
        "32.04.01.1002",  # Alternatif Kabupaten Bandung
        "32.04.01.1003",  # Alternatif Kabupaten Bandung
        "32.04.01.1004",  # Alternatif Kabupaten Bandung
        "32.04.01.1005",  # Alternatif Kabupaten Bandung
        "32.04.01.1006",  # Alternatif Kabupaten Bandung
        "32.04.01.1007",  # Alternatif Kabupaten Bandung
        "32.04.01.1008",  # Alternatif Kabupaten Bandung
        "32.04.01.1009",  # Alternatif Kabupaten Bandung
        "32.04.01.1010",  # Alternatif Kabupaten Bandung
        "32.04.02.1001",  # Alternatif Kabupaten Bandung
        "32.04.02.1002",  # Alternatif Kabupaten Bandung
        "32.04.03.1001",  # Alternatif Kabupaten Bandung
        "32.04.03.1002",  # Alternatif Kabupaten Bandung
    ]
    
    valid_codes = []
    
    for code in test_codes:
        print(f"Testing kode: {code}")
        
        try:
            url = f"https://data.bmkg.go.id/DataMKG/MEWS/DigitalForecast/DigitalForecast-{code}.xml"
            response = requests.get(url, timeout=5)
            
            if response.status_code == 200:
                print(f"✅ VALID: {code}")
                valid_codes.append(code)
            else:
                print(f"❌ INVALID: {code} (HTTP {response.status_code})")
                
        except Exception as e:
            print(f"❌ ERROR: {code} - {e}")
        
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
        print("❌ Tidak ada kode wilayah yang valid untuk Kabupaten Bandung")
    
    return valid_codes

if __name__ == "__main__":
    print("Memulai test kode wilayah Bandung...")
    print("Mencari kode wilayah yang valid untuk Kabupaten Bandung...")
    print()
    
    valid_codes = test_bandung_codes()
    
    print("\n=== KESIMPULAN ===")
    if valid_codes:
        print("✅ Ditemukan kode wilayah yang valid!")
        print("✅ Sistem disambiguation bisa diperbaiki!")
    else:
        print("❌ Tidak ada kode wilayah yang valid untuk Kabupaten Bandung")
        print("❌ Perlu mencari alternatif atau menghapus dari disambiguation")
