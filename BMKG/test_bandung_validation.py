#!/usr/bin/env python3
"""
Test script untuk memverifikasi validasi kode wilayah Bandung
"""

import requests
import time

def test_bandung_validation():
    """Test validasi kode wilayah Bandung secara langsung"""
    
    print("=== TEST VALIDASI KODE WILAYAH BANDUNG ===")
    print()
    
    # Kode wilayah Bandung
    bandung_codes = [
        "32.73.01.1001",  # Kota Bandung
        "32.04.01.1001",  # Kabupaten Bandung
    ]
    
    for code in bandung_codes:
        print(f"Testing validasi kode: {code}")
        
        try:
            url = f"https://data.bmkg.go.id/DataMKG/MEWS/DigitalForecast/DigitalForecast-{code}.xml"
            response = requests.get(url, timeout=5)
            
            if response.status_code == 200:
                print(f"✅ VALID: {code}")
            else:
                print(f"❌ INVALID: {code} (HTTP {response.status_code})")
                
        except Exception as e:
            print(f"❌ ERROR: {code} - {e}")
        
        time.sleep(0.5)
    
    print()
    
    # Test dengan sistem validasi
    print("--- Test dengan sistem validasi ---")
    
    try:
        from core.location_disambiguation_handler import LocationDisambiguationSystem
        
        disambiguation_system = LocationDisambiguationSystem()
        
        for code in bandung_codes:
            print(f"Testing dengan sistem validasi: {code}")
            is_valid = disambiguation_system.validate_bmkg_code(code)
            print(f"Hasil validasi: {'✅ VALID' if is_valid else '❌ INVALID'}")
            time.sleep(0.5)
            
    except Exception as e:
        print(f"❌ Error testing sistem validasi: {e}")

if __name__ == "__main__":
    print("Memulai test validasi kode wilayah Bandung...")
    print()
    
    test_bandung_validation()
    
    print("\n=== KESIMPULAN ===")
    print("✅ Validasi kode wilayah Bandung sudah diuji!")
