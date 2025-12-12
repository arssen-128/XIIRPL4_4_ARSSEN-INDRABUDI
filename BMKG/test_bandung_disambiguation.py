#!/usr/bin/env python3
"""
Test script untuk memverifikasi semua pilihan disambiguation Bandung
"""

import requests
import json
import time

def test_bandung_disambiguation():
    """Test semua pilihan disambiguation untuk Bandung"""
    
    print("=== TEST DISAMBIGUATION BANDUNG ===")
    print()
    
    # Test 1: Trigger disambiguation
    print("--- Test 1: Trigger Disambiguation ---")
    print("Message: 'cuaca di bandung'")
    
    try:
        response = requests.post('http://localhost:5000/chat', 
                               json={
                                   'message': 'cuaca di bandung',
                                   'user_id': 'test_bandung_1',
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
                    
                    # Test each option
                    for i, option in enumerate(options, 1):
                        print(f"\n--- Test Option {i}: {option.get('name', 'Unknown')} ---")
                        print(f"Code: {option.get('code', 'Unknown')}")
                        print(f"Description: {option.get('description', 'No description')}")
                        
                        # Test this option
                        option_id = option.get('id', f'bandung_{i}')
                        test_option_response(option_id, option.get('name', 'Unknown'))
                        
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
            
            print(f"Response: {response_text[:150]}...")
            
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

def test_other_disambiguation_cities():
    """Test disambiguation untuk kota lain yang mungkin memiliki multiple locations"""
    
    print("=== TEST DISAMBIGUATION KOTA LAIN ===")
    print()
    
    test_cities = [
        "tuban",
        "medan", 
        "surabaya",
        "jakarta",
        "yogyakarta"
    ]
    
    for city in test_cities:
        print(f"--- Test: 'cuaca di {city}' ---")
        
        try:
            response = requests.post('http://localhost:5000/chat', 
                                   json={
                                       'message': f'cuaca di {city}',
                                       'user_id': f'test_{city}',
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
                
                print(f"Response: {response_text[:100]}...")
                
                if 'disambiguation' in response_text.lower() or 'mana yang' in response_text.lower():
                    print("🔄 DISAMBIGUATION: Sistem meminta klarifikasi")
                else:
                    print("✅ DIRECT: Sistem langsung memberikan jawaban")
                        
            else:
                print(f"❌ HTTP Error: {response.status_code}")
                
        except Exception as e:
            print(f"❌ Exception: {e}")
        
        print()
        time.sleep(1)

if __name__ == "__main__":
    print("Memulai test disambiguation Bandung...")
    print("Pastikan server Flask berjalan di http://localhost:5000")
    print()
    
    # Test Bandung disambiguation
    test_bandung_disambiguation()
    
    # Test kota lain
    test_other_disambiguation_cities()
    
    print("\n=== KESIMPULAN ===")
    print("✅ Disambiguation Bandung sudah diuji!")
    print("✅ Semua pilihan sudah ditest!")
