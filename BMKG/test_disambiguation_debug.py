#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Test script untuk debug disambiguation system
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.location_disambiguation_handler import LocationDisambiguationSystem

def test_disambiguation_system():
    """Test disambiguation system directly"""
    try:
        print("=== TEST DISAMBIGUATION SYSTEM DIRECTLY ===")
        
        # Initialize system
        disambiguation_system = LocationDisambiguationSystem()
        
        # Test 1: Check if bandung_kabupaten exists
        print("\n--- Test 1: Check bandung_kabupaten ---")
        location_data = disambiguation_system.get_location_by_id('bandung_kabupaten')
        print(f"Location data: {location_data}")
        
        if location_data:
            print("✅ SUCCESS: bandung_kabupaten found!")
            print(f"  Name: {location_data['name']}")
            print(f"  Code: {location_data['code']}")
            print(f"  Description: {location_data['description']}")
        else:
            print("❌ FAILED: bandung_kabupaten not found")
        
        # Test 2: Check if bandung_kota exists
        print("\n--- Test 2: Check bandung_kota ---")
        location_data = disambiguation_system.get_location_by_id('bandung_kota')
        print(f"Location data: {location_data}")
        
        if location_data:
            print("✅ SUCCESS: bandung_kota found!")
            print(f"  Name: {location_data['name']}")
            print(f"  Code: {location_data['code']}")
            print(f"  Description: {location_data['description']}")
        else:
            print("❌ FAILED: bandung_kota not found")
        
        # Test 3: Check detect_multiple_locations for bandung
        print("\n--- Test 3: Check detect_multiple_locations for bandung ---")
        multiple_locations = disambiguation_system.detect_multiple_locations('bandung')
        print(f"Multiple locations: {multiple_locations}")
        
        if multiple_locations:
            print("✅ SUCCESS: Multiple locations found!")
            for i, location in enumerate(multiple_locations, 1):
                print(f"  {i}. {location['name']} ({location['id']})")
        else:
            print("❌ FAILED: No multiple locations found")
        
        # Test 4: Check generate_disambiguation_response
        print("\n--- Test 4: Check generate_disambiguation_response ---")
        response = disambiguation_system.generate_disambiguation_response('bandung', 'cuaca')
        print(f"Response: {response}")
        
        if response:
            print("✅ SUCCESS: Disambiguation response generated!")
            print(f"  Message: {response['message']}")
            print(f"  Options count: {len(response['combobox']['options'])}")
        else:
            print("❌ FAILED: No disambiguation response generated")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_disambiguation_system()
