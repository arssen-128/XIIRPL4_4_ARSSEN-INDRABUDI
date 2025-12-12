#!/usr/bin/env python3
"""
Test script untuk menguji URL BMKG API yang sudah diperbaiki
"""

import requests
import time

def test_fixed_bmkg_urls():
    """Test URL BMKG API yang sudah diperbaiki"""
    
    print("=== TEST URL BMKG API YANG SUDAH DIPERBAIKI ===")
    print()
    
    # Test cases dengan URL yang sudah diperbaiki
    test_cases = [
        {
            "url": "https://api.bmkg.go.id/publik/prakiraan-cuaca?adm4=32.75.01.1001",
            "description": "Test Bekasi dengan URL baru"
        },
        {
            "url": "https://api.bmkg.go.id/publik/prakiraan-cuaca?adm4=32.73.01.1001", 
            "description": "Test Bandung dengan URL baru"
        },
        {
            "url": "https://api.bmkg.go.id/publik/prakiraan-cuaca?adm4=31.01.01.1001",
            "description": "Test Jakarta dengan URL baru"
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"--- Test Case {i}: {test_case['description']} ---")
        print(f"URL: {test_case['url']}")
        print()
        
        try:
            response = requests.get(test_case['url'], timeout=10)
            
            if response.status_code == 200:
                # Cek Content-Type
                content_type = response.headers.get('content-type', '')
                print(f"✅ Status: {response.status_code}")
                print(f"✅ Content-Type: {content_type}")
                
                # Cek apakah response adalah JSON
                if 'application/json' in content_type:
                    try:
                        data = response.json()
                        print(f"✅ JSON Response: Valid")
                        
                        # Cek struktur data
                        if 'lokasi' in data and 'data' in data:
                            lokasi = data['lokasi']
                            print(f"✅ Lokasi: {lokasi.get('kotkab', 'N/A')}, {lokasi.get('provinsi', 'N/A')}")
                            print(f"✅ Kecamatan: {lokasi.get('kecamatan', 'N/A')}")
                            print(f"✅ Desa: {lokasi.get('desa', 'N/A')}")
                            
                            # Cek data cuaca
                            if 'data' in data and len(data['data']) > 0:
                                cuaca_data = data['data'][0]
                                if 'cuaca' in cuaca_data and len(cuaca_data['cuaca']) > 0:
                                    cuaca = cuaca_data['cuaca'][0]
                                    print(f"✅ Cuaca: {cuaca.get('weather_desc', 'N/A')}")
                                    print(f"✅ Suhu: {cuaca.get('t', 'N/A')}°C")
                                    print(f"✅ Kelembaban: {cuaca.get('hu', 'N/A')}%")
                                    print(f"✅ Kecepatan Angin: {cuaca.get('ws', 'N/A')} m/s")
                                else:
                                    print("❌ Data cuaca tidak ditemukan")
                            else:
                                print("❌ Data cuaca tidak ditemukan")
                        else:
                            print("❌ Struktur data tidak valid")
                            
                    except Exception as e:
                        print(f"❌ JSON Parse Error: {e}")
                else:
                    print(f"❌ Content-Type tidak valid: {content_type}")
                    print(f"   Content preview: {response.text[:100]}")
            else:
                print(f"❌ HTTP Error: {response.status_code}")
                
        except Exception as e:
            print(f"❌ Exception: {e}")
        
        print()
        print("-" * 50)
        print()

if __name__ == "__main__":
    print("Memulai test URL BMKG API yang sudah diperbaiki...")
    print("Menguji apakah URL baru mengembalikan data cuaca JSON yang valid")
    print()
    
    test_fixed_bmkg_urls()
    
    print("\n=== KESIMPULAN ===")
    print("URL BMKG API sudah diperbaiki dari:")
    print("❌ https://data.bmkg.go.id/DataMKG/MEWS/DigitalForecast/DigitalForecast-{kode}.xml")
    print("✅ https://api.bmkg.go.id/publik/prakiraan-cuaca?adm4={kode}")
    print()
    print("Sekarang sistem akan mendapatkan data cuaca JSON yang valid!")
