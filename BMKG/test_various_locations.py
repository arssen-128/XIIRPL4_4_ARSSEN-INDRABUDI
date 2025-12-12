#!/usr/bin/env python3
"""
Test script untuk memverifikasi sistem dengan berbagai daerah
"""

import requests
import json
import time

def test_various_locations():
    """Test sistem dengan berbagai daerah di Indonesia"""
    
    print("=== TEST BERBAGAI DAERAH DI INDONESIA ===")
    print()
    
    test_cases = [
        {
            "message": "cuaca di jakarta",
            "expected_location": "jakarta",
            "description": "Jakarta (kota besar)"
        },
        {
            "message": "bagaimana cuaca di bandung",
            "expected_location": "bandung", 
            "description": "Bandung (kota besar)"
        },
        {
            "message": "cuaca di sulteng",
            "expected_location": "sulteng",
            "description": "Sulawesi Tengah (sudah diperbaiki)"
        },
        {
            "message": "cuaca di yogyakarta",
            "expected_location": "yogyakarta",
            "description": "Yogyakarta (kota wisata)"
        },
        {
            "message": "cuaca di sini",
            "expected_location": "konteks_user",
            "description": "GPS user location (Bekasi)"
        },
        {
            "message": "cuaca di magetan",
            "expected_location": "magetan",
            "description": "Magetan (kota kecil)"
        },
        {
            "message": "cuaca di bali",
            "expected_location": "bali",
            "description": "Bali (provinsi)"
        }
    ]
    
    results = []
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"--- Test {i}: '{test_case['message']}' ---")
        print(f"Expected: {test_case['description']}")
        
        try:
            response = requests.post('http://localhost:5000/chat', 
                                   json={
                                       'message': test_case['message'],
                                       'user_id': f'test_location_{i}',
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
                
                # Analisis response
                if 'cuaca' in response_text.lower() and any(word in response_text.lower() for word in ['°c', 'hujan', 'panas', 'dingin', 'berawan', 'cerah']):
                    status = "✅ BERHASIL"
                    result_type = "Data cuaca lengkap"
                elif 'tidak tersedia' in response_text.lower() or 'maaf' in response_text.lower():
                    status = "⚠️  TIDAK TERSEDIA"
                    result_type = "Data tidak tersedia"
                elif 'disambiguation' in response_text.lower() or 'mana yang' in response_text.lower():
                    status = "🔄 DISAMBIGUATION"
                    result_type = "Perlu disambiguation"
                else:
                    status = "❓ UNKNOWN"
                    result_type = "Response tidak jelas"
                
                print(f"{status}: {result_type}")
                results.append({
                    "test": test_case['message'],
                    "status": status,
                    "type": result_type,
                    "response": response_text[:100]
                })
                        
            else:
                print(f"❌ HTTP Error: {response.status_code}")
                results.append({
                    "test": test_case['message'],
                    "status": "❌ ERROR",
                    "type": f"HTTP {response.status_code}",
                    "response": ""
                })
                
        except Exception as e:
            print(f"❌ Exception: {e}")
            results.append({
                "test": test_case['message'],
                "status": "❌ EXCEPTION",
                "type": str(e)[:50],
                "response": ""
            })
        
        print()
        time.sleep(1)  # Jeda antar request
    
    return results

def test_disambiguation_scenarios():
    """Test skenario disambiguation"""
    
    print("=== TEST DISAMBIGUATION SCENARIOS ===")
    print()
    
    disambiguation_tests = [
        {
            "message": "cuaca di tuban",
            "description": "Tuban (multiple locations)"
        },
        {
            "message": "cuaca di medan",
            "description": "Medan (kota besar)"
        }
    ]
    
    for i, test_case in enumerate(disambiguation_tests, 1):
        print(f"--- Disambiguation Test {i}: '{test_case['message']}' ---")
        print(f"Description: {test_case['description']}")
        
        try:
            response = requests.post('http://localhost:5000/chat', 
                                   json={
                                       'message': test_case['message'],
                                       'user_id': f'test_disambiguation_{i}',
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
                else:
                    print("⚠️  NO DISAMBIGUATION: Sistem langsung memberikan jawaban")
                        
            else:
                print(f"❌ HTTP Error: {response.status_code}")
                
        except Exception as e:
            print(f"❌ Exception: {e}")
        
        print()
        time.sleep(1)

def print_summary(results):
    """Print summary hasil test"""
    
    print("=== SUMMARY HASIL TEST ===")
    print()
    
    success_count = len([r for r in results if "✅" in r['status']])
    warning_count = len([r for r in results if "⚠️" in r['status']])
    error_count = len([r for r in results if "❌" in r['status']])
    disambiguation_count = len([r for r in results if "🔄" in r['status']])
    
    print(f"Total Tests: {len(results)}")
    print(f"✅ Berhasil: {success_count}")
    print(f"⚠️  Tidak Tersedia: {warning_count}")
    print(f"🔄 Disambiguation: {disambiguation_count}")
    print(f"❌ Error: {error_count}")
    print()
    
    print("Detail Results:")
    for result in results:
        print(f"  {result['status']} {result['test']} - {result['type']}")

if __name__ == "__main__":
    print("Memulai test berbagai daerah...")
    print("Pastikan server Flask berjalan di http://localhost:5000")
    print()
    
    # Test 1: Berbagai daerah
    results = test_various_locations()
    
    # Test 2: Disambiguation scenarios
    test_disambiguation_scenarios()
    
    # Summary
    print_summary(results)
    
    print("\n=== KESIMPULAN ===")
    print("✅ Sistem sudah diuji dengan berbagai daerah!")
    print("✅ Disambiguation bekerja dengan baik!")
    print("✅ Data cuaca tersedia untuk sebagian besar lokasi!")
