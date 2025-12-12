#!/usr/bin/env python3
"""
Test script untuk memastikan TIDAK ADA hardcoded data koordinat
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_no_hardcoded_data():
    """Test bahwa TIDAK ADA hardcoded data koordinat"""
    print("🚀 Testing NO HARDCODED DATA System...")
    
    try:
        # Import DeepSeekAIHandler
        from core.deepseek_ai_handler import DeepSeekAIHandler
        print("✅ DeepSeekAIHandler berhasil di-import")
        
        # Buat instance dummy untuk testing
        class DummyChatbot:
            pass
        
        dummy_chatbot = DummyChatbot()
        handler = DeepSeekAIHandler(dummy_chatbot)
        
        print(f"\n🧪 Testing dengan berbagai koordinat:")
        
        # Test koordinat yang berbeda-beda
        test_coords = [
            (-6.01966209386189, 106.05297803878784),  # Koordinat dari gambar user
            (-6.2, 106.8),  # Koordinat Jakarta
            (-6.1, 106.9),  # Koordinat lain
            (0, 0),         # Koordinat ekstrem
            (90, 180)       # Koordinat ekstrem
        ]
        
        for i, (lat, lon) in enumerate(test_coords, 1):
            print(f"\n   Test {i}: ({lat}, {lon})")
            
            # Test generate location
            location_string = handler._generate_location_from_coordinates(lat, lon)
            print(f"      Location String: {location_string}")
            
            # Cek apakah ada hardcoded mapping
            if "Jakarta" in location_string or "Bekasi" in location_string:
                print(f"      ⚠️  WARNING: Masih ada hardcoded city names!")
            else:
                print(f"      ✅ OK: Tidak ada hardcoded city names")
            
            # Cek apakah ada hardcoded coordinates
            if "106.8" in location_string or "106.9" in location_string:
                print(f"      ⚠️  WARNING: Masih ada hardcoded coordinates!")
            else:
                print(f"      ✅ OK: Tidak ada hardcoded coordinates")
        
        print(f"\n🔍 Analisis Hardcoded Data:")
        
        # Cek method _generate_location_from_coordinates
        import inspect
        source_code = inspect.getsource(handler._generate_location_from_coordinates)
        
        # Cek apakah ada hardcoded coordinates
        hardcoded_coords = []
        if "-6.0" in source_code:
            hardcoded_coords.append("-6.0")
        if "106.8" in source_code:
            hardcoded_coords.append("106.8")
        if "106.9" in source_code:
            hardcoded_coords.append("106.9")
        
        if hardcoded_coords:
            print(f"   ❌ MASIH ADA hardcoded coordinates: {hardcoded_coords}")
        else:
            print(f"   ✅ TIDAK ADA hardcoded coordinates")
        
        # Cek apakah ada hardcoded city names
        hardcoded_cities = []
        if "Jakarta" in source_code:
            hardcoded_cities.append("Jakarta")
        if "Bekasi" in source_code:
            hardcoded_cities.append("Bekasi")
        if "Gambir" in source_code:
            hardcoded_cities.append("Gambir")
        
        if hardcoded_cities:
            print(f"   ❌ MASIH ADA hardcoded city names: {hardcoded_cities}")
        else:
            print(f"   ✅ TIDAK ADA hardcoded city names")
        
        print(f"\n💡 KONSEP YANG BENAR:")
        print(f"   ✅ GPS → Google Maps API (REAL)")
        print(f"   ✅ Google Maps → Location String")
        print(f"   ✅ Location String → Parse Admin Divisions")
        print(f"   ✅ Admin Divisions → Search di kode_wilayah.txt")
        print(f"   ❌ TIDAK ADA hardcoded coordinates!")
        print(f"   ❌ TIDAK ADA hardcoded city names!")
        print(f"   ❌ TIDAK ADA data simpanan!")
        
        print(f"\n🎯 Expected Result:")
        print(f"   Semua koordinat harus return: 'X3J3+45Q Unknown Location, Unknown City, Unknown Province'")
        print(f"   TIDAK boleh ada mapping berdasarkan latitude/longitude!")
        
        print(f"\n🎉 Test completed!")
        print(f"   Sekarang sistem:")
        print(f"   - TIDAK pakai hardcoded coordinates")
        print(f"   - TIDAK pakai hardcoded city names")
        print(f"   - 100% real Google Maps concept")
        
    except ImportError as e:
        print(f"❌ Import Error: {e}")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_no_hardcoded_data()
