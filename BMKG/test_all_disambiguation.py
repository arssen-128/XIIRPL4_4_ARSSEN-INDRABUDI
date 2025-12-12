#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Test script untuk semua lokasi disambiguation
"""

import requests
import json
import time

def test_all_disambiguation_locations():
    """Test semua lokasi disambiguation"""
    try:
        print("=== TEST ALL DISAMBIGUATION LOCATIONS ===")
        
        base_url = "http://localhost:5000"
        
        # Test locations
        test_locations = [
            "tuban",
            "bandung",
            # Add more locations as needed
        ]
        
        for location in test_locations:
            print(f"\n--- Testing {location.title()} ---")
            
            # Test 1: Trigger disambiguation
            payload = {
                "message": f"cuaca di {location} sekarang",
                "user_id": f"test_{location}_{int(time.time())}"
            }
            
            response = requests.post(f"{base_url}/chat", json=payload)
            
            if response.status_code == 200:
                data = response.json()
                
                if data.get('status') == 'disambiguation_required':
                    print(f"✅ SUCCESS: ComboBox triggered for {location}")
                    
                    disambiguation_data = data.get('disambiguation_data')
                    if disambiguation_data:
                        options = disambiguation_data['combobox']['options']
                        print(f"   Options count: {len(options)}")
                        
                        # Test each option
                        for i, option in enumerate(options[:2], 1):  # Test first 2 options
                            print(f"\n   Testing option {i}: {option['label']}")
                            
                            # Test selection
                            selection_payload = {
                                "message": option['id'],
                                "user_id": f"test_{location}_{option['id']}_{int(time.time())}"
                            }
                            
                            selection_response = requests.post(f"{base_url}/chat", json=selection_payload)
                            
                            if selection_response.status_code == 200:
                                selection_data = selection_response.json()
                                print(f"   Status: {selection_data.get('status')}")
                                
                                if "tidak bisa mendapatkan data" in selection_data.get('response', ''):
                                    print(f"   ⚠️  WARNING: No data available for {option['label']}")
                                else:
                                    print(f"   ✅ SUCCESS: Data available for {option['label']}")
                            else:
                                print(f"   ❌ FAILED: Selection request failed")
                else:
                    print(f"❌ FAILED: ComboBox not triggered for {location}")
            else:
                print(f"❌ FAILED: Request failed for {location}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_all_disambiguation_locations()
