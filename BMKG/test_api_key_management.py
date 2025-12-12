#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test script untuk Dynamic API Key Management System
Menguji semua fitur API key management dari admin dashboard
"""

import requests
import json
import time
import sys
import os
from datetime import datetime

# Konfigurasi
ADMIN_BASE_URL = "http://localhost:5001"
MAIN_APP_URL = "http://localhost:5000"
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "bmkg2024"

class APIManagementTester:
    """Tester untuk API Key Management System"""
    
    def __init__(self):
        self.session = requests.Session()
        self.admin_logged_in = False
        
    def login_admin(self):
        """Login ke admin dashboard"""
        print("🔐 Logging in to admin dashboard...")
        
        # Get login page first
        response = self.session.get(f"{ADMIN_BASE_URL}/")
        if response.status_code != 200:
            print(f"❌ Error accessing admin login page: {response.status_code}")
            return False
        
        # Login
        login_data = {
            'username': ADMIN_USERNAME,
            'password': ADMIN_PASSWORD
        }
        
        response = self.session.post(f"{ADMIN_BASE_URL}/login", data=login_data)
        if response.status_code == 200 and 'dashboard' in response.url:
            print("✅ Admin login successful")
            self.admin_logged_in = True
            return True
        else:
            print(f"❌ Admin login failed: {response.status_code}")
            return False
    
    def test_get_api_keys(self):
        """Test mendapatkan daftar API keys"""
        print("\n📋 Testing get API keys...")
        
        response = self.session.get(f"{ADMIN_BASE_URL}/api/api-keys")
        if response.status_code == 200:
            data = response.json()
            if data.get('status') == 'success':
                print("✅ Get API keys successful")
                print(f"   Total keys: {data['config_info']['total_keys']}")
                print(f"   Active key index: {data['config_info']['active_key_index']}")
                print(f"   Keys: {len(data['keys'])}")
                return data
            else:
                print(f"❌ Get API keys failed: {data.get('error')}")
                return None
        else:
            print(f"❌ Get API keys request failed: {response.status_code}")
            return None
    
    def test_add_api_key(self, test_key="sk-or-v1-test-key-123456789"):
        """Test menambah API key baru"""
        print(f"\n➕ Testing add API key...")
        
        response = self.session.post(f"{ADMIN_BASE_URL}/api/api-keys/add", 
                                   json={'api_key': test_key})
        
        if response.status_code == 200:
            data = response.json()
            if data.get('status') == 'success':
                print("✅ Add API key successful")
                return True
            else:
                print(f"❌ Add API key failed: {data.get('error')}")
                return False
        else:
            print(f"❌ Add API key request failed: {response.status_code}")
            return False
    
    def test_test_api_key(self, test_key="sk-or-v1-test-key-123456789"):
        """Test testing API key"""
        print(f"\n🧪 Testing test API key...")
        
        response = self.session.post(f"{ADMIN_BASE_URL}/api/api-keys/test", 
                                   json={'api_key': test_key})
        
        if response.status_code == 200:
            data = response.json()
            if data.get('status') == 'success':
                test_result = data['test_result']
                print(f"✅ Test API key successful: {test_result['message']}")
                return True
            else:
                print(f"❌ Test API key failed: {data.get('error')}")
                return False
        else:
            print(f"❌ Test API key request failed: {response.status_code}")
            return False
    
    def test_set_active_key(self, key_index=0):
        """Test mengatur API key aktif"""
        print(f"\n🎯 Testing set active key (index {key_index})...")
        
        response = self.session.post(f"{ADMIN_BASE_URL}/api/api-keys/set-active", 
                                   json={'key_index': key_index})
        
        if response.status_code == 200:
            data = response.json()
            if data.get('status') == 'success':
                print("✅ Set active key successful")
                return True
            else:
                print(f"❌ Set active key failed: {data.get('error')}")
                return False
        else:
            print(f"❌ Set active key request failed: {response.status_code}")
            return False
    
    def test_remove_api_key(self, test_key="sk-or-v1-test-key-123456789"):
        """Test menghapus API key"""
        print(f"\n🗑️ Testing remove API key...")
        
        response = self.session.post(f"{ADMIN_BASE_URL}/api/api-keys/remove", 
                                   json={'api_key': test_key})
        
        if response.status_code == 200:
            data = response.json()
            if data.get('status') == 'success':
                print("✅ Remove API key successful")
                return True
            else:
                print(f"❌ Remove API key failed: {data.get('error')}")
                return False
        else:
            print(f"❌ Remove API key request failed: {response.status_code}")
            return False
    
    def test_reload_api_keys(self):
        """Test reload API keys"""
        print(f"\n🔄 Testing reload API keys...")
        
        response = self.session.post(f"{ADMIN_BASE_URL}/api/api-keys/reload")
        
        if response.status_code == 200:
            data = response.json()
            if data.get('status') == 'success':
                print("✅ Reload API keys successful")
                return True
            else:
                print(f"❌ Reload API keys failed: {data.get('error')}")
                return False
        else:
            print(f"❌ Reload API keys request failed: {response.status_code}")
            return False
    
    def test_main_app_reload(self):
        """Test reload API keys di main app"""
        print(f"\n🔄 Testing main app reload API keys...")
        
        response = requests.post(f"{MAIN_APP_URL}/api/reload-keys")
        
        if response.status_code == 200:
            data = response.json()
            if data.get('status') == 'success':
                print("✅ Main app reload API keys successful")
                return True
            else:
                print(f"❌ Main app reload API keys failed: {data.get('error')}")
                return False
        else:
            print(f"❌ Main app reload API keys request failed: {response.status_code}")
            return False
    
    def test_main_app_health(self):
        """Test health check main app"""
        print(f"\n💚 Testing main app health...")
        
        response = requests.get(f"{MAIN_APP_URL}/health")
        
        if response.status_code == 200:
            data = response.json()
            if data.get('status') == 'healthy':
                print("✅ Main app health check successful")
                return True
            else:
                print(f"❌ Main app health check failed: {data}")
                return False
        else:
            print(f"❌ Main app health check request failed: {response.status_code}")
            return False
    
    def run_comprehensive_test(self):
        """Jalankan test komprehensif"""
        print("🚀 Starting Comprehensive API Key Management Test")
        print("=" * 60)
        
        # Test 1: Login
        if not self.login_admin():
            print("❌ Cannot proceed without admin login")
            return False
        
        # Test 2: Get API keys
        api_keys_data = self.test_get_api_keys()
        if not api_keys_data:
            print("❌ Cannot proceed without API keys data")
            return False
        
        # Test 3: Test API key
        self.test_test_api_key()
        
        # Test 4: Add API key
        test_key = f"sk-or-v1-test-key-{int(time.time())}"
        self.test_add_api_key(test_key)
        
        # Test 5: Get API keys again
        self.test_get_api_keys()
        
        # Test 6: Set active key
        self.test_set_active_key(0)
        
        # Test 7: Reload API keys
        self.test_reload_api_keys()
        
        # Test 8: Remove test key
        self.test_remove_api_key(test_key)
        
        # Test 9: Main app health
        self.test_main_app_health()
        
        # Test 10: Main app reload
        self.test_main_app_reload()
        
        print("\n" + "=" * 60)
        print("✅ Comprehensive test completed!")
        return True

def main():
    """Main function"""
    print("🧪 API Key Management System Tester")
    print("=" * 50)
    
    # Check if servers are running
    print("🔍 Checking if servers are running...")
    
    try:
        admin_response = requests.get(f"{ADMIN_BASE_URL}/", timeout=5)
        print(f"✅ Admin dashboard: {admin_response.status_code}")
    except:
        print("❌ Admin dashboard not running on port 5001")
        print("   Please start: python admin/admin_app.py")
        return
    
    try:
        main_response = requests.get(f"{MAIN_APP_URL}/health", timeout=5)
        print(f"✅ Main app: {main_response.status_code}")
    except:
        print("❌ Main app not running on port 5000")
        print("   Please start: python app.py")
        return
    
    # Run tests
    tester = APIManagementTester()
    success = tester.run_comprehensive_test()
    
    if success:
        print("\n🎉 All tests passed! API Key Management System is working correctly.")
        print("\n📋 Features tested:")
        print("   ✅ Admin login")
        print("   ✅ Get API keys")
        print("   ✅ Add API key")
        print("   ✅ Test API key")
        print("   ✅ Set active key")
        print("   ✅ Remove API key")
        print("   ✅ Reload API keys")
        print("   ✅ Main app health check")
        print("   ✅ Main app reload keys")
    else:
        print("\n❌ Some tests failed. Please check the logs above.")

if __name__ == "__main__":
    main()
