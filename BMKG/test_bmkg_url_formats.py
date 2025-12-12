#!/usr/bin/env python3
"""
Test script untuk mencari format URL BMKG API yang benar
"""

import requests
import time

def test_bmkg_url_formats():
    """Test berbagai format URL BMKG API"""
    
    print("=== TEST FORMAT URL BMKG API ===")
    print()
    
    # Format URL yang mungkin untuk BMKG API
    test_urls = [
        # Format lama (yang kita gunakan)
        "https://data.bmkg.go.id/DataMKG/MEWS/DigitalForecast/DigitalForecast-32.73.01.1001.xml",
        
        # Format alternatif 1
        "https://data.bmkg.go.id/DataMKG/MEWS/DigitalForecast/DigitalForecast-3273011001.xml",
        
        # Format alternatif 2
        "https://data.bmkg.go.id/DataMKG/MEWS/DigitalForecast/DigitalForecast_32.73.01.1001.xml",
        
        # Format alternatif 3
        "https://data.bmkg.go.id/DataMKG/MEWS/DigitalForecast/DigitalForecast_3273011001.xml",
        
        # Format alternatif 4
        "https://data.bmkg.go.id/DataMKG/MEWS/DigitalForecast/32.73.01.1001.xml",
        
        # Format alternatif 5
        "https://data.bmkg.go.id/DataMKG/MEWS/DigitalForecast/3273011001.xml",
        
        # Format alternatif 6
        "https://data.bmkg.go.id/DataMKG/MEWS/DigitalForecast/DigitalForecast-32.73.01.1001.json",
        
        # Format alternatif 7
        "https://data.bmkg.go.id/DataMKG/MEWS/DigitalForecast/DigitalForecast-32.73.01.1001",
        
        # Format alternatif 8
        "https://data.bmkg.go.id/DataMKG/MEWS/DigitalForecast/DigitalForecast-32.73.01.1001/",
        
        # Format alternatif 9
        "https://data.bmkg.go.id/DataMKG/MEWS/DigitalForecast/DigitalForecast-32.73.01.1001/data.xml",
        
        # Format alternatif 10
        "https://data.bmkg.go.id/DataMKG/MEWS/DigitalForecast/DigitalForecast-32.73.01.1001/data.json",
    ]
    
    valid_urls = []
    
    for url in test_urls:
        print(f"Testing URL: {url}")
        
        try:
            response = requests.get(url, timeout=5)
            
            if response.status_code == 200:
                # Cek apakah response adalah XML atau JSON
                content_type = response.headers.get('content-type', '')
                content_preview = response.text[:100]
                
                if 'xml' in content_type or content_preview.startswith('<?xml'):
                    print(f"✅ VALID XML: {url}")
                    valid_urls.append(url)
                elif 'json' in content_type or content_preview.startswith('{'):
                    print(f"✅ VALID JSON: {url}")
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
        print("❌ Tidak ada URL yang valid!")
        print("❌ BMKG API mungkin tidak tersedia atau format URL berubah!")
    
    return valid_urls

if __name__ == "__main__":
    print("Memulai test format URL BMKG API...")
    print("Mencari format URL yang benar untuk BMKG API...")
    print()
    
    valid_urls = test_bmkg_url_formats()
    
    print("\n=== KESIMPULAN ===")
    if valid_urls:
        print("✅ Ditemukan format URL yang benar!")
        print("✅ Sistem bisa diperbaiki!")
    else:
        print("❌ Tidak ada format URL yang benar!")
        print("❌ BMKG API mungkin tidak tersedia atau berubah!")
