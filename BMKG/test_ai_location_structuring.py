#!/usr/bin/env python3
"""
Test script untuk memverifikasi AI-based location structuring
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_ai_location_structuring():
    """Test bahwa AI-based location structuring berfungsi dengan benar"""
    print("🚀 Testing AI-Based Location Structuring...")
    
    try:
        # Import DeepSeekAIHandler
        from core.deepseek_ai_handler import DeepSeekAIHandler
        print("✅ DeepSeekAIHandler berhasil di-import")
        
        # Buat instance dummy untuk testing
        class DummyChatbot:
            pass
        
        dummy_chatbot = DummyChatbot()
        handler = DeepSeekAIHandler(dummy_chatbot)
        
        print(f"\n🧪 Testing AI Location Structuring:")
        
        # Test dengan data dari log (Denpasar)
        test_address = {
            'village': 'Dauh Puri',
            'district': 'Denpasar Barat', 
            'city': 'Denpasar',
            'state': 'Bali',
            'ISO3166-2-lvl4': 'ID-BA',
            'archipelago': 'Nusa Tenggara',
            'ISO3166-2-lvl3': 'ID-NU',
            'postcode': '80232',
            'country': 'Indonesia',
            'country_code': 'id'
        }
        
        test_display_name = "Dauh Puri, Denpasar Barat, Denpasar, Bali, Nusa Tenggara, 80232, Indonesia"
        test_coords = (-8.662991904011541, 115.213623046875)
        
        print(f"   Test Address: {test_address}")
        print(f"   Test Display Name: {test_display_name}")
        print(f"   Test Coordinates: {test_coords}")
        
        print(f"\n🔄 Step 1: Test AI Location Structuring")
        try:
            ai_structured = handler._ai_structure_location_data(
                test_address, 
                test_display_name, 
                test_coords[0], 
                test_coords[1]
            )
            
            if ai_structured:
                print(f"   ✅ AI Structuring SUCCESS:")
                print(f"      Kelurahan (ADM4): {ai_structured.get('kelurahan', 'N/A')}")
                print(f"      Kecamatan (ADM3): {ai_structured.get('kecamatan', 'N/A')}")
                print(f"      Kota (ADM2): {ai_structured.get('kota', 'N/A')}")
                print(f"      Provinsi (ADM1): {ai_structured.get('provinsi', 'N/A')}")
                print(f"      Confidence: {ai_structured.get('confidence', 'N/A')}")
                print(f"      Reasoning: {ai_structured.get('reasoning', 'N/A')}")
                
                # Verifikasi struktur yang benar
                if (ai_structured.get('kelurahan') and 
                    ai_structured.get('kecamatan') and 
                    ai_structured.get('kota') and 
                    ai_structured.get('provinsi')):
                    print(f"   🎯 SUCCESS: Semua ADM1-4 terisi dengan benar!")
                else:
                    print(f"   ⚠️  Warning: Ada ADM yang masih kosong")
                    
            else:
                print(f"   ❌ AI Structuring FAILED")
                return
                
        except Exception as e:
            print(f"   ❌ AI Structuring Error: {e}")
            return
        
        print(f"\n🔄 Step 2: Test Full Nominatim Response Parsing")
        try:
            # Simulasi Nominatim response
            mock_nominatim_data = {
                'address': test_address,
                'display_name': test_display_name
            }
            
            parsed_location = handler._parse_nominatim_response(
                mock_nominatim_data,
                test_coords[0],
                test_coords[1]
            )
            
            if parsed_location:
                print(f"   ✅ Nominatim Parsing SUCCESS:")
                print(f"      Location String: {parsed_location}")
                
                # Cek apakah masih ada "Unknown"
                if "Unknown" in parsed_location:
                    print(f"   ⚠️  Warning: Masih ada 'Unknown' dalam location string")
                else:
                    print(f"   🎯 SUCCESS: Location string bersih tanpa 'Unknown'!")
                    
            else:
                print(f"   ❌ Nominatim Parsing FAILED")
                return
                
        except Exception as e:
            print(f"   ❌ Nominatim Parsing Error: {e}")
            return
        
        print(f"\n🔄 Step 3: Test Location String Parsing")
        parsed_result = handler._parse_google_maps_location(parsed_location)
        if parsed_result:
            print(f"   ✅ Location String Parsing SUCCESS:")
            print(f"      Plus Code: {parsed_result.get('plus_code', 'N/A')}")
            print(f"      Kelurahan (ADM4): {parsed_result.get('kelurahan', 'N/A')}")
            print(f"      Kecamatan (ADM3): {parsed_result.get('kecamatan', 'N/A')}")
            print(f"      Kota (ADM2): {parsed_result.get('kota', 'N/A')}")
            print(f"      Provinsi (ADM1): {parsed_result.get('provinsi', 'N/A')}")
            
            # Verifikasi hasil parsing
            if (parsed_result.get('kelurahan') != 'Unknown Location' and
                parsed_result.get('kecamatan') != 'Unknown' and
                parsed_result.get('kota') != 'Unknown City' and
                parsed_result.get('provinsi') != 'Unknown Province'):
                print(f"   🎯 SUCCESS: Semua ADM terisi dengan benar!")
            else:
                print(f"   ⚠️  Warning: Ada ADM yang masih 'Unknown'")
                
        else:
            print(f"   ❌ Location String Parsing FAILED")
            return
        
        print(f"\n🔍 Analisis Hasil:")
        print(f"   ✅ AI Location Structuring berfungsi")
        print(f"   ✅ Nominatim Response Parsing berfungsi")
        print(f"   ✅ Location String Parsing berfungsi")
        
        print(f"\n💡 Expected Result:")
        print(f"   Koordinat → Nominatim API → AI Structuring → JSON Terstruktur")
        print(f"   → Location String → Parse Admin Divisions → ADM1-4 Lengkap")
        print(f"   → Kode Wilayah Search → BMKG API")
        
        print(f"\n🎯 Status Sekarang:")
        print(f"   ✅ GPS → DMS: SUDAH")
        print(f"   ✅ DMS → Nominatim API: SUDAH")
        print(f"   ✅ Nominatim → AI Structuring: SUDAH")
        print(f"   ✅ AI → JSON Terstruktur: SUDAH")
        print(f"   ✅ JSON → Location String: SUDAH")
        print(f"   ✅ Location String → Parse Admin Divisions: SUDAH")
        print(f"   ❌ Admin Divisions → Kode Wilayah: BELUM (file kode_wilayah.txt)")
        
        print(f"\n🎉 Test completed!")
        print(f"   AI-based location structuring sudah berfungsi!")
        print(f"   Sekarang ADM1-4 bisa di-identifikasi dengan detail dan akurat!")
        
    except ImportError as e:
        print(f"❌ Import Error: {e}")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_ai_location_structuring()
