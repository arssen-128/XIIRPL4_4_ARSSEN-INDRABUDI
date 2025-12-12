#!/usr/bin/env python3
"""
Test verification untuk city default handler
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_city_default_verification():
    """Test verification untuk city default handler"""
    print("🚀 Testing City Default Handler Verification...")
    
    try:
        from core.city_default_handler import CityDefaultHandler
        
        # Initialize handler
        handler = CityDefaultHandler()
        print(f"✅ City handler initialized")
        print(f"📊 Loaded {len(handler.city_codes)} city codes")
        
        # Test Jakarta
        print(f"\n🧪 Testing Jakarta:")
        jakarta_result = handler.process_city_query("cuaca di jakarta sekarang")
        print(f"   Result: {jakarta_result}")
        
        if jakarta_result and jakarta_result.get('code') == '31.71.01.1001':
            print("   ✅ Jakarta code correct: 31.71.01.1001")
        else:
            print("   ❌ Jakarta code incorrect")
        
        # Test other cities
        test_cities = [
            "cuaca di bandung",
            "cuaca di surabaya", 
            "cuaca di medan",
            "cuaca di balikpapan"
        ]
        
        for query in test_cities:
            print(f"\n🧪 Testing {query}:")
            result = handler.process_city_query(query)
            print(f"   Result: {result}")
        
        print(f"\n🎉 City Default Handler Verification completed!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_city_default_verification()
