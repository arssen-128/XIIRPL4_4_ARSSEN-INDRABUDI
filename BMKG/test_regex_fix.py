#!/usr/bin/env python3
"""
Test script untuk memastikan regex pattern temperature sudah benar
"""

import re

def test_temperature_regex():
    """Test regex pattern untuk temperature"""
    print("🚀 Testing Temperature Regex Patterns...")
    
    # Test cases dari BMKG API
    test_cases = [
        "Berawan, 33°C",
        "Berawan, 34°C", 
        "Berawan, 34°C",
        "Berawan, 33°C",
        "Berawan, 32°C",
        "Cerah, 30°C",
        "Hujan Ringan, 28°C",
        "Mendung, 35°C"
    ]
    
    # Pattern yang sudah diperbaiki
    temp_patterns = [
        r'(\d+(?:\.\d+)?)\s*°?C',  # "33°C" atau "33 C"
        r'(\d+(?:\.\d+)?)\s*C',    # "33C"
        r'(\d+(?:\.\d+)?)',        # "33" (fallback)
    ]
    
    print(f"\n📋 Test Cases:")
    for i, test_case in enumerate(test_cases, 1):
        print(f"   {i}. '{test_case}'")
    
    print(f"\n📋 Regex Patterns:")
    for i, pattern in enumerate(temp_patterns, 1):
        print(f"   {i}. {pattern}")
    
    print(f"\n📋 Test Results:")
    success_count = 0
    
    for test_case in test_cases:
        print(f"\n   Testing: '{test_case}'")
        
        # Test setiap pattern
        for i, pattern in enumerate(temp_patterns, 1):
            match = re.search(pattern, test_case)
            if match:
                temp_value = float(match.group(1))
                print(f"     ✅ Pattern {i} matched: {temp_value}°C")
                success_count += 1
                break
        else:
            print(f"     ❌ No pattern matched!")
    
    print(f"\n🎯 Summary:")
    print(f"   - Total test cases: {len(test_cases)}")
    print(f"   - Successful matches: {success_count}")
    print(f"   - Success rate: {(success_count/len(test_cases)*100):.1f}%")
    
    if success_count == len(test_cases):
        print(f"   🎉 All patterns matched successfully!")
    else:
        print(f"   ⚠️  Some patterns failed to match!")
    
    print(f"\n💡 Expected Result:")
    print(f"   ✅ Semua string temperature dari BMKG bisa di-parse")
    print(f"   ✅ Method _extract_temperature return nilai float")
    print(f"   ✅ Stage 3.5 City Aggregation bisa hitung rata-rata")
    print(f"   ✅ TIDAK perlu Stage 4 API call lagi!")

if __name__ == "__main__":
    test_temperature_regex()
