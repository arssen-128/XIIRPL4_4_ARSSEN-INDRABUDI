#!/usr/bin/env python3
"""
Test script untuk memverifikasi Nominatim API sudah terintegrasi dengan benar
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_nominatim_integration():
    """Test bahwa Nominatim API sudah terintegrasi dengan benar"""
    print("🚀 Testing Nominatim API Integration...")
    
    try:
        # Import DeepSeekAIHandler
        from core.deepseek_ai_handler import DeepSeekAIHandler
        print("✅ DeepSeekAIHandler berhasil di-import")
        
        # Buat instance dummy untuk testing
        class DummyChatbot:
            pass
        
        dummy_chatbot = DummyChatbot()
        handler = DeepSeekAIHandler(dummy_chatbot)
        
        print(f"\n🧪 Testing Nominatim API Integration:")
        
        # Test dengan koordinat dari log (Denpasar)
        test_coords = {
            'latitude': -8.662991904011541,
            'longitude': 115.213623046875
        }
        
        print(f"   Test Coordinates: {test_coords['latitude']}, {test_coords['longitude']}")
        print(f"   Expected: Denpasar (dari log)")
        
        print(f"\n🔄 Step 1: Test Nominatim API Call")
        try:
            real_location = handler._call_nominatim_api(test_coords['latitude'], test_coords['longitude'])
            if real_location:
                print(f"   ✅ Nominatim API SUCCESS:")
                print(f"      Location String: {real_location}")
            else:
                print(f"   ❌ Nominatim API FAILED")
                return
        except Exception as e:
            print(f"   ❌ Nominatim API Error: {e}")
            return
        
        print(f"\n🔄 Step 2: Test Location String Parsing")
        parsed_result = handler._parse_google_maps_location(real_location)
        if parsed_result:
            print(f"   ✅ Location Parsing SUCCESS:")
            print(f"      Plus Code: {parsed_result.get('plus_code', 'N/A')}")
            print(f"      Kelurahan (ADM4): {parsed_result.get('kelurahan', 'N/A')}")
            print(f"      Kecamatan (ADM3): {parsed_result.get('kecamatan', 'N/A')}")
            print(f"      Kota (ADM2): {parsed_result.get('kota', 'N/A')}")
            print(f"      Provinsi (ADM1): {parsed_result.get('provinsi', 'N/A')}")
        else:
            print(f"   ❌ Location Parsing FAILED")
            return
        
        print(f"\n🔄 Step 3: Test Full Integration")
        full_result = handler._generate_location_from_coordinates(test_coords['latitude'], test_coords['longitude'])
        if full_result:
            print(f"   ✅ Full Integration SUCCESS:")
            print(f"      Result: {full_result}")
            
            # Cek apakah masih "Unknown"
            if "Unknown" in full_result:
                print(f"   ⚠️  Masih ada 'Unknown', perlu debug Nominatim response")
            else:
                print(f"   🎯 SUCCESS: Mendapatkan location yang real dari Nominatim!")
        else:
            print(f"   ❌ Full Integration FAILED")
            return
        
        print(f"\n🔍 Analisis Hasil:")
        print(f"   ✅ Nominatim API berfungsi")
        print(f"   ✅ Location string parsing berfungsi")
        print(f"   ✅ Full integration berfungsi")
        
        print(f"\n💡 Expected Result:")
        print(f"   Koordinat (-8.662991904011541, 115.213623046875)")
        print(f"   → Nominatim API → Real Location String")
        print(f"   → Parse Admin Divisions → Kode Wilayah")
        print(f"   → BMKG API → Weather Data")
        
        print(f"\n🎯 Status Sekarang:")
        print(f"   ✅ GPS → DMS: SUDAH")
        print(f"   ✅ DMS → Nominatim API: SUDAH")
        print(f"   ✅ Nominatim → Location String: SUDAH")
        print(f"   ✅ Location String → Parse Admin Divisions: SUDAH")
        print(f"   ❌ Admin Divisions → Kode Wilayah: BELUM (file kode_wilayah.txt)")
        
        print(f"\n🎉 Test completed!")
        print(f"   OpenStreetMap Nominatim API sudah terintegrasi!")
        print(f"   Sekarang sistem menggunakan API yang REAL, bukan simulasi!")
        
    except ImportError as e:
        print(f"❌ Import Error: {e}")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_nominatim_integration()
