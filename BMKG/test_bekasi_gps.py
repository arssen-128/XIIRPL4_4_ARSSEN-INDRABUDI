#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Test script untuk menguji GPS mapping ke Bekasi
"""

import requests
import json
import time

def test_bekasi_gps():
    """Test GPS mapping untuk Bekasi"""
    try:
        print("=== TEST GPS BEKASI ===")
        
        base_url = "http://localhost:5000"
        
        # Koordinat Bekasi (contoh)
        bekasi_coords = {
            "latitude": -6.2383,
            "longitude": 106.9756,
            "accuracy": 10
        }
        
        print(f"Testing dengan koordinat Bekasi: {bekasi_coords}")
        
        payload = {
            "message": "cuaca di sini",
            "user_id": f"test_bekasi_{int(time.time())}",
            "location": bekasi_coords
        }
        
        response = requests.post(f"{base_url}/chat", json=payload)
        
        if response.status_code == 200:
            data = response.json()
            status = data.get('status')
            response_text = data.get('response', '')
            
            print(f"Status: {status}")
            print(f"Response: {response_text[:200]}...")
            
            if "bekasi" in response_text.lower():
                print("✅ SUCCESS: Sistem mendeteksi Bekasi!")
            elif "jakarta" in response_text.lower() or "kemayoran" in response_text.lower() or "gambir" in response_text.lower():
                print("❌ FAILED: Masih menggunakan Jakarta default!")
            else:
                print("⚠️  UNKNOWN: Response tidak jelas")
        else:
            print(f"❌ FAILED: Request failed with status {response.status_code}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_bekasi_gps()
