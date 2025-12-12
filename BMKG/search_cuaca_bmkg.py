#!/usr/bin/env python3
"""
Script untuk search endpoint API yang tersembunyi di website cuaca BMKG
"""

import requests
import re
import json
from urllib.parse import urljoin

def search_api_endpoints(url, description):
    """Search endpoint API yang tersembunyi"""
    try:
        print(f"\n🔍 Searching API endpoints in: {description}")
        print(f"URL: {url}")
        
        response = requests.get(url, timeout=15)
        if response.status_code == 200:
            html_content = response.text
            
            # Search pattern untuk API endpoint
            api_patterns = [
                r'https?://[^\s"\']+api[^\s"\']*',
                r'https?://[^\s"\']+\.json',
                r'https?://[^\s"\']+data[^\s"\']*',
                r'https?://[^\s"\']+cuaca[^\s"\']*',
                r'https?://[^\s"\']+weather[^\s"\']*',
                r'https?://[^\s"\']+forecast[^\s"\']*',
                r'https?://[^\s"\']+prakiraan[^\s"\']*',
                r'https?://[^\s"\']+kondisi[^\s"\']*',
                r'https?://[^\s"\']+suhu[^\s"\']*',
                r'https?://[^\s"\']+hujan[^\s"\']*',
                r'https?://[^\s"\']+angin[^\s"\']*',
                r'https?://[^\s"\']+kelembaban[^\s"\']*',
            ]
            
            found_endpoints = set()
            for pattern in api_patterns:
                matches = re.findall(pattern, html_content, re.IGNORECASE)
                for match in matches:
                    # Normalize URL
                    if match.startswith('//'):
                        match = 'https:' + match
                    elif match.startswith('/'):
                        match = urljoin(url, match)
                    
                    # Filter hanya URL yang relevan
                    if any(keyword in match.lower() for keyword in ['api', 'data', 'cuaca', 'weather', 'json']):
                        found_endpoints.add(match)
            
            if found_endpoints:
                print(f"✅ Found {len(found_endpoints)} potential API endpoints:")
                for endpoint in sorted(found_endpoints):
                    print(f"   - {endpoint}")
            else:
                print("❌ No API endpoints found")
                
            # Search untuk JavaScript yang mungkin manggil API
            js_patterns = [
                r'fetch\([\'"]([^\'"]+)[\'"]',
                r'axios\.get\([\'"]([^\'"]+)[\'"]',
                r'\.ajax\([\'"]([^\'"]+)[\'"]',
                r'url:\s*[\'"]([^\'"]+)[\'"]',
                r'endpoint:\s*[\'"]([^\'"]+)[\'"]',
            ]
            
            js_endpoints = set()
            for pattern in js_patterns:
                matches = re.findall(pattern, html_content, re.IGNORECASE)
                for match in matches:
                    if match.startswith('//'):
                        match = 'https:' + match
                    elif match.startswith('/'):
                        match = urljoin(url, match)
                    
                    if any(keyword in match.lower() for keyword in ['api', 'data', 'cuaca', 'weather', 'json']):
                        js_endpoints.add(match)
            
            if js_endpoints:
                print(f"✅ Found {len(js_endpoints)} JavaScript API calls:")
                for endpoint in sorted(js_endpoints):
                    print(f"   - {endpoint}")
                    
        else:
            print(f"❌ Failed to fetch: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Error: {e}")

def test_cuaca_endpoints():
    """Test endpoint cuaca yang mungkin ada"""
    print("\n🚀 Testing Cuaca BMKG Endpoints...")
    
    # Endpoint yang mungkin ada berdasarkan website cuaca BMKG
    cuaca_endpoints = [
        # Endpoint cuaca yang mungkin ada
        ("https://cuaca.bmkg.go.id/api/", "Cuaca BMKG API"),
        ("https://cuaca.bmkg.go.id/api/v1/", "Cuaca BMKG API v1"),
        ("https://cuaca.bmkg.go.id/api/cuaca/", "Cuaca BMKG API Cuaca"),
        ("https://cuaca.bmkg.go.id/api/weather/", "Cuaca BMKG API Weather"),
        
        # Endpoint data cuaca
        ("https://cuaca.bmkg.go.id/data/", "Cuaca BMKG Data"),
        ("https://cuaca.bmkg.go.id/data/cuaca/", "Cuaca BMKG Data Cuaca"),
        ("https://cuaca.bmkg.go.id/data/weather/", "Cuaca BMKG Data Weather"),
        
        # Endpoint prakiraan
        ("https://cuaca.bmkg.go.id/prakiraan/", "Cuaca BMKG Prakiraan"),
        ("https://cuaca.bmkg.go.id/forecast/", "Cuaca BMKG Forecast"),
        
        # Endpoint dengan format yang berbeda
        ("https://cuaca.bmkg.go.id/api/cuaca.json", "Cuaca BMKG API Cuaca JSON"),
        ("https://cuaca.bmkg.go.id/api/weather.json", "Cuaca BMKG API Weather JSON"),
        ("https://cuaca.bmkg.go.id/data/cuaca.json", "Cuaca BMKG Data Cuaca JSON"),
        
        # Endpoint alternatif
        ("https://cuaca.bmkg.go.id/api/kondisi-cuaca", "Cuaca BMKG API Kondisi Cuaca"),
        ("https://cuaca.bmkg.go.id/api/suhu", "Cuaca BMKG API Suhu"),
        ("https://cuaca.bmkg.go.id/api/hujan", "Cuaca BMKG API Hujan"),
        ("https://cuaca.bmkg.go.id/api/angin", "Cuaca BMKG API Angin"),
    ]
    
    for url, description in cuaca_endpoints:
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
    print("🚀 Searching for Hidden Cuaca BMKG API Endpoints...")
    
    # Search di website cuaca BMKG
    search_api_endpoints("https://cuaca.bmkg.go.id/", "Website Cuaca BMKG")
    search_api_endpoints("https://dataonline.bmkg.go.id/", "Website Data Online BMKG")
    
    # Test endpoint cuaca yang mungkin ada
    test_cuaca_endpoints()

if __name__ == "__main__":
    main()
