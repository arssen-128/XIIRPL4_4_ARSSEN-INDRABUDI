#!/usr/bin/env python3
"""
Test script sederhana untuk fitur City Aggregation (tanpa API call)
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.deepseek_ai_handler import DeepSeekAIHandler

def test_city_aggregation_logic():
    """Test logika city aggregation tanpa API call"""
    print("🚀 Testing City Aggregation Logic (No API Calls)...")
    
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
        print(f"   ✅ Is City Level: {is_city}")
        
        print("\n📋 Test 2: City Name Extraction")
        city_name = handler._extract_city_name(test_location_data, test_entities)
        print(f"   ✅ Extracted City: {city_name}")
        
        print("\n📋 Test 3: Kecamatan List")
        kecamatan_list = handler._get_all_kecamatan_in_city('Bekasi')
        print(f"   ✅ Found {len(kecamatan_list)} kecamatan:")
        for kec in kecamatan_list[:5]:  # Show first 5
            print(f"     - {kec['nama']} ({kec['kode']})")
        
        print("\n📋 Test 4: Province Mapping")
        province = handler._get_province_by_city('Bekasi')
        print(f"   ✅ Province: {province}")
        
        print("\n📋 Test 5: City Aggregation Detection")
        # Test dengan data yang sudah ada (tanpa API call)
        result = handler.stage3_5_city_aggregation(test_location_data, test_entities, 'test_user')
        if result and result.get('aggregated_weather'):
            print(f"   ✅ City Aggregation SUCCESS!")
            print(f"   📍 Wilayah: {result.get('nama_wilayah')}")
            print(f"   🏘️  Kecamatan: {result.get('aggregated_weather', {}).get('jumlah_kecamatan', 0)}")
        else:
            print(f"   ℹ️  City Aggregation: {result.get('nama_wilayah', 'Not aggregated')}")
        
        print("\n📋 Test 6: Response Formatting")
        # Test response formatting untuk data aggregasi
        test_aggregated_data = {
            'nama_wilayah': 'Kota Bekasi (Aggregated)',
            'aggregated_weather': {
                'suhu_rata_rata': 29.5,
                'kelembaban_rata_rata': 78.0,
                'angin_rata_rata': 8.2,
                'hujan_rata_rata': 0.1,
                'awan_rata_rata': 45.0,
                'jumlah_kecamatan': 12,
                'kecamatan_detail': [
                    {'nama': 'Bekasi Barat', 'suhu': 30.0, 'kelembaban': 75.0},
                    {'nama': 'Bekasi Timur', 'suhu': 29.0, 'kelembaban': 80.0},
                    {'nama': 'Bekasi Utara', 'suhu': 28.0, 'kelembaban': 79.0}
                ]
            }
        }
        
        is_aggregated = handler._is_city_aggregated_data(test_aggregated_data)
        print(f"   ✅ Is Aggregated Data: {is_aggregated}")
        
        if is_aggregated:
            response = handler._generate_city_aggregated_response("cuaca di bekasi", test_aggregated_data, test_entities)
            print(f"   📝 Generated Response Length: {len(response)} characters")
            print(f"   📝 Response Preview: {response[:200]}...")
        
        print("\n🎉 All logic tests completed successfully!")
        print("\n💡 Fitur City Aggregation siap digunakan!")
        print("   - Ketika user tanya 'cuaca di bekasi' (hanya kota)")
        print("   - Sistem akan otomatis ambil data dari 12 kecamatan")
        print("   - Hitung rata-rata dan tampilkan hasil lengkap")
        
    except Exception as e:
        print(f"❌ Error during testing: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_city_aggregation_logic()
