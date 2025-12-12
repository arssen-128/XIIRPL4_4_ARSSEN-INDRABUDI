#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Test script untuk menguji ComboBox disambiguation di web interface
"""

import requests
import json
import time

def test_combobox_disambiguation():
    """Test ComboBox disambiguation via Flask endpoint"""
    try:
        print("=== TEST COMBOBOX DISAMBIGUATION ===")
        
        base_url = "http://localhost:5000"
        
        # Test 1: Send message that should trigger disambiguation
        print("\n--- Test 1: Send 'Cuaca di Tuban' ---")
        
        payload = {
            "message": "Cuaca di Tuban",
            "user_id": f"test_combobox_{int(time.time())}"
        }
        
        response = requests.post(f"{base_url}/chat", json=payload)
        
        if response.status_code == 200:
            data = response.json()
            print(f"Status: {data.get('status')}")
            print(f"Response: {data.get('response')}")
            
            if data.get('status') == 'disambiguation_required':
                print("✅ SUCCESS: Disambiguation triggered!")
                
                disambiguation_data = data.get('disambiguation_data')
                if disambiguation_data:
                    print(f"Disambiguation message: {disambiguation_data['message']}")
                    print(f"ComboBox options: {len(disambiguation_data['combobox']['options'])}")
                    
                    for i, option in enumerate(disambiguation_data['combobox']['options'], 1):
                        print(f"  {i}. {option['label']} ({option['value']})")
                        print(f"     Description: {option['description']}")
                    
                    # Test 2: User selects option 1 (Tuban Jawa Timur)
                    print(f"\n--- Test 2: User selects option 1 (Tuban Jawa Timur) ---")
                    
                    selection_payload = {
                        "message": "tuban_jatim",
                        "user_id": payload['user_id'],
                        "session_data": disambiguation_data['session_data']
                    }
                    
                    selection_response = requests.post(f"{base_url}/chat", json=selection_payload)
                    
                    if selection_response.status_code == 200:
                        selection_data = selection_response.json()
                        print(f"Selection status: {selection_data.get('status')}")
                        print(f"Selection response: {selection_data.get('response')}")
                        
                        if "Tuban" in selection_data.get('response', '') and "Jawa Timur" in selection_data.get('response', ''):
                            print("✅ SUCCESS: Weather response generated for Tuban Jawa Timur!")
                        else:
                            print("❌ FAILED: Weather response not generated correctly")
                    else:
                        print(f"❌ FAILED: Selection request failed with status {selection_response.status_code}")
                        
            else:
                print("❌ FAILED: Disambiguation not triggered")
                print(f"Actual response: {data}")
                
        else:
            print(f"❌ FAILED: Request failed with status {response.status_code}")
            print(f"Response: {response.text}")
        
        # Test 3: Single location (should not trigger disambiguation)
        print(f"\n--- Test 3: Send 'Cuaca di Jakarta' ---")
        
        payload_3 = {
            "message": "Cuaca di Jakarta",
            "user_id": f"test_jakarta_{int(time.time())}"
        }
        
        response_3 = requests.post(f"{base_url}/chat", json=payload_3)
        
        if response_3.status_code == 200:
            data_3 = response_3.json()
            print(f"Status: {data_3.get('status')}")
            
            if data_3.get('status') == 'disambiguation_required':
                print("❌ UNEXPECTED: Disambiguation triggered for Jakarta")
            else:
                print("✅ SUCCESS: No disambiguation for Jakarta (as expected)")
        else:
            print(f"❌ FAILED: Jakarta request failed with status {response_3.status_code}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_combobox_disambiguation()
