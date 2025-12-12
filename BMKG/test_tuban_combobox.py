#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Test script untuk menguji ComboBox Tuban yang sudah diperbaiki
"""

import requests
import json
import time

def test_tuban_combobox():
    """Test Tuban ComboBox implementation"""
    try:
        print("=== TEST TUBAN COMBOBOX ===")
        
        base_url = "http://localhost:5000"
        
        # Test 1: Send message that should trigger disambiguation
        print("\n--- Test 1: Send 'Cuaca di Tuban hujan gak bos?' untuk trigger ComboBox ---")
        
        payload = {
            "message": "Cuaca di Tuban hujan gak bos?",
            "user_id": f"test_tuban_{int(time.time())}"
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
                    
                    # Test 2: Try selection with tuban_bali
                    print(f"\n--- Test 2: Test selection dengan 'tuban_bali' ---")
                    
                    selection_payload = {
                        "message": "tuban_bali",
                        "user_id": f"test_tuban_bali_{int(time.time())}"
                    }
                    
                    selection_response = requests.post(f"{base_url}/chat", json=selection_payload)
                    
                    if selection_response.status_code == 200:
                        selection_data = selection_response.json()
                        print(f"Selection status: {selection_data.get('status')}")
                        print(f"Selection response: {selection_data.get('response')[:100]}...")
                        
                        if "Tuban" in selection_data.get('response', '') and "Bali" in selection_data.get('response', ''):
                            print("✅ SUCCESS: Tuban Bali selection worked!")
                        else:
                            print("❌ FAILED: Tuban Bali selection failed")
                    else:
                        print(f"❌ FAILED: Selection request failed with status {selection_response.status_code}")
                    
                    # Test 3: Try selection with tuban_jatim
                    print(f"\n--- Test 3: Test selection dengan 'tuban_jatim' ---")
                    
                    jatim_payload = {
                        "message": "tuban_jatim",
                        "user_id": f"test_tuban_jatim_{int(time.time())}"
                    }
                    
                    jatim_response = requests.post(f"{base_url}/chat", json=jatim_payload)
                    
                    if jatim_response.status_code == 200:
                        jatim_data = jatim_response.json()
                        print(f"Jatim status: {jatim_data.get('status')}")
                        print(f"Jatim response: {jatim_data.get('response')[:100]}...")
                        
                        if "Tuban" in jatim_data.get('response', '') and ("Jawa Timur" in jatim_data.get('response', '') or "Jatim" in jatim_data.get('response', '')):
                            print("✅ SUCCESS: Tuban Jawa Timur selection worked!")
                        else:
                            print("❌ FAILED: Tuban Jawa Timur selection failed")
                    else:
                        print(f"❌ FAILED: Jatim request failed with status {jatim_response.status_code}")
                        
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
    test_tuban_combobox()
