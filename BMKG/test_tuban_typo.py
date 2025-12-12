#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Test script untuk menguji TypoHandler dengan Tuban
"""

import sys
import os
import difflib

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_tuban_typo():
    """Test TypoHandler dengan Tuban"""
    try:
        print("=== TEST TUBAN TYPO HANDLER ===")
        
        # Import TypoHandler
        from core.typo_handler import TypoHandler
        
        # Initialize handler
        handler = TypoHandler()
        
        # Test query
        test_query = "tuban"
        
        print(f"Testing query: '{test_query}'")
        print()
        
        # Test find_best_match
        print("=== TESTING find_best_match ===")
        result = handler.find_best_match(test_query)
        if result:
            corrected_city, code, confidence = result
            print(f"Result: '{corrected_city}' -> '{code}' (confidence: {confidence})")
        else:
            print("No match found")
        print()
        
        # Test process_typo_query
        print("=== TESTING process_typo_query ===")
        result = handler.process_typo_query(test_query)
        if result:
            print(f"Result: {result}")
        else:
            print("No result")
        print()
        
        # Test similarity dengan beberapa kota
        print("=== TESTING SIMILARITY WITH VARIOUS CITIES ===")
        cities_to_test = ["subang", "tuban", "surabaya", "bandung", "jakarta"]
        
        for city in cities_to_test:
            if city in handler.city_codes:
                ratio = difflib.SequenceMatcher(None, test_query.lower(), city).ratio()
                print(f"'{test_query}' vs '{city}': {ratio:.3f}")
        
        print()
        
        # Test dengan threshold yang berbeda
        print("=== TESTING WITH DIFFERENT THRESHOLDS ===")
        thresholds = [0.5, 0.6, 0.7, 0.8]
        
        for threshold in thresholds:
            result = handler.find_best_match(test_query, threshold)
            if result:
                corrected_city, code, confidence = result
                print(f"Threshold {threshold}: '{corrected_city}' -> '{code}' (confidence: {confidence})")
            else:
                print(f"Threshold {threshold}: No match")
        
        return result
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    test_tuban_typo()
