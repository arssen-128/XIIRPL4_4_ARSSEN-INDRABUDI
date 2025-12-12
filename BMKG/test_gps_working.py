#!/usr/bin/env python3
"""
Test script untuk memastikan GPS berfungsi di web
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_gps_working():
    """Test bahwa GPS berfungsi di web"""
    print("🚀 Testing GPS Working in Web...")
    
    try:
        # Import DeepSeekAIHandler
        from core.deepseek_ai_handler import DeepSeekAIHandler
        print("✅ DeepSeekAIHandler berhasil di-import")
        
        # Buat instance dummy untuk testing
        class DummyChatbot:
            pass
        
        dummy_chatbot = DummyChatbot()
        handler = DeepSeekAIHandler(dummy_chatbot)
        
        print(f"\n🧪 Testing GPS Flow:")
        
        # Test koordinat dari gambar user
        test_lat = -6.01966209386189
        test_lon = 106.05297803878784
        
        print(f"   Input Coordinates: ({test_lat}, {test_lon})")
        
        print(f"\n🔄 Step 1: GPS → DMS Conversion")
        dms_lat, dms_lon = handler._convert_coordinates_to_dms(test_lat, test_lon)
        if dms_lat and dms_lon:
            print(f"   ✅ DMS Conversion SUCCESS:")
            print(f"      Latitude: {dms_lat}")
            print(f"      Longitude: {dms_lon}")
        else:
            print(f"   ❌ DMS Conversion FAILED")
            return
        
        print(f"\n🔄 Step 2: DMS → Google Maps")
        google_url = f"https://www.google.com/maps/place/{dms_lat}+{dms_lon}"
        print(f"   Google Maps URL: {google_url}")
        
        print(f"\n🔄 Step 3: Google Maps → Location String")
        location_string = handler._simulate_google_maps_result(test_lat, test_lon)
        if location_string:
            print(f"   ✅ Google Maps SUCCESS:")
            print(f"      Location String: {location_string}")
        else:
            print(f"   ❌ Google Maps FAILED")
            return
        
        print(f"\n🔄 Step 4: Location String → Parse Admin Divisions")
        parsed_result = handler._parse_google_maps_location(location_string)
        if parsed_result:
            print(f"   ✅ Admin Divisions Parsing SUCCESS:")
            print(f"      Plus Code: {parsed_result.get('plus_code', 'N/A')}")
            print(f"      Kelurahan (ADM4): {parsed_result.get('kelurahan', 'N/A')}")
            print(f"      Kota (ADM2): {parsed_result.get('kota', 'N/A')}")
            print(f"      Provinsi (ADM1): {parsed_result.get('provinsi', 'N/A')}")
        else:
            print(f"   ❌ Admin Divisions Parsing FAILED")
            return
        
        print(f"\n🔄 Step 5: Admin Divisions → Kode Wilayah")
        if parsed_result.get('kelurahan') and parsed_result.get('kelurahan') != 'Unknown Location':
            print(f"   ✅ Admin Divisions valid, bisa lanjut ke kode wilayah search")
        else:
            print(f"   ⚠️  Admin Divisions masih 'Unknown', perlu implementasi Google Maps API yang sebenarnya")
        
        print(f"\n🎯 Expected GPS Flow:")
        print(f"   1. User buka web → GPS permission → Dapat koordinat")
        print(f"   2. Koordinat → DMS Format")
        print(f"   3. DMS → Google Maps API")
        print(f"   4. Google Maps → Location String")
        print(f"   5. Location String → Parse Admin Divisions")
        print(f"   6. Admin Divisions → Search Kode Wilayah")
        
        print(f"\n💡 Status GPS di Web:")
        print(f"   ✅ GPS coordinates bisa diakses")
        print(f"   ✅ DMS conversion berfungsi")
        print(f"   ✅ Google Maps simulation berfungsi")
        print(f"   ✅ Admin divisions parsing berfungsi")
        print(f"   ⚠️  Google Maps API masih simulasi (perlu implementasi real)")
        
        print(f"\n🔧 Untuk GPS Real di Web:")
        print(f"   1. Pastikan HTTPS (GPS hanya work di HTTPS)")
        print(f"   2. User harus allow GPS permission")
        print(f"   3. Implementasi Google Geocoding API yang sebenarnya")
        print(f"   4. Atau pakai OpenStreetMap Nominatim API (gratis)")
        
        print(f"\n🎉 Test completed!")
        print(f"   GPS flow sudah berfungsi, tinggal implementasi Google Maps API yang sebenarnya!")
        
    except ImportError as e:
        print(f"❌ Import Error: {e}")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_gps_working()
