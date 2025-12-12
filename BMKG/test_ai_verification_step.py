#!/usr/bin/env python3
"""
Test script khusus untuk melihat Step 3 (AI verification) bekerja
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.deepseek_ai_handler import DeepSeekAIHandler

def test_ai_verification_step():
    """Test khusus Step 3: AI verification"""
    
    print("=== TEST STEP 3: AI VERIFICATION ===")
    print()
    
    # Inisialisasi handler
    from core.chatbot import BMKGAIChatbot
    chatbot = BMKGAIChatbot()
    handler = DeepSeekAIHandler(chatbot)
    
    # Test cases dengan kode wilayah yang sudah ada (untuk memaksa AI mapping)
    test_cases = [
        {
            "location": "bekasi",
            "kode_wilayah": None,
            "description": "Test Bekasi - AI mapping + verification"
        },
        {
            "location": "bandung",
            "kode_wilayah": None,
            "description": "Test Bandung - AI mapping + verification"
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"--- Test Case {i}: {test_case['description']} ---")
        print(f"Location: {test_case['location']}")
        print()
        
        try:
            # Test Step 2: AI mapping
            print("🔍 Step 2: AI Mapping...")
            ai_result = handler._ai_location_to_kode_wilayah_mapping(test_case['location'])
            
            if ai_result and ai_result.get('success'):
                print(f"✅ AI Mapping Berhasil: {ai_result['kode_wilayah']}")
                
                # Test Step 3: AI verification
                print("🔍 Step 3: AI Verification...")
                verification_result = handler._verify_ai_kode_in_csv(ai_result['kode_wilayah'])
                
                if verification_result.get('success'):
                    print(f"✅ AI Verification Berhasil!")
                    print(f"   Kode Wilayah: {verification_result['kode_wilayah']}")
                    print(f"   Nama Wilayah: {verification_result['nama_wilayah']}")
                    print(f"   Method: {verification_result['method']}")
                else:
                    print(f"❌ AI Verification Gagal!")
                    print(f"   Error: {verification_result.get('error', 'N/A')}")
                    print(f"   Message: {verification_result.get('message', 'N/A')}")
            else:
                print(f"❌ AI Mapping Gagal!")
                print(f"   Error: {ai_result.get('error', 'N/A')}")
            
        except Exception as e:
            print(f"❌ EXCEPTION: {e}")
        
        print()
        print("-" * 50)
        print()

if __name__ == "__main__":
    print("Memulai test Step 3: AI Verification...")
    print("Menguji apakah kode wilayah dari AI benar-benar ada di CSV")
    print()
    
    test_ai_verification_step()
    
    print("\n=== KESIMPULAN ===")
    print("Step 3 (AI Verification) berfungsi untuk:")
    print("✅ Memverifikasi bahwa kode wilayah dari AI benar-benar ada di CSV")
    print("✅ Memberikan kepercayaan bahwa kode wilayah yang digunakan valid")
    print("✅ Mencegah penggunaan kode wilayah yang tidak ada di CSV")
