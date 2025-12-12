#!/usr/bin/env python3
"""
Test verification untuk skip Stage 3 logic
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_skip_stage3_verification():
    """Test verification untuk skip Stage 3 logic"""
    print("🚀 Testing Skip Stage 3 Logic Verification...")
    
    try:
        from core.deepseek_ai_handler import DeepSeekAIHandler
        
        # Mock chatbot for testing
        class MockChatbot:
            def __init__(self):
                self.conversation_history = {}
        
        # Initialize handler
        handler = DeepSeekAIHandler(MockChatbot())
        print(f"✅ DeepSeek handler initialized")
        
        # Test city default code check
        print(f"\n🧪 Testing _check_city_default_code method:")
        
        test_locations = [
            "jakarta",
            "bandung", 
            "surabaya",
            "medan",
            "balikpapan",
            "konteks_user",  # Should return None
            "lokasi_atau_konteks_user"  # Should return None
        ]
        
        for location in test_locations:
            print(f"\n   Testing '{location}':")
            result = handler._check_city_default_code(location)
            if result:
                print(f"   ✅ Found code: {result}")
            else:
                print(f"   ⚠️ No code found (expected for: {location})")
        
        print(f"\n🎉 Skip Stage 3 Logic Verification completed!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_skip_stage3_verification()
