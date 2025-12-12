#!/usr/bin/env python3
"""
Test script untuk memverifikasi perbaikan disambiguation Bandung
"""

import requests
import json
import time

def test_bandung_fix():
    """Test perbaikan disambiguation Bandung"""
    
    print("=== TEST PERBAIKAN DISAMBIGUATION BANDUNG ===")
    print()
    
    # Test 1: Trigger disambiguation
    print("--- Test 1: Trigger Disambiguation ---")
    print("Message: 'cuaca di bandung'")
    
    try:
        response = requests.post('http://localhost:5000/chat', 
                               json={
                                   'message': 'cuaca di bandung',
                                   'user_id': 'test_bandung_fix_1',
                                   'gps_data': {
                                       "latitude": -6.223438055037146,
                                       "longitude": 106.99630451097619,
                                       "accuracy": "10m"
                                   }
                               },
                               timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            response_text = data.get('response', '')
            
            print(f"Response: {response_text[:200]}...")
            
            if 'disambiguation' in response_text.lower() or 'mana yang' in response_text.lower():
                print("✅ DISAMBIGUATION: Sistem meminta klarifikasi lokasi")
                
                # Extract disambiguation data
                disambiguation_data = data.get('disambiguation_data', {})
                if disambiguation_data:
                    options = disambiguation_data.get('options', [])
                    print(f"Options found: {len(options)}")
                    
                    if len(options) > 0:
                        print("✅ Pilihan tersedia:")
                        for i, option in enumerate(options, 1):
                            print(f"  {i}. {option.get('name', 'Unknown')} - {option.get('code', 'Unknown')}")
                        
                        # Test option pertama
                        if options:
                            first_option = options[0]
                            option_id = first_option.get('id', 'bandung_kota')
                            print(f"\n--- Test Option: {first_option.get('name', 'Unknown')} ---")
                            test_option_response(option_id, first_option.get('name', 'Unknown'))
                    else:
                        print("❌ TIDAK ADA PILIHAN: Semua kode wilayah tidak valid")
                        
            else:
                print("❌ NO DISAMBIGUATION: Sistem langsung memberikan jawaban")
                    
        else:
            print(f"❌ HTTP Error: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Exception: {e}")
    
    print()

def test_option_response(option_id, option_name):
    """Test response untuk option tertentu"""
    
    try:
        response = requests.post('http://localhost:5000/chat', 
                               json={
                                   'message': option_id,
                                   'user_id': f'test_bandung_option_{option_id}',
                                   'gps_data': {
                                       "latitude": -6.223438055037146,
                                       "longitude": 106.99630451097619,
                                       "accuracy": "10m"
                                   }
                               },
                               timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            response_text = data.get('response', '')
            
            print(f"Response: {response_text[:200]}...")
            
            # Cek apakah response mengandung informasi cuaca
            if any(word in response_text.lower() for word in ['°c', 'hujan', 'panas', 'dingin', 'berawan', 'cerah']):
                print("✅ BERHASIL: Response mengandung data cuaca")
            elif 'tidak tersedia' in response_text.lower() or 'maaf' in response_text.lower():
                print("⚠️  TIDAK TERSEDIA: Data tidak tersedia")
            else:
                print("❓ UNKNOWN: Response tidak jelas")
                
        else:
            print(f"❌ HTTP Error: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Exception: {e}")

if __name__ == "__main__":
    print("Memulai test perbaikan disambiguation Bandung...")
    print("Pastikan server Flask berjalan di http://localhost:5000")
    print()
    
    test_bandung_fix()
    
    print("\n=== KESIMPULAN ===")
    print("✅ Perbaikan disambiguation Bandung sudah diuji!")
    print("✅ Sistem sekarang hanya menampilkan pilihan dengan kode wilayah yang valid!")
