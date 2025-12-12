#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Test script untuk menguji masalah Tuban yang memiliki banyak nama sama
"""

import sys
import os
import json
import time

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_tuban_location():
    """Test khusus untuk pertanyaan Tuban dan cek location mapping"""
    try:
        print("=== TEST TUBAN LOCATION ISSUE ===")
        
        # Import handler and chatbot
        from core.deepseek_ai_handler import DeepSeekAIHandler
        from core.chatbot import BMKGAIChatbot
        
        # Initialize chatbot and handler
        chatbot = BMKGAIChatbot()
        handler = DeepSeekAIHandler(chatbot)
        
        # Test message
        test_message = "Cuaca di Tuban"
        user_id = f"test_tuban_{int(time.time())}"
        
        print(f"Testing message: '{test_message}'")
        print(f"User ID: {user_id}")
        print()
        
        # Test Stage 3: Location Normalization
        print("=== TESTING STAGE 3: LOCATION NORMALIZATION ===")
        location_result = handler.stage3_location_normalization("Tuban", user_id)
        print(f"Location result: {location_result}")
        print()
        
        # Test full processing
        print("=== TESTING FULL PROCESSING ===")
        result = handler.process_with_multi_stage(test_message, user_id, {})
        
        print("=== RESULT ===")
        print(f"Result type: {type(result)}")
        try:
            print(f"Result: {result}")
        except UnicodeEncodeError:
            print("Result: [Contains Unicode characters that cannot be displayed]")
            print(f"Result length: {len(result)}")
        print()
        
        # Check if result contains BMKG link
        if isinstance(result, str):
            if "bmkg.go.id" in result:
                print("=== BMKG LINK FOUND ===")
                import re
                link_pattern = r'https://www\.bmkg\.go\.id/[^\s]*'
                links = re.findall(link_pattern, result)
                if links:
                    print(f"BMKG Link: {links[0]}")
                    
                    # Check which Tuban the link points to
                    if "35.23.16" in links[0]:
                        print("CORRECT: Link points to Tuban Jawa Timur (35.23.16)")
                    elif "51.03.01.1001" in links[0]:
                        print("INCORRECT: Link points to Tuban Bali (51.03.01.1001)")
                    elif "33.13.13.2012" in links[0]:
                        print("INCORRECT: Link points to Tuban Jawa Tengah (33.13.13.2012)")
                    else:
                        print(f"UNKNOWN: Link points to different code: {links[0]}")
                else:
                    print("No BMKG link found in result")
            else:
                print("No BMKG link found in result")
        
        # Check _last_kode_wilayah
        print("\n=== CHECKING _last_kode_wilayah ===")
        if hasattr(handler, '_last_kode_wilayah'):
            print(f"_last_kode_wilayah: {handler._last_kode_wilayah}")
            print(f"_last_kode_wilayah type: {type(handler._last_kode_wilayah)}")
        else:
            print("_last_kode_wilayah not found")
        
        # Check _last_nama_wilayah
        print("\n=== CHECKING _last_nama_wilayah ===")
        if hasattr(handler, '_last_nama_wilayah'):
            print(f"_last_nama_wilayah: {handler._last_nama_wilayah}")
            print(f"_last_nama_wilayah type: {type(handler._last_nama_wilayah)}")
        else:
            print("_last_nama_wilayah not found")
        
        return result
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    test_tuban_location()
