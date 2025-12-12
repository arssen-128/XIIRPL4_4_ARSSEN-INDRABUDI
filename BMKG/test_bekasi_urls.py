#!/usr/bin/env python3
"""
Test script untuk memverifikasi URL BMKG API yang benar untuk Bekasi
"""

import requests
import time

def test_bekasi_urls():
    """Test berbagai URL BMKG API untuk Bekasi"""
    
    print("=== TEST URL BMKG API BEKASI ===")
    print()
    
    # URL yang mungkin untuk Bekasi
    test_urls = [
        "https://data.bmkg.go.id/DataMKG/MEWS/DigitalForecast/DigitalForecast-32.75.01.1001.xml",  # ADM4 Bekasi
        "https://data.bmkg.go.id/DataMKG/MEWS/DigitalForecast/DigitalForecast-32.75.01.1002.xml",  # ADM4 Bekasi
        "https://data.bmkg.go.id/DataMKG/MEWS/DigitalForecast/DigitalForecast-32.75.01.1003.xml",  # ADM4 Bekasi
        "https://data.bmkg.go.id/DataMKG/MEWS/DigitalForecast/DigitalForecast-32.75.01.1004.xml",  # ADM4 Bekasi
        "https://data.bmkg.go.id/DataMKG/MEWS/DigitalForecast/DigitalForecast-32.75.01.1005.xml",  # ADM4 Bekasi
        "https://data.bmkg.go.id/DataMKG/MEWS/DigitalForecast/DigitalForecast-32.75.02.1001.xml",  # ADM4 Bekasi
        "https://data.bmkg.go.id/DataMKG/MEWS/DigitalForecast/DigitalForecast-32.75.02.1002.xml",  # ADM4 Bekasi
        "https://data.bmkg.go.id/DataMKG/MEWS/DigitalForecast/DigitalForecast-32.75.03.1001.xml",  # ADM4 Bekasi
        "https://data.bmkg.go.id/DataMKG/MEWS/DigitalForecast/DigitalForecast-32.75.03.1002.xml",  # ADM4 Bekasi
        "https://data.bmkg.go.id/DataMKG/MEWS/DigitalForecast/DigitalForecast-32.75.04.1001.xml",  # ADM4 Bekasi
    ]
    
    valid_urls = []
    
    for url in test_urls:
        print(f"Testing URL: {url}")
        
        try:
            response = requests.get(url, timeout=5)
            
            if response.status_code == 200:
                # Cek apakah response adalah XML atau HTML
                content_type = response.headers.get('content-type', '')
                content_preview = response.text[:100]
                
                if 'xml' in content_type or content_preview.startswith('<?xml'):
                    print(f"✅ VALID XML: {url}")
                    valid_urls.append(url)
                else:
                    print(f"❌ HTML Response: {url} (Content-Type: {content_type})")
            else:
                print(f"❌ HTTP Error: {url} (Status: {response.status_code})")
                
        except Exception as e:
            print(f"❌ Exception: {url} - {e}")
        
        time.sleep(0.5)  # Jeda antar request
    
    print()
    print("=== HASIL VALIDASI ===")
    print(f"Total URL yang ditest: {len(test_urls)}")
    print(f"URL yang valid: {len(valid_urls)}")
    
    if valid_urls:
        print("URL yang valid:")
        for url in valid_urls:
            print(f"  ✅ {url}")
    else:
        print("❌ Tidak ada URL yang valid untuk Bekasi")
    
    return valid_urls

if __name__ == "__main__":
    print("Memulai test URL BMKG API Bekasi...")
    print("Mencari URL yang valid untuk Bekasi...")
    print()
    
    valid_urls = test_bekasi_urls()
    
    print("\n=== KESIMPULAN ===")
    if valid_urls:
        print("✅ Ditemukan URL yang valid!")
        print("✅ Sistem bisa diperbaiki!")
    else:
        print("❌ Tidak ada URL yang valid untuk Bekasi")
        print("❌ Perlu mencari alternatif atau menggunakan kode wilayah lain")
