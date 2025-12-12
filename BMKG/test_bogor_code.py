#!/usr/bin/env python3
"""
Test Bogor code specifically
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_bogor_code():
    """Test Bogor code specifically"""
    print("🚀 Testing Bogor Code Specifically...")
    
    try:
        from core.city_default_handler import CityDefaultHandler
        
        # Initialize handler
        handler = CityDefaultHandler()
        print(f"✅ City handler initialized")
        
        # Test Bogor specifically
        print(f"\n🧪 Testing Bogor:")
        bogor_result = handler.process_city_query("cuaca bogor")
        print(f"   Result: {bogor_result}")
        
        if bogor_result and bogor_result.get('code') == '32.71.01.1001':
            print("   ✅ Bogor code correct: 32.71.01.1001")
        else:
            print("   ❌ Bogor code incorrect")
        
        # Test other variations
        test_queries = [
            "cuaca di bogor",
            "bogor sekarang",
            "kota bogor"
        ]
        
        for query in test_queries:
            print(f"\n🧪 Testing '{query}':")
            result = handler.process_city_query(query)
            print(f"   Result: {result}")
        
        print(f"\n🎉 Bogor Code Test completed!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_bogor_code()
