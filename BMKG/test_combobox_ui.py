#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Test script untuk menguji ComboBox UI yang sudah diperbaiki
"""

import requests
import json
import time

def test_combobox_ui():
    """Test ComboBox UI improvements"""
    try:
        print("=== TEST COMBOBOX UI IMPROVEMENTS ===")
        
        base_url = "http://localhost:5000"
        
        # Test 1: Send message that should trigger disambiguation
        print("\n--- Test 1: Send 'Cuaca di Tuban' untuk trigger ComboBox ---")
        
        payload = {
            "message": "Cuaca di Tuban",
            "user_id": f"test_ui_{int(time.time())}"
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
                    
                    # Test 2: Try different selection methods
                    print(f"\n--- Test 2: Test selection methods ---")
                    
                    # Test with location ID
                    selection_payload = {
                        "message": "tuban_bali",
                        "user_id": payload['user_id']
                    }
                    
                    selection_response = requests.post(f"{base_url}/chat", json=selection_payload)
                    
                    if selection_response.status_code == 200:
                        selection_data = selection_response.json()
                        print(f"Selection status: {selection_data.get('status')}")
                        print(f"Selection response: {selection_data.get('response')[:100]}...")
                        
                        if "Tuban" in selection_data.get('response', '') and "Bali" in selection_data.get('response', ''):
                            print("✅ SUCCESS: Location ID selection worked!")
                        else:
                            print("❌ FAILED: Location ID selection failed")
                    else:
                        print(f"❌ FAILED: Selection request failed with status {selection_response.status_code}")
                    
                    # Test with numeric selection
                    numeric_payload = {
                        "message": "1",
                        "user_id": f"test_numeric_{int(time.time())}"
                    }
                    
                    numeric_response = requests.post(f"{base_url}/chat", json=numeric_payload)
                    
                    if numeric_response.status_code == 200:
                        numeric_data = numeric_response.json()
                        print(f"Numeric status: {numeric_data.get('status')}")
                        print(f"Numeric response: {numeric_data.get('response')[:100]}...")
                        
                        if "Tuban" in numeric_data.get('response', ''):
                            print("✅ SUCCESS: Numeric selection worked!")
                        else:
                            print("❌ FAILED: Numeric selection failed")
                    else:
                        print(f"❌ FAILED: Numeric request failed with status {numeric_response.status_code}")
                        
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
    test_combobox_ui()
