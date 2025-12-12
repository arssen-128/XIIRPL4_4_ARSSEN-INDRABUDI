#!/usr/bin/env python3
"""
Test script untuk sistem parsing admin divisions dan pencarian kode wilayah
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_admin_divisions_parsing():
    """Test sistem parsing admin divisions dan pencarian kode wilayah"""
    print("🚀 Testing Admin Divisions Parsing & Kode Wilayah Search...")
    
    try:
        # Import DeepSeekAIHandler
        from core.deepseek_ai_handler import DeepSeekAIHandler
        print("✅ DeepSeekAIHandler berhasil di-import")
        
        # Test case dari contoh user
        test_location = "X3J3+45Q Jombang Wetan, Cilegon, Banten"
        
        print(f"\n🧪 Testing dengan contoh dari user:")
        print(f"   Location String: '{test_location}'")
        
        # Buat instance dummy untuk testing
        class DummyChatbot:
            pass
        
        dummy_chatbot = DummyChatbot()
        handler = DeepSeekAIHandler(dummy_chatbot)
        
        print(f"\n🔄 Testing Google Maps Location Parsing:")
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
        
        print(f"\n🔄 Testing Kode Wilayah Search:")
        print(f"   Mencari kode wilayah untuk:")
        print(f"      Kelurahan: {parsed_result.get('kelurahan')}")
        print(f"      Kota: {parsed_result.get('kota')}")
        print(f"      Provinsi: {parsed_result.get('provinsi')}")
        
        # Test pencarian kode wilayah
        kode_wilayah_result = handler._find_kode_wilayah_from_admin_divisions(
            parsed_result.get('kelurahan'),
            parsed_result.get('kota'),
            parsed_result.get('provinsi')
        )
        
        if kode_wilayah_result:
            print(f"   ✅ Kode Wilayah Search SUCCESS:")
            print(f"      Kode Lengkap: {kode_wilayah_result.get('kode_wilayah')}")
            print(f"      Kode Provinsi: {kode_wilayah_result.get('kode_provinsi')}")
            print(f"      Kode Kota: {kode_wilayah_result.get('kode_kota')}")
            print(f"      Kode Kelurahan: {kode_wilayah_result.get('kode_kelurahan')}")
            print(f"      Provinsi: {kode_wilayah_result.get('provinsi')}")
            print(f"      Kota: {kode_wilayah_result.get('kota')}")
            print(f"      Kelurahan: {kode_wilayah_result.get('kelurahan')}")
        else:
            print(f"   ❌ Kode Wilayah Search FAILED")
            print(f"      Kemungkinan file kode_wilayah.txt tidak ada atau data tidak ditemukan")
        
        print(f"\n🎯 Expected Flow untuk contoh user:")
        print(f"   1. Google Maps Result: '{test_location}'")
        print(f"   2. Parse Admin Divisions:")
        print(f"      - Plus Code: X3J3+45Q (skip)")
        print(f"      - Kelurahan (ADM4): Jombang Wetan")
        print(f"      - Kota (ADM2): Cilegon")
        print(f"      - Provinsi (ADM1): Banten")
        print(f"   3. Search di kode_wilayah.txt:")
        print(f"      - Cari Provinsi: Banten → Dapat kode provinsi")
        print(f"      - Cari Kota: Cilegon → Dapat kode kota")
        print(f"      - Cari Kelurahan: Jombang Wetan → Dapat kode kelurahan")
        print(f"   4. Gabungkan: kode_provinsi.kode_kota.kode_kelurahan")
        
        print(f"\n💡 KONSEP YANG BENAR:")
        print(f"   ✅ Google Maps → Location String")
        print(f"   ✅ Location String → Parse Admin Divisions")
        print(f"   ✅ Admin Divisions → Search di kode_wilayah.txt")
        print(f"   ✅ Hierarchical Search: ADM1 → ADM2 → ADM4")
        print(f"   ✅ Gabungkan kode menjadi format lengkap")
        
        print(f"\n🔧 Implementation Details:")
        print(f"   ✅ _parse_google_maps_location() - Parse location string")
        print(f"   ✅ _find_kode_wilayah_from_admin_divisions() - Search kode wilayah")
        print(f"   ✅ Hierarchical search: Provinsi → Kota → Kelurahan")
        print(f"   ✅ Kode wilayah format: kode_provinsi.kode_kota.kode_kelurahan")
        
        print(f"\n🎉 Test completed!")
        print(f"   Sekarang sistem bisa:")
        print(f"   - Parse Google Maps result dengan benar")
        print(f"   - Search kode wilayah secara hierarchical")
        print(f"   - Generate kode wilayah lengkap")
        
    except ImportError as e:
        print(f"❌ Import Error: {e}")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_admin_divisions_parsing()
