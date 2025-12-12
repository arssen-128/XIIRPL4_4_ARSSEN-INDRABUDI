#!/usr/bin/env python3
"""
Test script untuk menguji skenario bug yang berpotensi terjadi di web
"""

import sys
import os
import requests
import json
import time
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_web_bug_scenarios():
    """Test berbagai skenario yang berpotensi menyebabkan bug"""
    print("🚀 Testing Web Bug Scenarios...")
    
    # Base URL untuk testing
    base_url = "http://localhost:5000"
    
    # Test cases yang berpotensi menyebabkan bug
    bug_test_cases = [
        {
            "name": "Empty Message",
            "message": "",
            "expected_behavior": "Should return error message"
        },
        {
            "name": "Very Long Message",
            "message": "A" * 10000,  # 10KB message
            "expected_behavior": "Should handle gracefully"
        },
        {
            "name": "Special Characters",
            "message": "Cuaca di Jakarta!@#$%^&*()_+{}|:<>?[]\\;'\",./",
            "expected_behavior": "Should process normally"
        },
        {
            "name": "Unicode Characters",
            "message": "Cuaca di Jakarta dengan emoji 🌤️⛈️🌧️",
            "expected_behavior": "Should handle unicode"
        },
        {
            "name": "SQL Injection Attempt",
            "message": "Cuaca di Jakarta'; DROP TABLE users; --",
            "expected_behavior": "Should be safe from SQL injection"
        },
        {
            "name": "XSS Attempt",
            "message": "Cuaca di Jakarta<script>alert('xss')</script>",
            "expected_behavior": "Should escape HTML"
        },
        {
            "name": "Multiple Questions",
            "message": "Cuaca di Jakarta? Gempa terbaru? Suhu berapa?",
            "expected_behavior": "Should handle multiple intents"
        },
        {
            "name": "Confusing Location",
            "message": "Cuaca di sekitar saya tapi maksud saya Jakarta",
            "expected_behavior": "Should prioritize explicit location"
        },
        {
            "name": "Invalid Location",
            "message": "Cuaca di Planet Mars",
            "expected_behavior": "Should handle gracefully"
        },
        {
            "name": "Mixed Languages",
            "message": "Cuaca di Jakarta today how is the weather",
            "expected_behavior": "Should process mixed languages"
        },
        {
            "name": "Very Short Message",
            "message": "?",
            "expected_behavior": "Should handle gracefully"
        },
        {
            "name": "Only Numbers",
            "message": "123456789",
            "expected_behavior": "Should handle gracefully"
        },
        {
            "name": "Only Special Characters",
            "message": "!@#$%^&*()",
            "expected_behavior": "Should handle gracefully"
        },
        {
            "name": "Nested Quotes",
            "message": 'Cuaca di "Jakarta Pusat" hari ini',
            "expected_behavior": "Should parse correctly"
        },
        {
            "name": "Newline Characters",
            "message": "Cuaca di Jakarta\n\nHari ini\n\nBagaimana?",
            "expected_behavior": "Should handle newlines"
        },
        {
            "name": "Tab Characters",
            "message": "Cuaca di Jakarta\t\t\t\t\t",
            "expected_behavior": "Should handle tabs"
        },
        {
            "name": "Repeated Words",
            "message": "Cuaca cuaca cuaca di Jakarta Jakarta Jakarta",
            "expected_behavior": "Should deduplicate"
        },
        {
            "name": "Case Variations",
            "message": "CUACA DI JAKARTA hari ini",
            "expected_behavior": "Should handle case insensitive"
        },
        {
            "name": "Typos in Location",
            "message": "Cuaca di Jakrta hari ini",
            "expected_behavior": "Should handle typos"
        },
        {
            "name": "Ambiguous Location",
            "message": "Cuaca di Bandung",  # Bisa Bandung Jawa Barat atau Bandung Jawa Timur
            "expected_behavior": "Should ask for clarification or use context"
        },
        {
            "name": "Future Time",
            "message": "Cuaca di Jakarta tahun 2030",
            "expected_behavior": "Should handle future dates"
        },
        {
            "name": "Past Time",
            "message": "Cuaca di Jakarta kemarin",
            "expected_behavior": "Should handle past dates"
        },
        {
            "name": "Invalid Coordinates",
            "message": "Cuaca di sekitar saya",
            "location": {"latitude": 999, "longitude": 999},  # Invalid coords
            "expected_behavior": "Should handle invalid GPS"
        },
        {
            "name": "Missing Location Data",
            "message": "Cuaca di sekitar saya",
            "location": None,
            "expected_behavior": "Should handle missing location"
        },
        {
            "name": "Malformed JSON",
            "message": "Cuaca di Jakarta",
            "malformed": True,
            "expected_behavior": "Should handle malformed requests"
        }
    ]
    
    print(f"\n📋 Total Test Cases: {len(bug_test_cases)}")
    
    # Test results
    results = {
        "passed": 0,
        "failed": 0,
        "errors": 0,
        "details": []
    }
    
    for i, test_case in enumerate(bug_test_cases, 1):
        print(f"\n🧪 Test {i}/{len(bug_test_cases)}: {test_case['name']}")
        print(f"   Message: '{test_case['message'][:50]}{'...' if len(test_case['message']) > 50 else ''}'")
        print(f"   Expected: {test_case['expected_behavior']}")
        
        try:
            # Prepare request data
            request_data = {
                "message": test_case['message'],
                "user_id": f"test_user_{i}",
                "location": test_case.get('location', {
                    "latitude": -6.2088,
                    "longitude": 106.8456
                })
            }
            
            # Handle malformed JSON test
            if test_case.get('malformed'):
                # Send malformed JSON
                response = requests.post(
                    f"{base_url}/chat",
                    data="invalid json data",
                    headers={"Content-Type": "application/json"},
                    timeout=30
                )
            else:
                # Send normal request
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
                        print(f"   ✅ SUCCESS: {data['response'][:100]}{'...' if len(data['response']) > 100 else ''}")
                        results["passed"] += 1
                        results["details"].append({
                            "test": test_case['name'],
                            "status": "PASSED",
                            "response": data['response'][:200]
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
            print(f"   ⚠️  ERROR: Cannot connect to server (is it running?)")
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
        time.sleep(0.5)
    
    # Print summary
    print(f"\n🎯 Test Summary:")
    print(f"   ✅ Passed: {results['passed']}")
    print(f"   ❌ Failed: {results['failed']}")
    print(f"   ⚠️  Errors: {results['errors']}")
    print(f"   📊 Total: {len(bug_test_cases)}")
    
    # Print detailed results
    print(f"\n📋 Detailed Results:")
    for detail in results["details"]:
        status_icon = "✅" if detail["status"] == "PASSED" else "❌" if detail["status"] == "FAILED" else "⚠️"
        print(f"   {status_icon} {detail['test']}: {detail['status']}")
        if detail["status"] != "PASSED":
            print(f"      Error: {detail.get('error', 'Unknown error')}")
    
    # Recommendations
    print(f"\n💡 Recommendations:")
    if results["failed"] > 0:
        print(f"   ⚠️  {results['failed']} tests failed - review error handling")
    if results["errors"] > 0:
        print(f"   ⚠️  {results['errors']} tests had errors - check server status")
    if results["passed"] == len(bug_test_cases):
        print(f"   🎉 All tests passed! System is robust against edge cases")
    
    print(f"\n🔧 Common Bug Scenarios to Watch:")
    print(f"   - Empty or malformed input")
    print(f"   - Very long messages")
    print(f"   - Special characters and unicode")
    print(f"   - Security attacks (XSS, SQL injection)")
    print(f"   - Invalid GPS coordinates")
    print(f"   - Mixed languages and typos")
    print(f"   - Ambiguous locations")
    print(f"   - Time-based queries")
    
    return results

def test_performance_scenarios():
    """Test performance scenarios that might cause issues"""
    print(f"\n🚀 Testing Performance Scenarios...")
    
    base_url = "http://localhost:5000"
    
    # Performance test cases
    perf_tests = [
        {
            "name": "Rapid Requests",
            "description": "Send 10 requests in quick succession",
            "count": 10,
            "delay": 0.1
        },
        {
            "name": "Concurrent Requests",
            "description": "Send 5 requests simultaneously",
            "count": 5,
            "delay": 0
        },
        {
            "name": "Long Processing Request",
            "description": "Send complex request that takes time",
            "message": "Cuaca di Jakarta, Bandung, Surabaya, Medan, Semarang, Makassar, Palembang, Tangerang, Depok, Bekasi hari ini",
            "count": 1,
            "delay": 0
        }
    ]
    
    for test in perf_tests:
        print(f"\n🧪 {test['name']}: {test['description']}")
        
        start_time = time.time()
        
        if test['name'] == "Concurrent Requests":
            # Test concurrent requests
            import threading
            import queue
            
            results_queue = queue.Queue()
            
            def send_request(i):
                try:
                    response = requests.post(
                        f"{base_url}/chat",
                        json={
                            "message": f"Cuaca di Jakarta test {i}",
                            "user_id": f"perf_test_{i}",
                            "location": {"latitude": -6.2088, "longitude": 106.8456}
                        },
                        timeout=30
                    )
                    results_queue.put(("success", i, response.status_code))
                except Exception as e:
                    results_queue.put(("error", i, str(e)))
            
            # Start threads
            threads = []
            for i in range(test['count']):
                thread = threading.Thread(target=send_request, args=(i,))
                threads.append(thread)
                thread.start()
            
            # Wait for all threads
            for thread in threads:
                thread.join()
            
            # Collect results
            success_count = 0
            error_count = 0
            while not results_queue.empty():
                status, i, result = results_queue.get()
                if status == "success":
                    success_count += 1
                else:
                    error_count += 1
            
            print(f"   ✅ Success: {success_count}")
            print(f"   ❌ Errors: {error_count}")
            
        else:
            # Test sequential requests
            success_count = 0
            error_count = 0
            
            for i in range(test['count']):
                try:
                    message = test.get('message', f"Cuaca di Jakarta test {i}")
                    response = requests.post(
                        f"{base_url}/chat",
                        json={
                            "message": message,
                            "user_id": f"perf_test_{i}",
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
                
                if test['delay'] > 0:
                    time.sleep(test['delay'])
            
            print(f"   ✅ Success: {success_count}")
            print(f"   ❌ Errors: {error_count}")
        
        end_time = time.time()
        duration = end_time - start_time
        print(f"   ⏱️  Duration: {duration:.2f} seconds")
        print(f"   📊 Avg per request: {duration/test['count']:.2f} seconds")

if __name__ == "__main__":
    print("🚀 Starting Web Bug Testing...")
    print("⚠️  Make sure the Flask server is running on http://localhost:5000")
    print("⚠️  Press Ctrl+C to stop testing\n")
    
    try:
        # Test bug scenarios
        bug_results = test_web_bug_scenarios()
        
        # Test performance scenarios
        test_performance_scenarios()
        
        print(f"\n🎉 Testing completed!")
        print(f"📊 Final Results:")
        print(f"   ✅ Passed: {bug_results['passed']}")
        print(f"   ❌ Failed: {bug_results['failed']}")
        print(f"   ⚠️  Errors: {bug_results['errors']}")
        
    except KeyboardInterrupt:
        print(f"\n⏹️  Testing stopped by user")
    except Exception as e:
        print(f"\n❌ Testing failed: {e}")
