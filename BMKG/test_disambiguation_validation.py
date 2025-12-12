#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Test script untuk validasi kode wilayah disambiguation
"""

from core.location_disambiguation_handler import LocationDisambiguationSystem

def test_disambiguation_validation():
    """Test validasi kode wilayah untuk disambiguation"""
    try:
        print("=== TEST DISAMBIGUATION VALIDATION ===")
        
        system = LocationDisambiguationSystem()
        
        # Test Tuban locations
        print("\n--- Test Tuban locations ---")
        locations = system.detect_multiple_locations('tuban')
        print(f"Valid locations found: {len(locations)}")
        
        for i, loc in enumerate(locations, 1):
            print(f"{i}. {loc['name']}")
            print(f"   Code: {loc['code']}")
            print(f"   Province: {loc['province']}")
            print(f"   Description: {loc['description']}")
            print()
        
        # Test Bandung locations
        print("\n--- Test Bandung locations ---")
        bandung_locations = system.detect_multiple_locations('bandung')
        print(f"Valid Bandung locations found: {len(bandung_locations)}")
        
        for i, loc in enumerate(bandung_locations, 1):
            print(f"{i}. {loc['name']}")
            print(f"   Code: {loc['code']}")
            print()
        
        # Test individual code validation
        print("\n--- Test individual code validation ---")
        test_codes = [
            "35.23.16.1003",  # Tuban Jatim
            "51.03.01.1001",  # Tuban Bali
            "91.01.01.1001",  # Tuban Papua (updated)
            "91.01.15",       # Old invalid code
        ]
        
        for code in test_codes:
            is_valid = system.validate_bmkg_code(code)
            print(f"Code {code}: {'VALID' if is_valid else 'INVALID'}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_disambiguation_validation()
