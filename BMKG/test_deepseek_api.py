#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test script untuk menguji koneksi DeepSeek API
"""

import requests
import json
import os

def test_deepseek_api():
    """Test koneksi ke DeepSeek API"""
    
    # API key yang baru
    api_key = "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"
    
    url = "https://openrouter.ai/api/v1/chat/completions"
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    data = {
        "model": "deepseek/deepseek-chat",
        "messages": [
            {
                "role": "user", 
                "content": "Halo, apa kabar? Tolong jawab dalam bahasa Indonesia."
            }
        ],
        "max_tokens": 100,
        "temperature": 0.7
    }
    
    try:
        print("Testing DeepSeek API connection...")
        print(f"URL: {url}")
        print(f"Model: {data['model']}")
        
        response = requests.post(url, headers=headers, json=data, timeout=30)
        
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            content = result['choices'][0]['message']['content']
            print(f"SUCCESS! Response: {content}")
            return True
        else:
            print(f"ERROR! Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"EXCEPTION: {str(e)}")
        return False

if __name__ == "__main__":
    test_deepseek_api()
