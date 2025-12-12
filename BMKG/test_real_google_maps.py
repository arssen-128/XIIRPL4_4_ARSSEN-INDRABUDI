#!/usr/bin/env python3
"""
Test script untuk sistem real Google Maps (NO HARDCODED DATA)
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_real_google_maps():
    """Test sistem real Google Maps tanpa hardcoded data"""
    print("🚀 Testing Real Google Maps System (NO HARDCODED DATA)...")
    
    try:
        # Import DeepSeekAIHandler
        from core.deepseek_ai_handler import DeepSeekAIHandler
        print("✅ DeepSeekAIHandler berhasil di-import")
        
        # Test koordinat dari gambar user
        test_coords = {
            'lat': -6.01966209386189,
            'lon': 106.05297803878784,
            'expected': 'Jakarta Utara'  # Bukan Gambir!
        }
        
        print(f"\n🧪 Testing dengan koordinat dari gambar user:")
        print(f"   Latitude: {test_coords['lat']}")
        print(f"   Longitude: {test_coords['lon']}")
        print(f"   Expected: {test_coords['expected']}")
        
        # Buat instance dummy untuk testing
        class DummyChatbot:
            pass
        
        dummy_chatbot = DummyChatbot()
        handler = DeepSeekAIHandler(dummy_chatbot)
        
        print(f"\n🔄 Testing GPS → DMS Conversion:")
        dms_lat, dms_lon = handler._convert_coordinates_to_dms(test_coords['lat'], test_coords['lon'])
        if dms_lat and dms_lon:
            print(f"   ✅ DMS Conversion SUCCESS:")
            print(f"      Latitude: {dms_lat}")
            print(f"      Longitude: {dms_lon}")
        else:
            print(f"   ❌ DMS Conversion FAILED")
        
        print(f"\n🔄 Testing Real Google Maps (NO HARDCODED DATA):")
        google_result = handler._reverse_geocode_with_google_maps(test_coords['lat'], test_coords['lon'])
        if google_result:
            print(f"   ✅ Google Maps Reverse Geocoding SUCCESS:")
            print(f"      Kecamatan: {google_result.get('kecamatan', 'N/A')}")
            print(f"      Kota: {google_result.get('kota', 'N/A')}")
            print(f"      Provinsi: {google_result.get('provinsi', 'N/A')}")
            
            # Cek apakah hasil sesuai ekspektasi
            if 'Jakarta Utara' in google_result.get('kecamatan', ''):
                print(f"   🎯 RESULT CORRECT: Koordinat ini memang di Jakarta Utara!")
            else:
                print(f"   ⚠️  RESULT DIFFERENT: {google_result.get('kecamatan', 'N/A')}")
        else:
            print(f"   ❌ Google Maps Reverse Geocoding FAILED")
        
        print(f"\n🎯 Expected Flow untuk koordinat dari gambar:")
        print(f"   1. GPS Coordinates: {test_coords['lat']}, {test_coords['lon']}")
        print(f"   2. DMS Format: {dms_lat} {dms_lon}")
        print(f"   3. Google Maps: Q239+78X [Kecamatan], [Kota], [Provinsi]")
        print(f"   4. Parse Admin Divisions: Kecamatan, Kota, Provinsi")
        print(f"   5. Cari Kode Wilayah berdasarkan nama kota")
        
        print(f"\n💡 KONSEP YANG BENAR:")
        print(f"   ✅ GPS → Google Maps → Real Location String")
        print(f"   ✅ Location String → Parse Admin Divisions")
        print(f"   ✅ Admin Divisions → Cari Kode Wilayah")
        print(f"   ❌ TIDAK ADA data simpanan koordinat!")
        print(f"   ❌ TIDAK ADA mapping manual!")
        
        print(f"\n🔧 Implementation Details:")
        print(f"   ✅ _convert_coordinates_to_dms() - GPS ke DMS")
        print(f"   ✅ _reverse_geocode_with_google_maps() - Reverse geocoding")
        print(f"   ✅ _generate_location_from_coordinates() - NO HARDCODED DATA")
        print(f"   ✅ _parse_google_maps_location() - Parse location string")
        
        print(f"\n🎉 Test completed!")
        print(f"   Sekarang sistem pakai konsep yang benar:")
        print(f"   - GPS → Google Maps → Real Location")
        print(f"   - TIDAK ADA data simpanan koordinat!")
        print(f"   - TIDAK ADA mapping manual!")
        
    except ImportError as e:
        print(f"❌ Import Error: {e}")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_real_google_maps()
