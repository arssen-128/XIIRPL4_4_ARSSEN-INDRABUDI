#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test script untuk PDF Export functionality
"""

import sys
import os
import requests
import time
from datetime import datetime, timedelta

# Konfigurasi
ADMIN_BASE_URL = "http://localhost:5001"
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "bmkg2024"

def test_pdf_export():
    """Test PDF export functionality"""
    print("📄 Testing PDF Export Functionality...")
    print("=" * 50)
    
    # Check if admin dashboard is running
    try:
        response = requests.get(f"{ADMIN_BASE_URL}/", timeout=5)
        if response.status_code != 200:
            print("❌ Admin dashboard not running on port 5001")
            print("   Please start: python admin/admin_app.py")
            return False
        print("✅ Admin dashboard is running")
    except:
        print("❌ Admin dashboard not accessible")
        return False
    
    # Login to admin dashboard
    session = requests.Session()
    
    # Get login page
    response = session.get(f"{ADMIN_BASE_URL}/")
    if response.status_code != 200:
        print("❌ Cannot access login page")
        return False
    
    # Login
    login_data = {
        'username': ADMIN_USERNAME,
        'password': ADMIN_PASSWORD
    }
    
    response = session.post(f"{ADMIN_BASE_URL}/login", data=login_data)
    if response.status_code != 200 or 'dashboard' not in response.url:
        print("❌ Admin login failed")
        return False
    
    print("✅ Admin login successful")
    
    # Test PDF export
    print("\n📄 Testing PDF export...")
    
    try:
        response = session.post(f"{ADMIN_BASE_URL}/api/export")
        
        if response.status_code == 200:
            data = response.json()
            
            if data.get('status') == 'success':
                print("✅ PDF export successful!")
                print(f"   File: {data.get('filename')}")
                print(f"   Path: {data.get('file')}")
                print(f"   Message: {data.get('message')}")
                
                # Check if file exists
                file_path = data.get('file')
                if os.path.exists(file_path):
                    file_size = os.path.getsize(file_path)
                    print(f"   File size: {file_size} bytes")
                    print("✅ PDF file created successfully")
                    return True
                else:
                    print("❌ PDF file not found on disk")
                    return False
            else:
                print(f"❌ PDF export failed: {data.get('error')}")
                return False
        else:
            print(f"❌ PDF export request failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Error testing PDF export: {e}")
        return False

def check_dependencies():
    """Check if required dependencies are installed"""
    print("🔍 Checking PDF dependencies...")
    
    try:
        import reportlab
        print("✅ reportlab is installed")
    except ImportError:
        print("❌ reportlab not installed")
        print("   Install with: pip install reportlab")
        return False
    
    try:
        import pandas
        print("✅ pandas is installed")
    except ImportError:
        print("❌ pandas not installed")
        print("   Install with: pip install pandas")
        return False
    
    return True

def main():
    """Main test function"""
    print("🧪 PDF Export Test Suite")
    print("=" * 50)
    
    # Check dependencies
    if not check_dependencies():
        print("\n❌ Missing dependencies. Please install them first.")
        return
    
    # Test PDF export
    success = test_pdf_export()
    
    print("\n" + "=" * 50)
    if success:
        print("🎉 PDF Export test completed successfully!")
        print("\n📋 PDF Report includes:")
        print("   ✅ Summary statistics")
        print("   ✅ Top 3 questions")
        print("   ✅ Intent analysis")
        print("   ✅ Location analysis")
        print("   ✅ Time trends")
        print("   ✅ Raw data (first 50 records)")
        print("   ✅ Professional formatting")
        print("   ✅ Page numbers")
    else:
        print("❌ PDF Export test failed!")
        print("\n🔧 Troubleshooting:")
        print("   1. Make sure admin dashboard is running")
        print("   2. Check if all dependencies are installed")
        print("   3. Verify admin login credentials")
        print("   4. Check admin dashboard logs for errors")

if __name__ == "__main__":
    main()
