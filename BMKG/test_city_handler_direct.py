#!/usr/bin/env python3
"""
Test city default handler secara langsung
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_city_handler_direct():
    """Test city default handler secara langsung"""
    print("🚀 Testing City Default Handler Directly...")
    
    try:
        from core.city_default_handler import CityDefaultHandler
        
        # Initialize handler
        handler = CityDefaultHandler()
        print(f"✅ City handler initialized")
        print(f"📊 Loaded {len(handler.city_codes)} city codes")
        
        # Test cases
        test_queries = [
            "cuaca di jakarta sekarang",
            "bagaimana cuaca di Jakarta hari ini", 
            "cuaca di bandung",
            "cuaca di surabaya",
            "cuaca di medan"
        ]
        
        for query in test_queries:
            print(f"\n🧪 Testing: '{query}'")
            
            # Test city detection
            city = handler.find_city_in_query(query)
            print(f"   City detected: {city}")
            
            # Test city processing
            result = handler.process_city_query(query)
            print(f"   Processing result: {result}")
            
            # Test city info
            if city:
                info = handler.get_city_info(city)
                print(f"   City info: {info}")
            
            print(f"   Is city query: {handler.is_city_query(query)}")
        
        print(f"\n🎉 Direct test completed!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_city_handler_direct()
