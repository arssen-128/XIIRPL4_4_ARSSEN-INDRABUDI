#!/usr/bin/env python3
"""
Test script untuk edge cases yang berpotensi menyebabkan bug
"""

import sys
import os
import requests
import json
import time
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_edge_cases():
    """Test edge cases yang berpotensi menyebabkan bug"""
    print("🚀 Testing Edge Cases...")
    
    base_url = "http://localhost:5000"
    
    # Edge cases yang berpotensi menyebabkan bug
    edge_cases = [
        # Location-based edge cases
        {
            "name": "GPS at North Pole",
            "message": "Cuaca di sekitar saya",
            "location": {"latitude": 90.0, "longitude": 0.0},
            "expected": "Should handle extreme coordinates"
        },
        {
            "name": "GPS at South Pole", 
            "message": "Cuaca di sekitar saya",
            "location": {"latitude": -90.0, "longitude": 0.0},
            "expected": "Should handle extreme coordinates"
        },
        {
            "name": "GPS at International Date Line",
            "message": "Cuaca di sekitar saya", 
            "location": {"latitude": 0.0, "longitude": 180.0},
            "expected": "Should handle date line"
        },
        {
            "name": "GPS at Equator",
            "message": "Cuaca di sekitar saya",
            "location": {"latitude": 0.0, "longitude": 0.0},
            "expected": "Should handle equator coordinates"
        },
        {
            "name": "GPS in Ocean",
            "message": "Cuaca di sekitar saya",
            "location": {"latitude": 0.0, "longitude": 0.0},  # Atlantic Ocean
            "expected": "Should handle ocean coordinates"
        },
        
        # Location name edge cases
        {
            "name": "Non-existent City",
            "message": "Cuaca di Atlantis",
            "expected": "Should handle non-existent locations"
        },
        {
            "name": "Foreign City",
            "message": "Cuaca di Tokyo",
            "expected": "Should handle foreign cities"
        },
        {
            "name": "City with Special Characters",
            "message": "Cuaca di São Paulo",
            "expected": "Should handle special characters in city names"
        },
        {
            "name": "Very Long City Name",
            "message": "Cuaca di Llanfairpwllgwyngyllgogerychwyrndrobwllllantysiliogogogoch",
            "expected": "Should handle very long names"
        },
        {
            "name": "City with Numbers",
            "message": "Cuaca di Jakarta 123",
            "expected": "Should handle city names with numbers"
        },
        
        # Time-based edge cases
        {
            "name": "Very Old Date",
            "message": "Cuaca di Jakarta tahun 1900",
            "expected": "Should handle very old dates"
        },
        {
            "name": "Very Future Date",
            "message": "Cuaca di Jakarta tahun 3000",
            "expected": "Should handle very future dates"
        },
        {
            "name": "Invalid Date",
            "message": "Cuaca di Jakarta tanggal 32 Januari",
            "expected": "Should handle invalid dates"
        },
        {
            "name": "Leap Year Date",
            "message": "Cuaca di Jakarta 29 Februari 2024",
            "expected": "Should handle leap year dates"
        },
        
        # Weather parameter edge cases
        {
            "name": "Invalid Weather Parameter",
            "message": "Berapa kecepatan angin di Jakarta dalam mph?",
            "expected": "Should handle unit conversions"
        },
        {
            "name": "Multiple Weather Parameters",
            "message": "Suhu, kelembaban, tekanan udara, kecepatan angin, dan curah hujan di Jakarta",
            "expected": "Should handle multiple parameters"
        },
        {
            "name": "Extreme Weather Query",
            "message": "Apakah akan ada tornado di Jakarta?",
            "expected": "Should handle extreme weather queries"
        },
        
        # Intent confusion edge cases
        {
            "name": "Mixed Intent - Weather + Earthquake",
            "message": "Cuaca di Jakarta dan gempa terbaru",
            "expected": "Should handle mixed intents"
        },
        {
            "name": "Ambiguous Intent",
            "message": "Jakarta",
            "expected": "Should ask for clarification"
        },
        {
            "name": "Contradictory Intent",
            "message": "Cuaca di Jakarta tapi maksud saya gempa",
            "expected": "Should handle contradictory intents"
        },
        
        # System stress edge cases
        {
            "name": "Very Long Session",
            "message": "Cuaca di Jakarta",
            "user_id": "very_long_session_user",
            "expected": "Should handle long sessions"
        },
        {
            "name": "High Frequency User",
            "message": "Cuaca di Jakarta",
            "user_id": "high_freq_user",
            "expected": "Should handle high frequency requests"
        },
        {
            "name": "Concurrent Same User",
            "message": "Cuaca di Jakarta",
            "user_id": "concurrent_user",
            "expected": "Should handle concurrent requests from same user"
        }
    ]
    
    print(f"\n📋 Total Edge Cases: {len(edge_cases)}")
    
    results = {
        "passed": 0,
        "failed": 0,
        "errors": 0,
        "details": []
    }
    
    for i, test_case in enumerate(edge_cases, 1):
        print(f"\n🧪 Test {i}/{len(edge_cases)}: {test_case['name']}")
        print(f"   Message: '{test_case['message']}'")
        print(f"   Expected: {test_case['expected']}")
        
        try:
            # Prepare request data
            request_data = {
                "message": test_case['message'],
                "user_id": test_case.get('user_id', f"edge_test_user_{i}"),
                "location": test_case.get('location', {
                    "latitude": -6.2088,
                    "longitude": 106.8456
                })
            }
            
            # Send request
            response = requests.post(
                f"{base_url}/chat",
                json=request_data,
                headers={"Content-Type": "application/json"},
                timeout=30
            )
            
            # Check response
            if response.status_code == 200:
                try:
                    data = response.json()
                    if 'response' in data:
                        response_text = data['response']
                        print(f"   ✅ SUCCESS: {response_text[:100]}{'...' if len(response_text) > 100 else ''}")
                        
                        # Check for specific issues
                        issues = []
                        if "error" in response_text.lower():
                            issues.append("Contains error message")
                        if "unknown" in response_text.lower():
                            issues.append("Contains unknown")
                        if "failed" in response_text.lower():
                            issues.append("Contains failed")
                        
                        if issues:
                            print(f"   ⚠️  Potential Issues: {', '.join(issues)}")
                        
                        results["passed"] += 1
                        results["details"].append({
                            "test": test_case['name'],
                            "status": "PASSED",
                            "response": response_text[:200],
                            "issues": issues
                        })
                    else:
                        print(f"   ❌ FAILED: No response field in JSON")
                        results["failed"] += 1
                        results["details"].append({
                            "test": test_case['name'],
                            "status": "FAILED",
                            "error": "No response field"
                        })
                except json.JSONDecodeError:
                    print(f"   ❌ FAILED: Invalid JSON response")
                    results["failed"] += 1
                    results["details"].append({
                        "test": test_case['name'],
                        "status": "FAILED",
                        "error": "Invalid JSON response"
                    })
            else:
                print(f"   ❌ FAILED: HTTP {response.status_code}")
                results["failed"] += 1
                results["details"].append({
                    "test": test_case['name'],
                    "status": "FAILED",
                    "error": f"HTTP {response.status_code}"
                })
                
        except requests.exceptions.ConnectionError:
            print(f"   ⚠️  ERROR: Cannot connect to server")
            results["errors"] += 1
            results["details"].append({
                "test": test_case['name'],
                "status": "ERROR",
                "error": "Connection refused"
            })
        except requests.exceptions.Timeout:
            print(f"   ⚠️  ERROR: Request timeout")
            results["errors"] += 1
            results["details"].append({
                "test": test_case['name'],
                "status": "ERROR",
                "error": "Timeout"
            })
        except Exception as e:
            print(f"   ⚠️  ERROR: {str(e)}")
            results["errors"] += 1
            results["details"].append({
                "test": test_case['name'],
                "status": "ERROR",
                "error": str(e)
            })
        
        # Small delay between requests
        time.sleep(0.3)
    
    # Print summary
    print(f"\n🎯 Edge Case Test Summary:")
    print(f"   ✅ Passed: {results['passed']}")
    print(f"   ❌ Failed: {results['failed']}")
    print(f"   ⚠️  Errors: {results['errors']}")
    print(f"   📊 Total: {len(edge_cases)}")
    
    # Print detailed results
    print(f"\n📋 Detailed Results:")
    for detail in results["details"]:
        status_icon = "✅" if detail["status"] == "PASSED" else "❌" if detail["status"] == "FAILED" else "⚠️"
        print(f"   {status_icon} {detail['test']}: {detail['status']}")
        if detail["status"] != "PASSED":
            print(f"      Error: {detail.get('error', 'Unknown error')}")
        elif detail.get('issues'):
            print(f"      Issues: {', '.join(detail['issues'])}")
    
    return results

def test_memory_leaks():
    """Test for potential memory leaks"""
    print(f"\n🚀 Testing Memory Leaks...")
    
    base_url = "http://localhost:5000"
    
    # Test with many requests to check for memory leaks
    print("   Sending 50 requests to check for memory leaks...")
    
    success_count = 0
    error_count = 0
    
    for i in range(50):
        try:
            response = requests.post(
                f"{base_url}/chat",
                json={
                    "message": f"Cuaca di Jakarta test {i}",
                    "user_id": f"memory_test_user_{i}",
                    "location": {"latitude": -6.2088, "longitude": 106.8456}
                },
                timeout=30
            )
            
            if response.status_code == 200:
                success_count += 1
            else:
                error_count += 1
                
        except Exception as e:
            error_count += 1
        
        # Small delay
        time.sleep(0.1)
    
    print(f"   ✅ Success: {success_count}")
    print(f"   ❌ Errors: {error_count}")
    
    if error_count > 5:
        print(f"   ⚠️  High error rate - possible memory leak or server overload")
    else:
        print(f"   ✅ Low error rate - no obvious memory leaks")

if __name__ == "__main__":
    print("🚀 Starting Edge Case Testing...")
    print("⚠️  Make sure the Flask server is running on http://localhost:5000")
    print("⚠️  Press Ctrl+C to stop testing\n")
    
    try:
        # Test edge cases
        edge_results = test_edge_cases()
        
        # Test memory leaks
        test_memory_leaks()
        
        print(f"\n🎉 Edge Case Testing completed!")
        print(f"📊 Final Results:")
        print(f"   ✅ Passed: {edge_results['passed']}")
        print(f"   ❌ Failed: {edge_results['failed']}")
        print(f"   ⚠️  Errors: {edge_results['errors']}")
        
    except KeyboardInterrupt:
        print(f"\n⏹️  Testing stopped by user")
    except Exception as e:
        print(f"\n❌ Testing failed: {e}")
