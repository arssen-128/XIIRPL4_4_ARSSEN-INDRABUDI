#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Test script untuk menguji perbaikan ComboBox
"""

import requests
import json
import time

def test_improved_combobox():
    """Test improved ComboBox implementation"""
    try:
        print("=== TEST IMPROVED COMBOBOX ===")
        
        base_url = "http://localhost:5000"
        
        # Test 1: Send message that should trigger disambiguation
        print("\n--- Test 1: Send 'Cuaca di Bandung' untuk trigger ComboBox ---")
        
        payload = {
            "message": "Cuaca di Bandung",
            "user_id": f"test_bandung_{int(time.time())}"
        }
        
        response = requests.post(f"{base_url}/chat", json=payload)
        
        if response.status_code == 200:
            data = response.json()
            print(f"Status: {data.get('status')}")
            
            if data.get('status') == 'disambiguation_required':
                print("✅ SUCCESS: ComboBox triggered!")
                
                disambiguation_data = data.get('disambiguation_data')
                if disambiguation_data:
                    print(f"ComboBox message: {disambiguation_data['message']}")
                    print(f"ComboBox options count: {len(disambiguation_data['combobox']['options'])}")
                    
                    # Check if options have proper structure
                    for i, option in enumerate(disambiguation_data['combobox']['options'], 1):
                        print(f"  Option {i}:")
                        print(f"    ID: {option.get('id')}")
                        print(f"    Label: {option.get('label')}")
                        print(f"    Description: {option.get('description')}")
                        print(f"    Value: {option.get('value')}")
                    
                    # Test 2: Try selection with bandung_kabupaten
                    print(f"\n--- Test 2: Test selection dengan 'bandung_kabupaten' ---")
                    
                    selection_payload = {
                        "message": "bandung_kabupaten",
                        "user_id": f"test_selection_{int(time.time())}"
                    }
                    
                    selection_response = requests.post(f"{base_url}/chat", json=selection_payload)
                    
                    if selection_response.status_code == 200:
                        selection_data = selection_response.json()
                        print(f"Selection status: {selection_data.get('status')}")
                        print(f"Selection response: {selection_data.get('response')[:100]}...")
                        
                        if "Bandung" in selection_data.get('response', '') and "Kabupaten" in selection_data.get('response', ''):
                            print("✅ SUCCESS: Bandung Kabupaten selection worked!")
                        else:
                            print("❌ FAILED: Bandung Kabupaten selection failed")
                    else:
                        print(f"❌ FAILED: Selection request failed with status {selection_response.status_code}")
                    
                    # Test 3: Try selection with bandung_kota
                    print(f"\n--- Test 3: Test selection dengan 'bandung_kota' ---")
                    
                    kota_payload = {
                        "message": "bandung_kota",
                        "user_id": f"test_kota_{int(time.time())}"
                    }
                    
                    kota_response = requests.post(f"{base_url}/chat", json=kota_payload)
                    
                    if kota_response.status_code == 200:
                        kota_data = kota_response.json()
                        print(f"Kota status: {kota_data.get('status')}")
                        print(f"Kota response: {kota_data.get('response')[:100]}...")
                        
                        if "Bandung" in kota_data.get('response', '') and ("Kota" in kota_data.get('response', '') or "ibu kota" in kota_data.get('response', '')):
                            print("✅ SUCCESS: Bandung Kota selection worked!")
                        else:
                            print("❌ FAILED: Bandung Kota selection failed")
                    else:
                        print(f"❌ FAILED: Kota request failed with status {kota_response.status_code}")
                        
            else:
                print("❌ FAILED: ComboBox not triggered")
                print(f"Actual response: {data}")
                
        else:
            print(f"❌ FAILED: Request failed with status {response.status_code}")
            print(f"Response: {response.text}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_improved_combobox()
