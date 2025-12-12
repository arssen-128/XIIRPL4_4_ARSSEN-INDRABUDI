#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Test script untuk menguji masalah link BMKG yang salah untuk Kemayoran
"""

import sys
import os
import json
import time

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_kemayoran_link():
    """Test khusus untuk pertanyaan Kemayoran dan cek link yang dihasilkan"""
    try:
        print("=== TEST KEMAYORAN LINK ISSUE ===")
        
        # Import handler and chatbot
        from core.deepseek_ai_handler import DeepSeekAIHandler
        from core.chatbot import BMKGAIChatbot
        
        # Initialize chatbot and handler
        chatbot = BMKGAIChatbot()
        handler = DeepSeekAIHandler(chatbot)
        
        # Test message
        test_message = "Cuaca di Kemayoran"
        user_id = f"test_kemayoran_{int(time.time())}"
        
        print(f"Testing message: '{test_message}'")
        print(f"User ID: {user_id}")
        print()
        
        # Process message
        print("Processing message...")
        result = handler.process_with_multi_stage(test_message, user_id, {})
        
        print("=== RESULT ===")
        print(f"Result type: {type(result)}")
        try:
            print(f"Result: {result}")
        except UnicodeEncodeError:
            print("Result: [Contains Unicode characters that cannot be displayed]")
            print(f"Result length: {len(result)}")
            # Try to extract BMKG link without printing full result
            if "bmkg.go.id" in result:
                import re
                link_pattern = r'https://www\.bmkg\.go\.id/[^\s]*'
                links = re.findall(link_pattern, result)
                if links:
                    print(f"BMKG Link found: {links[0]}")
        print()
        
        # Check if result contains BMKG link
        if isinstance(result, str):
            if "bmkg.go.id" in result:
                print("=== BMKG LINK FOUND ===")
                # Extract the link
                import re
                link_pattern = r'https://www\.bmkg\.go\.id/[^\s]*'
                links = re.findall(link_pattern, result)
                if links:
                    print(f"BMKG Link: {links[0]}")
                    
                    # Check if link contains Kemayoran or Gambir
                    if "kemayoran" in links[0].lower():
                        print("✓ Link contains Kemayoran - CORRECT!")
                    elif "gambir" in links[0].lower():
                        print("✗ Link contains Gambir - INCORRECT!")
                    else:
                        print(f"? Link contains neither Kemayoran nor Gambir: {links[0]}")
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
    test_kemayoran_link()
