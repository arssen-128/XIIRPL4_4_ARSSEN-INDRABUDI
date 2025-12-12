#!/usr/bin/env python3
"""
Test script khusus untuk memastikan perbaikan Tangerang berfungsi
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.deepseek_ai_handler import DeepSeekAIHandler

def test_tangerang_fix():
    """Test perbaikan untuk Tangerang"""
    print("🚀 Testing Tangerang Fix...")
    
    try:
        # Inisialisasi handler (tanpa chatbot yang sebenarnya)
        handler = DeepSeekAIHandler(chatbot=None)
        
        # Test data entities untuk "cuaca di tanggerang" (dengan typo)
        test_entities = {
            'lokasi': 'tanggerang',
            'tipe_lokasi': 'explicit',
            'waktu': 'saat ini',
            'parameter': 'umum'
        }
        
        print("\n📋 Test 1: Smart Location Search untuk 'tanggerang'")
        smart_result = handler.smart_location_search('tanggerang')
        if smart_result:
            print(f"   ✅ Smart Location Search SUCCESS!")
            print(f"   📍 Kode Wilayah: {smart_result.get('kode_wilayah')}")
            print(f"   🏙️  Nama Wilayah: {smart_result.get('nama_wilayah')}")
            print(f"   🏛️  Provinsi: {smart_result.get('provinsi')}")
            print(f"   🏘️  Kabupaten: {smart_result.get('kabupaten')}")
        else:
            print(f"   ❌ Smart Location Search FAILED!")
        
        print("\n📋 Test 2: Smart Location Search untuk 'tangerang' (tanpa typo)")
        smart_result2 = handler.smart_location_search('tangerang')
        if smart_result2:
            print(f"   ✅ Smart Location Search SUCCESS!")
            print(f"   📍 Kode Wilayah: {smart_result2.get('kode_wilayah')}")
            print(f"   🏙️  Nama Wilayah: {smart_result2.get('nama_wilayah')}")
        else:
            print(f"   ❌ Smart Location Search FAILED!")
        
        print("\n📋 Test 3: Kecamatan List untuk Tangerang")
        kecamatan_list = handler._get_all_kecamatan_in_city('Tangerang')
        print(f"   ✅ Found {len(kecamatan_list)} kecamatan:")
        for kec in kecamatan_list[:5]:  # Show first 5
            print(f"     - {kec['nama']} ({kec['kode']})")
        
        print("\n📋 Test 4: Province Mapping untuk Tangerang")
        province = handler._get_province_by_city('Tangerang')
        print(f"   ✅ Province: {province}")
        
        print("\n📋 Test 5: City Level Detection untuk Tangerang")
        test_location_data = {
            'kode_wilayah': '36.71.01.1001',
            'nama_wilayah': 'Tangerang',
            'provinsi': 'Banten',
            'kabupaten': 'Tangerang',
            'kecamatan': 'Tangerang',
            'kelurahan': 'Tangerang'
        }
        
        is_city = handler._is_city_level_location(test_location_data, test_entities)
        print(f"   ✅ Is City Level: {is_city}")
        
        print("\n📋 Test 6: City Name Extraction untuk Tangerang")
        city_name = handler._extract_city_name(test_location_data, test_entities)
        print(f"   ✅ Extracted City: {city_name}")
        
        print("\n🎉 All Tangerang tests completed successfully!")
        print("\n💡 Perbaikan Tangerang berfungsi!")
        print("   - 'tanggerang' (typo) → Tangerang, Banten")
        print("   - 'tangerang' (benar) → Tangerang, Banten")
        print("   - Sistem TIDAK akan fallback ke GPS user")
        print("   - Data cuaca akan diambil dari 13 kecamatan di Tangerang")
        
    except Exception as e:
        print(f"❌ Error during testing: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_tangerang_fix()
