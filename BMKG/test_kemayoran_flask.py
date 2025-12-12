#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Test script khusus untuk menguji Kemayoran dengan Flask endpoint
"""

import requests
import json
import time

def test_kemayoran_flask():
    """Test Kemayoran dengan Flask endpoint"""
    try:
        print("=== TEST KEMAYORAN FLASK ENDPOINT ===")
        
        # Test message
        test_message = "Cuaca di Kemayoran"
        user_id = f"test_kemayoran_flask_{int(time.time())}"
        
        print(f"Testing message: '{test_message}'")
        print(f"User ID: {user_id}")
        print()
        
        # Prepare request
        url = "http://localhost:5000/chat"
        payload = {
            "message": test_message,
            "user_id": user_id
        }
        
        print("Sending request to Flask endpoint...")
        print(f"URL: {url}")
        print(f"Payload: {payload}")
        print()
        
        # Send request
        response = requests.post(url, json=payload, timeout=60)
        
        print(f"Status Code: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")
        print()
        
        if response.status_code == 200:
            try:
                data = response.json()
                print("=== RESPONSE DATA ===")
                print(f"Response type: {type(data)}")
                print(f"Response keys: {list(data.keys()) if isinstance(data, dict) else 'Not a dict'}")
                print()
                
                if isinstance(data, dict):
                    if 'response' in data:
                        response_text = data['response']
                        print(f"Response text length: {len(response_text)}")
                        try:
                            print(f"Response text: {response_text}")
                        except UnicodeEncodeError:
                            print("Response text: [Contains Unicode characters that cannot be displayed]")
                            # Try to extract BMKG link without printing full response
                            if "bmkg.go.id" in response_text:
                                import re
                                link_pattern = r'https://www\.bmkg\.go\.id/[^\s]*'
                                links = re.findall(link_pattern, response_text)
                                if links:
                                    print(f"BMKG Link found: {links[0]}")
                        print()
                        
                        # Check for BMKG link
                        if "bmkg.go.id" in response_text:
                            print("=== BMKG LINK FOUND ===")
                            import re
                            link_pattern = r'https://www\.bmkg\.go\.id/[^\s]*'
                            links = re.findall(link_pattern, response_text)
                            if links:
                                print(f"BMKG Link: {links[0]}")
                                
                                # Check if link contains correct code
                                if "31.71.03.1001" in links[0]:
                                    print("CORRECT: Link contains correct Kemayoran code (31.71.03.1001)")
                                elif "33.74.01.1001" in links[0]:
                                    print("INCORRECT: Link contains wrong code (33.74.01.1001)")
                                else:
                                    print(f"UNKNOWN: Link contains different code: {links[0]}")
                            else:
                                print("No BMKG link found in response")
                        else:
                            print("No BMKG link found in response")
                    else:
                        print("No 'response' key found in data")
                        print(f"Full data: {data}")
                else:
                    print(f"Response is not a dict: {data}")
                    
            except json.JSONDecodeError as e:
                print(f"JSON decode error: {e}")
                print(f"Raw response: {response.text}")
        else:
            print(f"HTTP Error: {response.status_code}")
            print(f"Response: {response.text}")
        
        return response
        
    except requests.exceptions.Timeout:
        print("ERROR: Request timed out")
        return None
    except requests.exceptions.ConnectionError:
        print("ERROR: Connection error - server might not be running")
        return None
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    test_kemayoran_flask()
