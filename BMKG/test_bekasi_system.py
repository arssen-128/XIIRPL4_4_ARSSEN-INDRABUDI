#!/usr/bin/env python3
"""
Test script untuk memverifikasi sistem memberikan jawaban Bekasi
"""

import requests
import json
import time

def test_bekasi_location():
    """Test apakah sistem memberikan jawaban untuk Bekasi"""
    
    print("=== TEST SISTEM BEKASI LOCATION ===")
    print()
    
    # Test data
    test_message = "Bagaimana prakiraan cuaca hari ini?"
    test_user_id = "test_bekasi_user"
    
    # Simulasi GPS data Bekasi
    gps_data = {
        "latitude": -6.223438055037146,
        "longitude": 106.99630451097619,
        "accuracy": "10m"
    }
    
    print(f"Test message: '{test_message}'")
    print(f"GPS data: {gps_data}")
    print()
    
    try:
        # Kirim request ke chatbot
        response = requests.post('http://localhost:5000/chat', 
                               json={
                                   'message': test_message,
                                   'user_id': test_user_id,
                                   'gps_data': gps_data
                               },
                               timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            
            print("✅ Response berhasil diterima")
            print(f"Response: {data.get('response', 'No response')}")
            print()
            
            # Cek apakah response mengandung "Bekasi" atau "Gambir"
            response_text = data.get('response', '').lower()
            
            if 'bekasi' in response_text:
                print("✅ BERHASIL: Sistem memberikan jawaban untuk Bekasi!")
                return True
            elif 'gambir' in response_text:
                print("❌ GAGAL: Sistem masih memberikan jawaban untuk Gambir")
                return False
            else:
                print("⚠️  AMBIGU: Tidak ada indikasi lokasi yang jelas")
                return False
                
        else:
            print(f"❌ HTTP Error: {response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ Koneksi gagal: Server Flask tidak berjalan")
        print("   Jalankan: python app.py")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    print("Memulai test sistem Bekasi...")
    print("Pastikan server Flask berjalan di http://localhost:5000")
    print()
    
    success = test_bekasi_location()
    
    print("\n=== HASIL AKHIR ===")
    if success:
        print("✅ Sistem sudah memberikan jawaban untuk Bekasi!")
    else:
        print("❌ Sistem masih perlu perbaikan")
