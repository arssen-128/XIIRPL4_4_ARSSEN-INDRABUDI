#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script untuk generate data test untuk dashboard admin
Mengirim beberapa pertanyaan ke chatbot untuk mengisi dashboard
"""

import requests
import json
import time
import random
from datetime import datetime, timedelta

# Konfigurasi
MAIN_APP_URL = "http://localhost:5000"
TEST_USER_ID = "test_user_dashboard"

# Daftar pertanyaan test
TEST_QUESTIONS = [
    "Bagaimana cuaca hari ini?",
    "Cuaca di Jakarta bagaimana?",
    "Ada gempa terbaru?",
    "Prakiraan cuaca besok di Bandung",
    "Suhu di Surabaya berapa?",
    "Apakah akan hujan di Yogyakarta?",
    "Gempa terakhir di mana?",
    "Cuaca di Bekasi cerah atau tidak?",
    "Berikan info cuaca terkini",
    "Ada gempa dirasakan hari ini?",
    "Cuaca di Medan bagaimana?",
    "Prakiraan cuaca minggu ini",
    "Suhu udara hari ini panas?",
    "Apakah akan turun hujan?",
    "Info gempa terkini",
    "Cuaca di Bali cerah?",
    "Prakiraan cuaca esok hari",
    "Gempa bumi terbaru",
    "Cuaca di Semarang bagaimana?",
    "Suhu di Makassar berapa?"
]

def send_test_questions():
    """Kirim pertanyaan test ke chatbot"""
    print("🚀 Starting Dashboard Data Generator...")
    print("=" * 50)
    
    # Check if main app is running
    try:
        response = requests.get(f"{MAIN_APP_URL}/health", timeout=5)
        if response.status_code != 200:
            print("❌ Main app not running. Please start: python app.py")
            return False
        print("✅ Main app is running")
    except:
        print("❌ Main app not accessible. Please start: python app.py")
        return False
    
    # Send test questions
    success_count = 0
    total_questions = len(TEST_QUESTIONS)
    
    print(f"\n📝 Sending {total_questions} test questions...")
    
    for i, question in enumerate(TEST_QUESTIONS, 1):
        try:
            # Generate unique user ID untuk setiap pertanyaan
            user_id = f"{TEST_USER_ID}_{i}"
            
            # Send question
            payload = {
                "message": question,
                "user_id": user_id,
                "location": None,
                "session_data": None
            }
            
            print(f"[{i:2d}/{total_questions}] {question}")
            
            response = requests.post(
                f"{MAIN_APP_URL}/chat",
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get('response'):
                    print(f"    ✅ Response received")
                    success_count += 1
                else:
                    print(f"    ⚠️  No response content")
            else:
                print(f"    ❌ HTTP {response.status_code}")
            
            # Delay antar pertanyaan
            time.sleep(2)
            
        except Exception as e:
            print(f"    ❌ Error: {str(e)}")
    
    print("\n" + "=" * 50)
    print(f"📊 Results:")
    print(f"   Total questions: {total_questions}")
    print(f"   Success: {success_count}")
    print(f"   Failed: {total_questions - success_count}")
    
    if success_count > 0:
        print(f"\n✅ Dashboard should now have data!")
        print(f"   Refresh admin dashboard: http://localhost:5001/dashboard")
        print(f"   Check pertanyaan.txt file for logged questions")
    else:
        print(f"\n❌ No data generated. Check main app logs.")
    
    return success_count > 0

def check_pertanyaan_file():
    """Check isi file pertanyaan.txt"""
    print("\n📄 Checking pertanyaan.txt file...")
    
    try:
        with open('pertanyaan.txt', 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        print(f"   Total lines: {len(lines)}")
        
        if lines:
            print("   Recent questions:")
            for line in lines[-5:]:  # Show last 5 lines
                print(f"   - {line.strip()}")
        else:
            print("   File is empty")
            
    except FileNotFoundError:
        print("   File pertanyaan.txt not found")
    except Exception as e:
        print(f"   Error reading file: {e}")

def main():
    """Main function"""
    print("🧪 Dashboard Data Generator")
    print("This script will send test questions to populate the admin dashboard")
    print()
    
    # Check current file status
    check_pertanyaan_file()
    
    # Ask for confirmation
    confirm = input("\nProceed with sending test questions? (y/n): ").lower()
    if confirm != 'y':
        print("Cancelled.")
        return
    
    # Send test questions
    success = send_test_questions()
    
    if success:
        print("\n🎉 Dashboard data generation completed!")
        print("\nNext steps:")
        print("1. Refresh admin dashboard: http://localhost:5001/dashboard")
        print("2. Check all analytics sections")
        print("3. Verify data is showing correctly")
    else:
        print("\n❌ Failed to generate dashboard data")
        print("Please check:")
        print("1. Main app is running on port 5000")
        print("2. No firewall blocking requests")
        print("3. Check main app logs for errors")

if __name__ == "__main__":
    main()
