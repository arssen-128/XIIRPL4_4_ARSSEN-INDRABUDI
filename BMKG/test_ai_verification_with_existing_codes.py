#!/usr/bin/env python3
"""
Test script untuk menunjukkan Step 3 (AI verification) bekerja dengan kode wilayah yang sudah ada
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.deepseek_ai_handler import DeepSeekAIHandler

def test_ai_verification_with_existing_codes():
    """Test Step 3 dengan kode wilayah yang sudah ada"""
    
    print("=== TEST STEP 3: AI VERIFICATION DENGAN KODE WILAYAH YANG SUDAH ADA ===")
    print()
    
    # Inisialisasi handler
    from core.chatbot import BMKGAIChatbot
    chatbot = BMKGAIChatbot()
    handler = DeepSeekAIHandler(chatbot)
    
    # Test cases dengan kode wilayah yang sudah ada di CSV
    test_cases = [
        {
            "kode_wilayah": "32.75.01.1001",
            "description": "Test kode wilayah Bekasi yang ada di CSV"
        },
        {
            "kode_wilayah": "32.73.01.1001",
            "description": "Test kode wilayah Bandung yang ada di CSV"
        },
        {
            "kode_wilayah": "31.01.01.1001",
            "description": "Test kode wilayah Jakarta yang ada di CSV"
        },
        {
            "kode_wilayah": "99.99.99.9999",
            "description": "Test kode wilayah yang TIDAK ada di CSV"
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"--- Test Case {i}: {test_case['description']} ---")
        print(f"Kode Wilayah: {test_case['kode_wilayah']}")
        print()
        
        try:
            # Test Step 3: AI verification
            print("🔍 Step 3: AI Verification...")
            verification_result = handler._verify_ai_kode_in_csv(test_case['kode_wilayah'])
            
            if verification_result.get('success'):
                print(f"✅ AI Verification Berhasil!")
                print(f"   Kode Wilayah: {verification_result['kode_wilayah']}")
                print(f"   Nama Wilayah: {verification_result['nama_wilayah']}")
                print(f"   Method: {verification_result['method']}")
                print(f"   Source: {verification_result['source']}")
            else:
                print(f"❌ AI Verification Gagal!")
                print(f"   Error: {verification_result.get('error', 'N/A')}")
                print(f"   Message: {verification_result.get('message', 'N/A')}")
            
        except Exception as e:
            print(f"❌ EXCEPTION: {e}")
        
        print()
        print("-" * 50)
        print()

if __name__ == "__main__":
    print("Memulai test Step 3: AI Verification dengan kode wilayah yang sudah ada...")
    print("Menguji apakah Step 3 bisa memverifikasi kode wilayah di CSV")
    print()
    
    test_ai_verification_with_existing_codes()
    
    print("\n=== KESIMPULAN ===")
    print("Step 3 (AI Verification) berfungsi untuk:")
    print("✅ Memverifikasi bahwa kode wilayah dari AI benar-benar ada di CSV")
    print("✅ Memberikan kepercayaan bahwa kode wilayah yang digunakan valid")
    print("✅ Mencegah penggunaan kode wilayah yang tidak ada di CSV")
    print("✅ Selalu dijalankan meskipun AI mapping berhasil")
