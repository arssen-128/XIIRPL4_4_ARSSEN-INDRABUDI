#!/usr/bin/env python3
"""
Test city default codes untuk Sulawesi Tengah
"""

import json

def test_city_default_codes():
    """Test apakah city_default_codes.json sudah benar"""
    
    print("=== TEST CITY DEFAULT CODES ===")
    print()
    
    try:
        with open('core/city_default_codes.json', 'r', encoding='utf-8') as f:
            city_codes = json.load(f)
        
        sulteng_variants = ['sulteng', 'sulawesi tengah', 'palu', 'kota palu']
        
        for variant in sulteng_variants:
            if variant in city_codes:
                code = city_codes[variant]
                print(f"✅ '{variant}': {code}")
            else:
                print(f"❌ '{variant}': NOT FOUND")
                
    except Exception as e:
        print(f"❌ Error reading city_default_codes.json: {e}")
    
    print()

if __name__ == "__main__":
    test_city_default_codes()
