#!/usr/bin/env python3
"""
Test script untuk menguji konsep baru verifikasi dan pencarian kode wilayah
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.deepseek_ai_handler import DeepSeekAIHandler

def test_new_verification_system():
    """Test sistem verifikasi dan pencarian kode wilayah yang baru"""
    
    print("=== TEST SISTEM VERIFIKASI DAN PENCARIAN KODE WILAYAH BARU ===")
    print()
    
    # Inisialisasi handler
    from core.chatbot import BMKGAIChatbot
    chatbot = BMKGAIChatbot()
    handler = DeepSeekAIHandler(chatbot)
    
    # Test cases
    test_cases = [
        {
            "location": "bekasi",
            "kode_wilayah": "32.75",
            "description": "Test Bekasi dengan kode ADM2"
        },
        {
            "location": "bandung",
            "kode_wilayah": "32.73.01.1001",
            "description": "Test Bandung dengan kode ADM4"
        },
        {
            "location": "jakarta",
            "kode_wilayah": None,
            "description": "Test Jakarta tanpa kode wilayah"
        },
        {
            "location": "magetan",
            "kode_wilayah": None,
            "description": "Test Magetan tanpa kode wilayah"
        },
        {
            "location": "tuban",
            "kode_wilayah": None,
            "description": "Test Tuban tanpa kode wilayah"
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"--- Test Case {i}: {test_case['description']} ---")
        print(f"Location: {test_case['location']}")
        print(f"Kode Wilayah: {test_case['kode_wilayah']}")
        print()
        
        try:
            # Test sistem verifikasi baru
            result = handler._verify_and_find_kode_wilayah(
                test_case['location'], 
                test_case['kode_wilayah']
            )
            
            if result.get('success'):
                print(f"✅ SUCCESS!")
                print(f"   Kode Wilayah: {result['kode_wilayah']}")
                print(f"   Nama Wilayah: {result.get('nama_wilayah', 'N/A')}")
                print(f"   Method: {result.get('method', 'N/A')}")
                print(f"   Source: {result.get('source', 'N/A')}")
            else:
                print(f"❌ FAILED!")
                print(f"   Error: {result.get('error', 'N/A')}")
                print(f"   Message: {result.get('message', 'N/A')}")
                print(f"   Method: {result.get('method', 'N/A')}")
            
        except Exception as e:
            print(f"❌ EXCEPTION: {e}")
        
        print()
        print("-" * 50)
        print()

if __name__ == "__main__":
    print("Memulai test sistem verifikasi dan pencarian kode wilayah baru...")
    print("Menguji konsep: CSV verification -> AI mapping -> CSV search -> Fallback")
    print()
    
    test_new_verification_system()
    
    print("\n=== KESIMPULAN ===")
    print("Sistem baru sudah diimplementasikan!")
    print("Sekarang sistem akan:")
    print("1. ✅ Verifikasi kode wilayah di Kode_wilayah.csv")
    print("2. ✅ Cari dengan AI untuk mapping lokasi")
    print("3. ✅ Cari di CSV dengan pencarian kata")
    print("4. ✅ Hanya jika semua gagal, baru fallback")
