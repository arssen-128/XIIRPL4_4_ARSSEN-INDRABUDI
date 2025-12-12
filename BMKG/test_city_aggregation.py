#!/usr/bin/env python3
"""
Test script untuk fitur City Aggregation
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.deepseek_ai_handler import DeepSeekAIHandler

def test_city_aggregation():
    """Test fitur city aggregation"""
    print("🚀 Testing City Aggregation Feature...")
    
    try:
        # Inisialisasi handler (tanpa chatbot yang sebenarnya)
        handler = DeepSeekAIHandler(chatbot=None)
        
        # Test data entities untuk "cuaca di bekasi"
        test_entities = {
            'lokasi': 'bekasi',
            'tipe_lokasi': 'explicit',
            'waktu': 'saat ini',
            'parameter': 'umum'
        }
        
        # Test data lokasi dari stage 3
        test_location_data = {
            'kode_wilayah': '32.75.01.1001',
            'nama_wilayah': 'Bekasijaya',
            'provinsi': 'Jawa Barat',
            'kabupaten': 'Bekasi',
            'kecamatan': 'Bekasi Barat',
            'kelurahan': 'Bekasijaya'
        }
        
        print("\n📋 Test 1: City Level Detection")
        is_city = handler._is_city_level_location(test_location_data, test_entities)
        print(f"   Is City Level: {is_city}")
        
        print("\n📋 Test 2: City Name Extraction")
        city_name = handler._extract_city_name(test_location_data, test_entities)
        print(f"   Extracted City: {city_name}")
        
        print("\n📋 Test 3: Kecamatan List")
        kecamatan_list = handler._get_all_kecamatan_in_city('Bekasi')
        print(f"   Found {len(kecamatan_list)} kecamatan:")
        for kec in kecamatan_list[:3]:  # Show first 3
            print(f"     - {kec['nama']} ({kec['kode']})")
        
        print("\n📋 Test 4: Province Mapping")
        province = handler._get_province_by_city('Bekasi')
        print(f"   Province: {province}")
        
        print("\n📋 Test 5: City Aggregation Flow")
        # Simulasi stage 3.5
        result = handler.stage3_5_city_aggregation(test_location_data, test_entities, 'test_user')
        if result and result.get('aggregated_weather'):
            print(f"   ✅ City Aggregation SUCCESS!")
            print(f"   📍 Wilayah: {result.get('nama_wilayah')}")
            print(f"   🏘️  Kecamatan: {result.get('aggregated_weather', {}).get('jumlah_kecamatan', 0)}")
        else:
            print(f"   ❌ City Aggregation failed or not needed")
        
        print("\n🎉 All tests completed!")
        
    except Exception as e:
        print(f"❌ Error during testing: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_city_aggregation()
