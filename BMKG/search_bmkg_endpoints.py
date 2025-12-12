#!/usr/bin/env python3
"""
Script untuk search endpoint BMKG yang mungkin tersembunyi
"""

import requests
import re
from urllib.parse import urljoin, urlparse
import json # Added missing import for json

def search_endpoints_in_html(url, description):
    """Search endpoint yang mungkin tersembunyi di HTML"""
    try:
        print(f"\n🔍 Searching in: {description}")
        print(f"URL: {url}")
        
        response = requests.get(url, timeout=15)
        if response.status_code == 200:
            html_content = response.text.lower()
            
            # Search pattern untuk endpoint
            patterns = [
                r'https?://[^\s"\']+\.json',
                r'https?://[^\s"\']+api[^\s"\']*',
                r'https?://[^\s"\']+data[^\s"\']*',
                r'https?://[^\s"\']+cuaca[^\s"\']*',
                r'https?://[^\s"\']+weather[^\s"\']*',
                r'https?://[^\s"\']+prakiraan[^\s"\']*',
                r'https?://[^\s"\']+forecast[^\s"\']*',
                r'https?://[^\s"\']+bmkg[^\s"\']*',
            ]
            
            found_endpoints = set()
            for pattern in patterns:
                matches = re.findall(pattern, html_content)
                for match in matches:
                    # Normalize URL
                    if match.startswith('//'):
                        match = 'https:' + match
                    elif match.startswith('/'):
                        match = urljoin(url, match)
                    
                    # Filter hanya URL BMKG
                    if 'bmkg.go.id' in match:
                        found_endpoints.add(match)
            
            if found_endpoints:
                print(f"✅ Found {len(found_endpoints)} potential endpoints:")
                for endpoint in sorted(found_endpoints):
                    print(f"   - {endpoint}")
            else:
                print("❌ No endpoints found")
                
        else:
            print(f"❌ Failed to fetch: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Error: {e}")

def test_found_endpoints():
    """Test endpoint yang ditemukan"""
    print("\n🚀 Testing Found Endpoints...")
    
    # Endpoint yang mungkin masih aktif (berdasarkan research)
    potential_endpoints = [
        # Endpoint yang mungkin ada tapi belum kita test
        ("https://api.bmkg.go.id/publik/", "API Publik Root"),
        ("https://api.bmkg.go.id/publik/cuaca/", "API Cuaca Publik"),
        ("https://api.bmkg.go.id/publik/weather/", "API Weather Publik"),
        
        # Endpoint dengan format yang berbeda
        ("https://api.bmkg.go.id/publik/prakiraan-cuaca/", "API Prakiraan Cuaca dengan slash"),
        ("https://api.bmkg.go.id/publik/prakiraan-cuaca/index", "API Prakiraan Cuaca Index"),
        ("https://api.bmkg.go.id/publik/prakiraan-cuaca/list", "API Prakiraan Cuaca List"),
        
        # Endpoint alternatif
        ("https://api.bmkg.go.id/publik/cuaca-terkini", "API Cuaca Terkini"),
        ("https://api.bmkg.go.id/publik/cuaca-hari-ini", "API Cuaca Hari Ini"),
        ("https://api.bmkg.go.id/publik/cuaca-besok", "API Cuaca Besok"),
        
        # Endpoint dengan format yang berbeda
        ("https://api.bmkg.go.id/publik/prakiraan-cuaca.json", "API Prakiraan Cuaca JSON"),
        ("https://api.bmkg.go.id/publik/prakiraan-cuaca.xml", "API Prakiraan Cuaca XML"),
        ("https://api.bmkg.go.id/publik/prakiraan-cuaca.csv", "API Prakiraan Cuaca CSV"),
    ]
    
    for url, description in potential_endpoints:
        try:
            print(f"\n🔍 Testing: {description}")
            print(f"URL: {url}")
            
            response = requests.get(url, timeout=10)
            print(f"Status: {response.status_code}")
            print(f"Content-Type: {response.headers.get('content-type', 'Unknown')}")
            
            if response.status_code == 200:
                try:
                    # Coba parse sebagai JSON
                    data = response.json()
                    print(f"✅ JSON Response: {type(data)}")
                    if isinstance(data, dict):
                        print(f"Keys: {list(data.keys())[:10]}")
                    elif isinstance(data, list):
                        print(f"List length: {len(data)}")
                except json.JSONDecodeError:
                    print(f"⚠️ Not JSON, content length: {len(response.text)}")
                    if "cuaca" in response.text.lower() or "weather" in response.text.lower():
                        print("🔍 Found weather content in response")
            else:
                print(f"❌ Error: {response.status_code}")
                
        except Exception as e:
            print(f"❌ Error: {e}")

def main():
    """Main function"""
    print("🚀 Searching for Hidden BMKG Endpoints...")
    
    # Search di website BMKG
    search_endpoints_in_html("https://www.bmkg.go.id/", "Website BMKG Main")
    search_endpoints_in_html("https://www.bmkg.go.id/cuaca/", "Website BMKG Cuaca")
    search_endpoints_in_html("https://www.bmkg.go.id/prakiraan-cuaca/", "Website BMKG Prakiraan")
    
    # Test endpoint yang mungkin ada
    test_found_endpoints()

if __name__ == "__main__":
    main()
