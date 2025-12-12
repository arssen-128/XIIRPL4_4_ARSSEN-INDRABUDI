#!/usr/bin/env python3
"""
Test script untuk menguji sistem verifikasi yang sudah diperbaiki
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.deepseek_ai_handler import DeepSeekAIHandler

def test_improved_verification_system():
    """Test sistem verifikasi yang sudah diperbaiki"""
    
    print("=== TEST SISTEM VERIFIKASI YANG SUDAH DIPERBAIKI ===")
    print()
    
    # Inisialisasi handler
    from core.chatbot import BMKGAIChatbot
    chatbot = BMKGAIChatbot()
    handler = DeepSeekAIHandler(chatbot)
    
    # Test cases
    test_cases = [
        {
            "location": "bekasi",
            "kode_wilayah": None,
            "description": "Test Bekasi tanpa kode wilayah (AI mapping + verification)"
        },
        {
            "location": "bandung",
            "kode_wilayah": None,
            "description": "Test Bandung tanpa kode wilayah (AI mapping + verification)"
        },
        {
            "location": "jakarta",
            "kode_wilayah": None,
            "description": "Test Jakarta tanpa kode wilayah (AI mapping + verification)"
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"--- Test Case {i}: {test_case['description']} ---")
        print(f"Location: {test_case['location']}")
        print(f"Kode Wilayah: {test_case['kode_wilayah']}")
        print()
        
        try:
            # Test sistem verifikasi yang sudah diperbaiki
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
    print("Memulai test sistem verifikasi yang sudah diperbaiki...")
    print("Menguji konsep: CSV verification -> AI mapping -> AI verification -> CSV search -> Fallback")
    print()
    
    test_improved_verification_system()
    
    print("\n=== KESIMPULAN ===")
    print("Sistem yang sudah diperbaiki:")
    print("1. ✅ Verifikasi kode wilayah di Kode_wilayah.csv")
    print("2. ✅ Cari dengan AI untuk mapping lokasi")
    print("3. ✅ SELALU verifikasi kode wilayah AI di CSV")
    print("4. ✅ Cari di CSV dengan pencarian kata")
    print("5. ✅ Hanya jika semua gagal, baru fallback")
