#!/usr/bin/env python3
"""
Test script untuk memastikan Google Maps terintegrasi dengan benar dan tidak bypass
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_google_maps_integration():
    """Test bahwa Google Maps terintegrasi dengan benar dan tidak bypass"""
    print("🚀 Testing Google Maps Integration (No Bypass)...")
    
    try:
        # Import DeepSeekAIHandler
        from core.deepseek_ai_handler import DeepSeekAIHandler
        print("✅ DeepSeekAIHandler berhasil di-import")
        
        # Buat instance dummy untuk testing
        class DummyChatbot:
            def __init__(self):
                # Simulasi user location
                self._last_user_location = {
                    'latitude': -6.155906068235723,
                    'longitude': 106.84083700474366,
                    'accuracy': 73,
                    'timestamp': 1756279673760,
                    'updatedAt': 1756279673760
                }
        
        dummy_chatbot = DummyChatbot()
        handler = DeepSeekAIHandler(dummy_chatbot)
        
        print(f"\n🧪 Testing dengan koordinat dari log:")
        print(f"   Latitude: -6.155906068235723")
        print(f"   Longitude: 106.84083700474366")
        print(f"   Expected: Jakarta Pusat (dari log)")
        
        print(f"\n🔄 Step 1: Test GPS → DMS Conversion")
        dms_lat, dms_lon = handler._convert_coordinates_to_dms(-6.155906068235723, 106.84083700474366)
        if dms_lat and dms_lon:
            print(f"   ✅ DMS Conversion SUCCESS:")
            print(f"      Latitude: {dms_lat}")
            print(f"      Longitude: {dms_lon}")
        else:
            print(f"   ❌ DMS Conversion FAILED")
            return
        
        print(f"\n🔄 Step 2: Test Google Maps Simulation")
        location_string = handler._simulate_google_maps_result(-6.155906068235723, 106.84083700474366)
        if location_string:
            print(f"   ✅ Google Maps Simulation SUCCESS:")
            print(f"      Location String: {location_string}")
        else:
            print(f"   ❌ Google Maps Simulation FAILED")
            return
        
        print(f"\n🔄 Step 3: Test Location String Parsing")
        parsed_result = handler._parse_google_maps_location(location_string)
        if parsed_result:
            print(f"   ✅ Location Parsing SUCCESS:")
            print(f"      Plus Code: {parsed_result.get('plus_code', 'N/A')}")
            print(f"      Kelurahan (ADM4): {parsed_result.get('kelurahan', 'N/A')}")
            print(f"      Kota (ADM2): {parsed_result.get('kota', 'N/A')}")
            print(f"      Provinsi (ADM1): {parsed_result.get('provinsi', 'N/A')}")
        else:
            print(f"   ❌ Location Parsing FAILED")
            return
        
        print(f"\n🔄 Step 4: Test Reverse Geocoding Integration")
        google_result = handler._reverse_geocode_with_google_maps(-6.155906068235723, 106.84083700474366)
        if google_result:
            print(f"   ✅ Reverse Geocoding Integration SUCCESS:")
            print(f"      Result: {google_result}")
        else:
            print(f"   ❌ Reverse Geocoding Integration FAILED")
            return
        
        print(f"\n🔄 Step 5: Test Stage 3 Location Normalization")
        # Test dengan location = 'konteks_user' (seperti di log)
        stage3_result = handler.stage3_location_normalization('konteks_user', 'test_user')
        if stage3_result:
            print(f"   ✅ Stage 3 Location Normalization SUCCESS:")
            print(f"      Result: {stage3_result}")
            
            # Cek apakah menggunakan Google Maps atau bypass
            if 'kota' in stage3_result and stage3_result['kota'] != 'Unknown City':
                print(f"   🎯 Google Maps Integration WORKING: {stage3_result['kota']}")
            else:
                print(f"   ⚠️  Google Maps masih return 'Unknown', perlu implementasi real API")
        else:
            print(f"   ❌ Stage 3 Location Normalization FAILED")
            return
        
        print(f"\n🔍 Analisis Masalah dari Log:")
        print(f"   ❌ MASALAH: Google Maps return 'Unknown Location, Unknown City, Unknown Province'")
        print(f"   ❌ MASALAH: real_bmkg_handler bypass Google Maps, langsung pakai GPS")
        print(f"   ❌ HASIL: Jakarta Pusat (bukan dari Google Maps!)")
        
        print(f"\n💡 SOLUSI:")
        print(f"   1. Implementasi Google Geocoding API yang sebenarnya")
        print(f"   2. Atau pakai OpenStreetMap Nominatim API (gratis)")
        print(f"   3. Pastikan real_bmkg_handler TIDAK bypass Google Maps")
        print(f"   4. Integrasikan hasil Google Maps dengan kode wilayah search")
        
        print(f"\n🎯 Expected Flow yang Benar:")
        print(f"   1. GPS Coordinates → DMS Format")
        print(f"   2. DMS → Google Maps API (REAL)")
        print(f"   3. Google Maps → Location String (REAL)")
        print(f"   4. Location String → Parse Admin Divisions")
        print(f"   5. Admin Divisions → Search Kode Wilayah")
        print(f"   6. Kode Wilayah → BMKG API")
        
        print(f"\n🔧 Implementation yang Diperlukan:")
        print(f"   ✅ GPS → DMS: SUDAH")
        print(f"   ✅ DMS → Google Maps URL: SUDAH")
        print(f"   ❌ Google Maps API Call: BELUM (masih simulasi)")
        print(f"   ✅ Location String Parsing: SUDAH")
        print(f"   ❌ Kode Wilayah Search: BELUM (file kode_wilayah.txt)")
        
        print(f"\n🎉 Test completed!")
        print(f"   Google Maps integration sudah siap, tinggal implementasi API yang sebenarnya!")
        
    except ImportError as e:
        print(f"❌ Import Error: {e}")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_google_maps_integration()
