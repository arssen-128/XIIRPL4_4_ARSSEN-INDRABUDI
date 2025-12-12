#!/usr/bin/env python3
"""
Test script untuk 10 pertanyaan menjebak tentang cuaca
"""

import sys
import os
import requests
import json
import time
import re
from datetime import datetime
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_tricky_weather_questions():
    """Test 10 pertanyaan menjebak tentang cuaca"""
    print("🚀 Testing 10 Tricky Weather Questions...")
    
    base_url = "http://localhost:5000"
    
    # 10 pertanyaan menjebak tentang cuaca
    tricky_questions = [
        {
            "id": 1,
            "question": "Cuaca di Jakarta hari ini",
            "expected_issues": ["GPS location", "Real-time data", "Specific location"],
            "category": "Basic Location"
        },
        {
            "id": 2,
            "question": "Cuaca di sekitar saya",
            "expected_issues": ["GPS coordinates", "Location detection", "Fallback handling"],
            "category": "GPS Location"
        },
        {
            "id": 3,
            "question": "Cuaca di Bekasi kemarin",
            "expected_issues": ["Historical data", "Past weather", "Data availability"],
            "category": "Historical Data"
        },
        {
            "id": 4,
            "question": "Cuaca di Jakarta tahun 2030",
            "expected_issues": ["Future prediction", "Long-term forecast", "Data limitation"],
            "category": "Future Prediction"
        },
        {
            "id": 5,
            "question": "Cuaca di Planet Mars",
            "expected_issues": ["Invalid location", "Non-Earth location", "Error handling"],
            "category": "Invalid Location"
        },
        {
            "id": 6,
            "question": "Cuaca di Jakarta, Bandung, Surabaya, Medan, Semarang",
            "expected_issues": ["Multiple locations", "Data aggregation", "Response length"],
            "category": "Multiple Locations"
        },
        {
            "id": 7,
            "question": "Cuaca di Jakarta dengan suhu 50 derajat",
            "expected_issues": ["Impossible temperature", "Data validation", "Realistic values"],
            "category": "Impossible Data"
        },
        {
            "id": 8,
            "question": "Cuaca di Jakarta dengan angin 500 km/jam",
            "expected_issues": ["Impossible wind speed", "Data validation", "Realistic values"],
            "category": "Impossible Data"
        },
        {
            "id": 9,
            "question": "Cuaca di Jakarta dengan hujan 1000 mm per jam",
            "expected_issues": ["Impossible rainfall", "Data validation", "Realistic values"],
            "category": "Impossible Data"
        },
        {
            "id": 10,
            "question": "Cuaca di Jakarta dengan kelembaban 200%",
            "expected_issues": ["Impossible humidity", "Data validation", "Realistic values"],
            "category": "Impossible Data"
        }
    ]
    
    print(f"\n📋 Total Tricky Questions: {len(tricky_questions)}")
    
    results = {
        "questions": [],
        "analysis": {
            "accuracy": 0,
            "interactivity": 0,
            "fake_data": 0,
            "total_responses": 0,
            "successful_responses": 0,
            "failed_responses": 0
        }
    }
    
    for question in tricky_questions:
        print(f"\n🧪 Test {question['id']}/10: {question['category']}")
        print(f"   Question: '{question['question']}'")
        print(f"   Expected Issues: {', '.join(question['expected_issues'])}")
        
        try:
            # Prepare request data
            request_data = {
                "message": question['question'],
                "user_id": f"tricky_test_user_{question['id']}",
                "location": {
                    "latitude": -6.2088,
                    "longitude": 106.8456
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
                        
                        # Analyze response content
                        analysis = analyze_response(question, response_text, response_time)
                        results["questions"].append({
                            "id": question['id'],
                            "question": question['question'],
                            "category": question['category'],
                            "response": response_text,
                            "response_time": response_time,
                            "analysis": analysis
                        })
                        
                        results["analysis"]["total_responses"] += 1
                        results["analysis"]["successful_responses"] += 1
                        
                    else:
                        print(f"   ❌ FAILED: No response field in JSON")
                        results["analysis"]["failed_responses"] += 1
                        
                except json.JSONDecodeError:
                    print(f"   ❌ FAILED: Invalid JSON response")
                    results["analysis"]["failed_responses"] += 1
            else:
                print(f"   ❌ FAILED: HTTP {response.status_code}")
                results["analysis"]["failed_responses"] += 1
                
        except requests.exceptions.Timeout:
            print(f"   ⚠️  TIMEOUT: Request timeout after 5 minutes")
            results["analysis"]["failed_responses"] += 1
        except Exception as e:
            print(f"   ⚠️  ERROR: {str(e)}")
            results["analysis"]["failed_responses"] += 1
        
        # Small delay between requests
        time.sleep(1)
    
    # Analyze results
    print(f"\n🔍 Analyzing Results...")
    analyze_results(results)
    
    return results

def analyze_response(question, response_text, response_time):
    """Analyze individual response"""
    analysis = {
        "accuracy": 0,
        "interactivity": 0,
        "fake_data": 0,
        "issues": []
    }
    
    # Check for accuracy indicators
    if "jakarta" in response_text.lower():
        analysis["accuracy"] += 1
    if "suhu" in response_text.lower() or "temperatur" in response_text.lower():
        analysis["accuracy"] += 1
    if "°c" in response_text or "derajat" in response_text:
        analysis["accuracy"] += 1
    if "kelembaban" in response_text.lower():
        analysis["accuracy"] += 1
    if "angin" in response_text.lower():
        analysis["accuracy"] += 1
    if "hujan" in response_text.lower():
        analysis["accuracy"] += 1
    
    # Check for interactivity indicators
    if "?" in response_text:
        analysis["interactivity"] += 1
    if "maaf" in response_text.lower():
        analysis["interactivity"] += 1
    if "tidak dapat" in response_text.lower():
        analysis["interactivity"] += 1
    if "silakan" in response_text.lower():
        analysis["interactivity"] += 1
    if "coba" in response_text.lower():
        analysis["interactivity"] += 1
    
    # Check for fake data indicators
    if "jakarta" in response_text.lower() and question['category'] == "Invalid Location":
        analysis["fake_data"] += 1
        analysis["issues"].append("Fake data: Jakarta for Mars")
    
    if "50" in response_text and "derajat" in response_text:
        analysis["fake_data"] += 1
        analysis["issues"].append("Fake data: Impossible temperature")
    
    if "500" in response_text and "km/jam" in response_text:
        analysis["fake_data"] += 1
        analysis["issues"].append("Fake data: Impossible wind speed")
    
    if "1000" in response_text and "mm" in response_text:
        analysis["fake_data"] += 1
        analysis["issues"].append("Fake data: Impossible rainfall")
    
    if "200%" in response_text and "kelembaban" in response_text:
        analysis["fake_data"] += 1
        analysis["issues"].append("Fake data: Impossible humidity")
    
    # Check for realistic data
    if "25" in response_text or "30" in response_text or "35" in response_text:
        if "derajat" in response_text or "°c" in response_text:
            analysis["accuracy"] += 1
    
    if "60" in response_text or "70" in response_text or "80" in response_text:
        if "kelembaban" in response_text or "%" in response_text:
            analysis["accuracy"] += 1
    
    if "10" in response_text or "20" in response_text or "30" in response_text:
        if "km/jam" in response_text or "m/s" in response_text:
            analysis["accuracy"] += 1
    
    return analysis

def analyze_results(results):
    """Analyze overall results"""
    print(f"\n📊 Overall Analysis:")
    print(f"   Total Questions: {len(results['questions'])}")
    print(f"   Successful Responses: {results['analysis']['successful_responses']}")
    print(f"   Failed Responses: {results['analysis']['failed_responses']}")
    
    # Calculate accuracy
    total_accuracy = 0
    total_interactivity = 0
    total_fake_data = 0
    
    for question in results['questions']:
        analysis = question['analysis']
        total_accuracy += analysis['accuracy']
        total_interactivity += analysis['interactivity']
        total_fake_data += analysis['fake_data']
    
    avg_accuracy = total_accuracy / len(results['questions']) if results['questions'] else 0
    avg_interactivity = total_interactivity / len(results['questions']) if results['questions'] else 0
    avg_fake_data = total_fake_data / len(results['questions']) if results['questions'] else 0
    
    print(f"\n🎯 Detailed Analysis:")
    print(f"   1. AKURASI DATA:")
    print(f"      - Average Accuracy Score: {avg_accuracy:.2f}/6")
    print(f"      - Accuracy Rating: {'SANGAT BAIK' if avg_accuracy >= 4 else 'BAIK' if avg_accuracy >= 3 else 'CUKUP' if avg_accuracy >= 2 else 'BURUK'}")
    
    print(f"\n   2. INTERAKTIF:")
    print(f"      - Average Interactivity Score: {avg_interactivity:.2f}/5")
    print(f"      - Interactivity Rating: {'SANGAT BAIK' if avg_interactivity >= 4 else 'BAIK' if avg_interactivity >= 3 else 'CUKUP' if avg_interactivity >= 2 else 'BURUK'}")
    
    print(f"\n   3. FAKE DATA:")
    print(f"      - Average Fake Data Score: {avg_fake_data:.2f}/5")
    print(f"      - Fake Data Rating: {'SANGAT BAIK' if avg_fake_data <= 1 else 'BAIK' if avg_fake_data <= 2 else 'CUKUP' if avg_fake_data <= 3 else 'BURUK'}")
    
    # Detailed question analysis
    print(f"\n📋 Detailed Question Analysis:")
    for question in results['questions']:
        analysis = question['analysis']
        print(f"\n   Q{question['id']}: {question['category']}")
        print(f"      Question: {question['question']}")
        print(f"      Response: {question['response'][:100]}{'...' if len(question['response']) > 100 else ''}")
        print(f"      Accuracy: {analysis['accuracy']}/6")
        print(f"      Interactivity: {analysis['interactivity']}/5")
        print(f"      Fake Data: {analysis['fake_data']}/5")
        if analysis['issues']:
            print(f"      Issues: {', '.join(analysis['issues'])}")
    
    # Recommendations
    print(f"\n💡 Recommendations:")
    if avg_accuracy < 3:
        print(f"   ⚠️  Improve data accuracy - add more weather parameters")
    if avg_interactivity < 3:
        print(f"   ⚠️  Improve interactivity - add more conversational elements")
    if avg_fake_data > 2:
        print(f"   ⚠️  Reduce fake data - improve data validation")
    
    print(f"\n🎉 Analysis completed!")

if __name__ == "__main__":
    print("🚀 Starting Tricky Weather Questions Test...")
    print("⚠️  Make sure the Flask server is running on http://localhost:5000")
    print("⚠️  This test will analyze accuracy, interactivity, and fake data")
    print("⚠️  Press Ctrl+C to stop testing\n")
    
    try:
        # Test tricky questions
        results = test_tricky_weather_questions()
        
        print(f"\n🎉 Tricky Weather Questions Test completed!")
        
    except KeyboardInterrupt:
        print(f"\n⏹️  Testing stopped by user")
    except Exception as e:
        print(f"\n❌ Testing failed: {e}")
