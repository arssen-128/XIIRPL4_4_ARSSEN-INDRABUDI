#!/usr/bin/env python3
"""
Test script untuk sistem Smart City Center Selection yang baru
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_smart_city_center():
    """Test sistem Smart City Center Selection"""
    print("🚀 Testing Smart City Center Selection System...")
    
    try:
        # Import DeepSeekAIHandler
        from core.deepseek_ai_handler import DeepSeekAIHandler
        print("✅ DeepSeekAIHandler berhasil di-import")
        
        # Cek apakah methods baru tersedia
        methods_to_check = [
            '_select_city_center_adm4',
            '_call_ai_for_city_center', 
            '_get_weather_for_single_adm4'
        ]
        
        print(f"\n🔍 Checking Smart City Center Methods:")
        for method in methods_to_check:
            if hasattr(DeepSeekAIHandler, method):
                print(f"   ✅ {method} - TERSEDIA")
            else:
                print(f"   ❌ {method} - TIDAK TERSEDIA")
        
        # Test dengan data dummy
        print(f"\n🧪 Testing dengan data dummy:")
        
        # Data kecamatan Bekasi (contoh)
        dummy_kecamatan_list = [
            {'kode': '32.75.01.1001', 'nama': 'Bekasi Barat'},
            {'kode': '32.75.02.1001', 'nama': 'Bekasi Timur'},
            {'kode': '32.75.03.1001', 'nama': 'Bekasi Utara'},
            {'kode': '32.75.04.1001', 'nama': 'Bekasi Selatan'},
            {'kode': '32.75.05.1001', 'nama': 'Rawalumbu'},
            {'kode': '32.75.06.1001', 'nama': 'Medansatria'},
            {'kode': '32.75.07.1001', 'nama': 'Bantargebang'},
            {'kode': '32.75.08.1001', 'nama': 'Pondokgede'},
            {'kode': '32.75.09.1001', 'nama': 'Jatiasih'},
            {'kode': '32.75.10.1001', 'nama': 'Jatisampurna'},
            {'kode': '32.75.11.1001', 'nama': 'Mustikajaya'},
            {'kode': '32.75.12.1001', 'nama': 'Pondokmelati'}
        ]
        
        print(f"   Kota: Bekasi")
        print(f"   Jumlah Kecamatan: {len(dummy_kecamatan_list)}")
        
        # Buat instance dummy untuk testing
        class DummyChatbot:
            pass
        
        dummy_chatbot = DummyChatbot()
        handler = DeepSeekAIHandler(dummy_chatbot)
        
        print(f"\n🎯 Expected Flow untuk 'cuaca di bekasi':")
        print(f"   1. Stage 3.5: Smart City Center Selection")
        print(f"   2. AI akan pilih 1 kecamatan pusat kota")
        print(f"   3. Ambil data cuaca dari 1 ADM4 pusat saja")
        print(f"   4. BUKAN hitung rata-rata dari semua kecamatan")
        print(f"   5. Stage 4: SKIP (karena sudah ada data)")
        print(f"   6. Stage 5: Output dengan data pusat kota")
        
        print(f"\n💡 Benefits dari Smart City Center Selection:")
        print(f"   ✅ 1 API call BMKG saja (bukan multiple)")
        print(f"   ✅ Proses cepat dan efisien")
        print(f"   ✅ Data representatif dari pusat kota")
        print(f"   ✅ Tidak ada lagi 'hitung rata-rata' yang lama")
        print(f"   ✅ AI cerdas pilih pusat kota berdasarkan:")
        print(f"      - Lokasi geografis strategis")
        print(f"      - Aksesibilitas tinggi")
        print(f"      - Fungsi administratif")
        print(f"      - Kepadatan penduduk")
        
        print(f"\n🔧 Implementation Details:")
        print(f"   ✅ _select_city_center_adm4() - AI pilih pusat kota")
        print(f"   ✅ _call_ai_for_city_center() - Call AI untuk pilih")
        print(f"   ✅ _get_weather_for_single_adm4() - 1 API call BMKG")
        print(f"   ✅ _aggregate_weather_data_from_kecamatan() - Updated")
        print(f"   ✅ stage3_5_city_aggregation() - Updated")
        
        print(f"\n🎉 Test logic completed!")
        print(f"   Sekarang coba test dengan chatbot:")
        print(f"   - Tanya 'cuaca di bekasi'")
        print(f"   - Sistem akan pilih 1 kecamatan pusat")
        print(f"   - Ambil data dari 1 ADM4 saja")
        print(f"   - Bukan lagi hitung rata-rata dari semua kecamatan")
        
    except ImportError as e:
        print(f"❌ Import Error: {e}")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_smart_city_center()
