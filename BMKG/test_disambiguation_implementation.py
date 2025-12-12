#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Test script untuk menguji implementasi disambiguation system
"""

import sys
import os
import json
import time

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_disambiguation_implementation():
    """Test implementasi disambiguation system"""
    try:
        print("=== TEST DISAMBIGUATION IMPLEMENTATION ===")
        
        # Import handler and chatbot
        from core.deepseek_ai_handler import DeepSeekAIHandler
        from core.chatbot import BMKGAIChatbot
        
        # Initialize chatbot and handler
        chatbot = BMKGAIChatbot()
        handler = DeepSeekAIHandler(chatbot)
        
        # Test 1: Normal message (should trigger disambiguation)
        print("\n--- Test 1: Normal message 'Cuaca di Tuban' ---")
        test_message = "Cuaca di Tuban"
        user_id = f"test_disambiguation_{int(time.time())}"
        
        print(f"Testing message: '{test_message}'")
        print(f"User ID: {user_id}")
        
        result = handler.process_with_multi_stage(test_message, user_id, "weather")
        
        print(f"Result type: {type(result)}")
        
        if isinstance(result, dict) and result.get('type') == 'disambiguation_required':
            print("SUCCESS: Disambiguation triggered!")
            disambiguation_data = result.get('disambiguation_data')
            print(f"Disambiguation message: {disambiguation_data['message']}")
            print(f"ComboBox options: {len(disambiguation_data['combobox']['options'])}")
            
            for i, option in enumerate(disambiguation_data['combobox']['options'], 1):
                print(f"  {i}. {option['label']} ({option['value']})")
            
            # Test 2: User selects option 1
            print(f"\n--- Test 2: User selects option 1 ---")
            session_data = disambiguation_data['session_data']
            session_data['type'] = 'disambiguation_response'
            
            selection_result = handler.process_with_multi_stage("1", user_id, "weather", session_data)
            
            print(f"Selection result type: {type(selection_result)}")
            print(f"Selection result: {selection_result}")
            
            if isinstance(selection_result, str) and "Tuban" in selection_result:
                print("SUCCESS: Weather response generated for selected location!")
            else:
                print("FAILED: Weather response not generated correctly")
                
        else:
            print("FAILED: Disambiguation not triggered")
            print(f"Result: {result}")
        
        # Test 3: Single location (should not trigger disambiguation)
        print(f"\n--- Test 3: Single location 'Cuaca di Jakarta' ---")
        test_message_2 = "Cuaca di Jakarta"
        user_id_2 = f"test_single_{int(time.time())}"
        
        result_2 = handler.process_with_multi_stage(test_message_2, user_id_2, "weather")
        
        print(f"Result type: {type(result_2)}")
        
        if isinstance(result_2, dict) and result_2.get('type') == 'disambiguation_required':
            print("UNEXPECTED: Disambiguation triggered for Jakarta")
        else:
            print("SUCCESS: No disambiguation for Jakarta (as expected)")
        
        return True
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_disambiguation_implementation()
