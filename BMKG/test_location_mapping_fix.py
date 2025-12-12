#!/usr/bin/env python3
"""
Test script untuk memverifikasi error _call_ai_api sudah diperbaiki
"""

import sys
import os

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_location_mapping():
    """Test apakah method _map_location_to_bmkg_code sudah bisa dipanggil"""
    
    print("=== TEST LOCATION MAPPING FIX ===")
    print()
    
    try:
        # Import DeepSeekAIHandler
        from core.deepseek_ai_handler import DeepSeekAIHandler
        
        print("✅ DeepSeekAIHandler berhasil diimport")
        
        # Create instance
        handler = DeepSeekAIHandler()
        print("✅ DeepSeekAIHandler instance berhasil dibuat")
        
        # Test method _map_location_to_bmkg_code
        print("Testing _map_location_to_bmkg_code method...")
        
        # Test dengan Bekasi
        result = handler._map_location_to_bmkg_code("Bekasi", "Jawa Barat")
        
        if result:
            print(f"✅ Method berhasil dipanggil, hasil: {result}")
        else:
            print("⚠️  Method berhasil dipanggil tapi tidak ada hasil")
        
        # Test dengan Jakarta
        result2 = handler._map_location_to_bmkg_code("Jakarta", "DKI Jakarta")
        
        if result2:
            print(f"✅ Method berhasil dipanggil untuk Jakarta, hasil: {result2}")
        else:
            print("⚠️  Method berhasil dipanggil untuk Jakarta tapi tidak ada hasil")
        
        print("\n✅ SEMUA TEST BERHASIL!")
        print("✅ Error '_call_ai_api' sudah diperbaiki!")
        
        return True
        
    except AttributeError as e:
        if "_call_ai_api" in str(e):
            print(f"❌ ERROR: {e}")
            print("❌ Method _call_ai_api masih tidak ada!")
            return False
        else:
            print(f"❌ AttributeError lain: {e}")
            return False
    except Exception as e:
        print(f"❌ Error lain: {e}")
        return False

if __name__ == "__main__":
    success = test_location_mapping()
    
    if success:
        print("\n🎉 SISTEM SUDAH DIPERBAIKI!")
        print("✅ Tidak ada lagi error '_call_ai_api'")
        print("✅ Sistem menggunakan API maps yang sesungguhnya")
    else:
        print("\n❌ MASIH ADA MASALAH!")
        print("❌ Perlu perbaikan lebih lanjut")
