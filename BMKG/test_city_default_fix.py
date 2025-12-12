#!/usr/bin/env python3
"""
Test script untuk menguji city default handler
"""

import sys
import os
import requests
import json
import time
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_city_default_fix():
    """Test city default handler untuk Jakarta"""
    print("🚀 Testing City Default Handler Fix...")
    
    base_url = "http://localhost:5000"
    
    # Test cases untuk Jakarta
    test_cases = [
        {
            "id": 1,
            "question": "cuaca di jakarta sekarang",
            "expected_city": "jakarta",
            "expected_code": "31.71.01.1001"
        },
        {
            "id": 2,
            "question": "bagaimana cuaca di Jakarta hari ini",
            "expected_city": "jakarta", 
            "expected_code": "31.71.01.1001"
        },
        {
            "id": 3,
            "question": "cuaca di bandung",
            "expected_city": "bandung",
            "expected_code": "32.73.01.1001"
        },
        {
            "id": 4,
            "question": "cuaca di surabaya",
            "expected_city": "surabaya",
            "expected_code": "35.78.01.1001"
        },
        {
            "id": 5,
            "question": "cuaca di medan",
            "expected_city": "medan",
            "expected_code": "12.71.01.1001"
        }
    ]
    
    print(f"\n📋 Total Test Cases: {len(test_cases)}")
    
    results = {
        "tests": [],
        "summary": {
            "total": len(test_cases),
            "success": 0,
            "failed": 0,
            "city_default_used": 0,
            "gps_fallback": 0
        }
    }
    
    for test in test_cases:
        print(f"\n🧪 Test {test['id']}/5: {test['question']}")
        print(f"   Expected City: {test['expected_city']}")
        print(f"   Expected Code: {test['expected_code']}")
        
        try:
            # Prepare request data
            request_data = {
                "message": test['question'],
                "user_id": f"city_test_user_{test['id']}",
                "location": {
                    "latitude": -1.259259757025887,  # Balikpapan GPS
                    "longitude": 116.89617920550518
                }
            }
            
            # Send request
            start_time = time.time()
            response = requests.post(
                f"{base_url}/chat",
                json=request_data,
                headers={"Content-Type": "application/json"},
                timeout=300
            )
            end_time = time.time()
            response_time = end_time - start_time
            
            # Analyze response
            if response.status_code == 200:
                try:
                    data = response.json()
                    if 'response' in data:
                        response_text = data['response']
                        print(f"   ✅ SUCCESS: {response_text[:100]}{'...' if len(response_text) > 100 else ''}")
                        
                        # Analyze if city default was used
                        analysis = analyze_city_default_usage(test, response_text, response_time)
                        results["tests"].append({
                            "id": test['id'],
                            "question": test['question'],
                            "expected_city": test['expected_city'],
                            "expected_code": test['expected_code'],
                            "response": response_text,
                            "response_time": response_time,
                            "analysis": analysis
                        })
                        
                        results["summary"]["total"] += 1
                        results["summary"]["success"] += 1
                        
                        if analysis['city_default_used']:
                            results["summary"]["city_default_used"] += 1
                        if analysis['gps_fallback']:
                            results["summary"]["gps_fallback"] += 1
                        
                    else:
                        print(f"   ❌ FAILED: No response field in JSON")
                        results["summary"]["failed"] += 1
                        
                except json.JSONDecodeError:
                    print(f"   ❌ FAILED: Invalid JSON response")
                    results["summary"]["failed"] += 1
            else:
                print(f"   ❌ FAILED: HTTP {response.status_code}")
                results["summary"]["failed"] += 1
                
        except requests.exceptions.Timeout:
            print(f"   ⚠️  TIMEOUT: Request timeout after 5 minutes")
            results["summary"]["failed"] += 1
        except Exception as e:
            print(f"   ⚠️  ERROR: {str(e)}")
            results["summary"]["failed"] += 1
        
        # Small delay between requests
        time.sleep(2)
    
    # Analyze results
    print(f"\n🔍 Analyzing Results...")
    analyze_results(results)
    
    return results

def analyze_city_default_usage(test, response_text, response_time):
    """Analyze if city default handler was used"""
    analysis = {
        "city_default_used": False,
        "gps_fallback": False,
        "correct_city": False,
        "issues": []
    }
    
    # Check if city default was used (look for expected city in response)
    expected_city = test['expected_city'].lower()
    if expected_city in response_text.lower():
        analysis["city_default_used"] = True
        analysis["correct_city"] = True
    else:
        analysis["issues"].append(f"Expected city '{expected_city}' not found in response")
    
    # Check if GPS fallback was used (look for Balikpapan in response)
    if "balikpapan" in response_text.lower():
        analysis["gps_fallback"] = True
        analysis["issues"].append("GPS fallback used instead of city default")
    
    # Check response time (city default should be faster)
    if response_time < 30:
        analysis["fast_response"] = True
    else:
        analysis["issues"].append("Slow response time")
    
    return analysis

def analyze_results(results):
    """Analyze overall results"""
    print(f"\n📊 Overall Analysis:")
    print(f"   Total Tests: {results['summary']['total']}")
    print(f"   Successful: {results['summary']['success']}")
    print(f"   Failed: {results['summary']['failed']}")
    print(f"   City Default Used: {results['summary']['city_default_used']}")
    print(f"   GPS Fallback Used: {results['summary']['gps_fallback']}")
    
    # Calculate success rate
    success_rate = (results['summary']['success'] / results['summary']['total']) * 100 if results['summary']['total'] > 0 else 0
    city_default_rate = (results['summary']['city_default_used'] / results['summary']['success']) * 100 if results['summary']['success'] > 0 else 0
    
    print(f"\n🎯 Success Metrics:")
    print(f"   Success Rate: {success_rate:.1f}%")
    print(f"   City Default Rate: {city_default_rate:.1f}%")
    
    # Detailed analysis
    print(f"\n📋 Detailed Test Analysis:")
    for test in results['tests']:
        analysis = test['analysis']
        print(f"\n   Test {test['id']}: {test['question']}")
        print(f"      Expected: {test['expected_city']} ({test['expected_code']})")
        print(f"      Response: {test['response'][:80]}{'...' if len(test['response']) > 80 else ''}")
        print(f"      City Default Used: {'✅' if analysis['city_default_used'] else '❌'}")
        print(f"      GPS Fallback: {'⚠️' if analysis['gps_fallback'] else '✅'}")
        print(f"      Correct City: {'✅' if analysis['correct_city'] else '❌'}")
        if analysis['issues']:
            print(f"      Issues: {', '.join(analysis['issues'])}")
    
    # Recommendations
    print(f"\n💡 Recommendations:")
    if city_default_rate < 80:
        print(f"   ⚠️  City default handler needs improvement - only {city_default_rate:.1f}% success rate")
    if results['summary']['gps_fallback'] > 0:
        print(f"   ⚠️  GPS fallback still being used - check city default handler integration")
    
    print(f"\n🎉 Analysis completed!")

if __name__ == "__main__":
    print("🚀 Starting City Default Handler Test...")
    print("⚠️  Make sure the Flask server is running on http://localhost:5000")
    print("⚠️  This test will verify city default handler is working correctly")
    print("⚠️  Press Ctrl+C to stop testing\n")
    
    try:
        # Test city default handler
        results = test_city_default_fix()
        
        print(f"\n🎉 City Default Handler Test completed!")
        
    except KeyboardInterrupt:
        print(f"\n⏹️  Testing stopped by user")
    except Exception as e:
        print(f"\n❌ Testing failed: {e}")
