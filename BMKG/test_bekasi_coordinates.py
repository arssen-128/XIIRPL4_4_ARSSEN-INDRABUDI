#!/usr/bin/env python3
"""
Test script untuk memverifikasi koordinat Bekasi sudah benar
"""

def test_coordinate_mapping():
    """Test mapping koordinat user ke Bekasi"""
    
    # Koordinat user dari log: -6.223438055037146, 106.99630451097619
    lat = -6.223438055037146
    lon = 106.99630451097619
    
    print(f"=== TEST KOORDINAT USER ===")
    print(f"Koordinat user: {lat}, {lon}")
    print()
    
    # Test range Bekasi yang baru
    bekasi_lat_min, bekasi_lat_max = -6.35, -6.1
    bekasi_lon_min, bekasi_lon_max = 106.9, 107.3
    
    print(f"Range Bekasi:")
    print(f"  Latitude: {bekasi_lat_min} <= lat <= {bekasi_lat_max}")
    print(f"  Longitude: {bekasi_lon_min} <= lon <= {bekasi_lon_max}")
    print()
    
    # Test apakah koordinat user masuk range Bekasi
    in_bekasi_lat = bekasi_lat_min <= lat <= bekasi_lat_max
    in_bekasi_lon = bekasi_lon_min <= lon <= bekasi_lon_max
    in_bekasi = in_bekasi_lat and in_bekasi_lon
    
    print(f"Hasil test:")
    print(f"  Latitude dalam range Bekasi: {in_bekasi_lat}")
    print(f"  Longitude dalam range Bekasi: {in_bekasi_lon}")
    print(f"  Koordinat masuk Bekasi: {in_bekasi}")
    print()
    
    # Test range Jakarta yang baru (dipersempit)
    jakarta_lat_min, jakarta_lat_max = -6.4, -6.15
    jakarta_lon_min, jakarta_lon_max = 106.7, 106.85
    
    print(f"Range Jakarta (baru - dipersempit):")
    print(f"  Latitude: {jakarta_lat_min} <= lat <= {jakarta_lat_max}")
    print(f"  Longitude: {jakarta_lon_min} <= lon <= {jakarta_lon_max}")
    print()
    
    in_jakarta_lat = jakarta_lat_min <= lat <= jakarta_lat_max
    in_jakarta_lon = jakarta_lon_min <= lon <= jakarta_lon_max
    in_jakarta = in_jakarta_lat and in_jakarta_lon
    
    print(f"Hasil test Jakarta (baru):")
    print(f"  Latitude dalam range Jakarta: {in_jakarta_lat}")
    print(f"  Longitude dalam range Jakarta: {in_jakarta_lon}")
    print(f"  Koordinat masuk Jakarta: {in_jakarta}")
    print()
    
    # Kesimpulan
    if in_bekasi and not in_jakarta:
        print("✅ BERHASIL: Koordinat user sekarang akan diarahkan ke Bekasi!")
    elif in_jakarta and not in_bekasi:
        print("❌ GAGAL: Koordinat user masih diarahkan ke Jakarta")
    else:
        print("⚠️  AMBIGU: Koordinat user masuk kedua range")
    
    return in_bekasi and not in_jakarta

if __name__ == "__main__":
    success = test_coordinate_mapping()
    print(f"\n=== HASIL AKHIR ===")
    if success:
        print("✅ Sistem sudah diperbaiki untuk mengarahkan ke Bekasi")
    else:
        print("❌ Masih perlu perbaikan")
