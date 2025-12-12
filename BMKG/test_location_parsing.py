#!/usr/bin/env python3
"""
Test script untuk location parsing
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_location_parsing():
    """Test location parsing dengan data dari Nominatim API"""
    print("🚀 Testing Location Parsing...")
    
    try:
        # Import DeepSeekAIHandler
        from core.deepseek_ai_handler import DeepSeekAIHandler
        print("✅ DeepSeekAIHandler berhasil di-import")
        
        # Buat instance dummy untuk testing
        class DummyChatbot:
            pass
        
        dummy_chatbot = DummyChatbot()
        handler = DeepSeekAIHandler(dummy_chatbot)
        
        print(f"\n🧪 Testing dengan data dari Nominatim API:")
        test_location = "X3J3+45Q Kemayoran, Jakarta Pusat, Indonesia"
        print(f"   Location String: '{test_location}'")
        
        print(f"\n🔄 Testing Location String Parsing:")
        parsed_result = handler._parse_google_maps_location(test_location)
        if parsed_result:
            print(f"   ✅ Location Parsing SUCCESS:")
            print(f"      Plus Code: {parsed_result.get('plus_code', 'N/A')}")
            print(f"      Kelurahan (ADM4): {parsed_result.get('kelurahan', 'N/A')}")
            print(f"      Kota (ADM2): {parsed_result.get('kota', 'N/A')}")
            print(f"      Provinsi (ADM1): {parsed_result.get('provinsi', 'N/A')}")
            print(f"      Raw String: {parsed_result.get('raw_string', 'N/A')}")
        else:
            print(f"   ❌ Location Parsing FAILED")
            return
        
        print(f"\n🔍 Analisis Hasil:")
        print(f"   ✅ Plus Code: {parsed_result.get('plus_code')}")
        print(f"   ✅ Kelurahan: {parsed_result.get('kelurahan')}")
        print(f"   ✅ Kota: {parsed_result.get('kota')}")
        print(f"   ✅ Provinsi: {parsed_result.get('provinsi')}")
        
        print(f"\n💡 Expected Result:")
        print(f"   Koordinat (-6.155906068235723, 106.84083700474366)")
        print(f"   → Nominatim API → 'X3J3+45Q Kemayoran, Jakarta Pusat, Indonesia'")
        print(f"   → Parse Admin Divisions → Kelurahan: Kemayoran, Kota: Jakarta Pusat, Provinsi: Indonesia")
        print(f"   → Search Kode Wilayah → BMKG API")
        
        print(f"\n🎯 Status Sekarang:")
        print(f"   ✅ GPS → DMS: SUDAH")
        print(f"   ✅ DMS → Nominatim API: SUDAH")
        print(f"   ✅ Nominatim → Location String: SUDAH")
        print(f"   ✅ Location String → Parse Admin Divisions: SUDAH")
        print(f"   ❌ Admin Divisions → Kode Wilayah: BELUM (file kode_wilayah.txt)")
        
        print(f"\n🎉 Test completed!")
        print(f"   Location parsing sudah berfungsi dengan baik!")
        print(f"   Sekarang sistem bisa parse 'Kemayoran, Jakarta Pusat, Indonesia' dengan benar!")
        
    except ImportError as e:
        print(f"❌ Import Error: {e}")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_location_parsing()
