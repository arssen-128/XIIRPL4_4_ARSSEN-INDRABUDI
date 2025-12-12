#!/usr/bin/env python3
"""
Script untuk backfill data yang sudah ada dengan intent analysis
Mengisi field intent, location, dan response yang masih NULL
"""

import mysql.connector
import json
import os
import sys
import re
from datetime import datetime

def load_database_config():
    """Load konfigurasi database"""
    config_path = os.path.join(os.path.dirname(__file__), 'config', 'database_config.json')
    
    if os.path.exists(config_path):
        with open(config_path, 'r', encoding='utf-8') as f:
            return json.load(f)['database']
    else:
        # Default config
        return {
            'host': 'localhost',
            'port': 3306,
            'user': 'root',
            'password': '',
            'database': 'bmkg_chatbot',
            'charset': 'utf8mb4'
        }

def connect_database():
    """Koneksi ke database"""
    config = load_database_config()
    try:
        connection = mysql.connector.connect(**config)
        return connection
    except mysql.connector.Error as e:
        print(f"[ERROR] Database connection failed: {e}")
        return None

def analyze_intent(question):
    """Analisis intent dari pertanyaan"""
    question_lower = question.lower()
    
    # Cuaca keywords
    cuaca_keywords = [
        'cuaca', 'hujan', 'suhu', 'cerah', 'panas', 'dingin', 'angin', 
        'berawan', 'mendung', 'badai', 'petir', 'kilat', 'prakiraan',
        'forecast', 'weather', 'temperature', 'humidity', 'kelembaban'
    ]
    
    # Gempa keywords
    gempa_keywords = [
        'gempa', 'bumi', 'seismik', 'getaran', 'earthquake', 'tremor',
        'epicenter', 'magnitude', 'richter', 'tsunami', 'lindu'
    ]
    
    # BMKG keywords
    bmkg_keywords = [
        'bmkg', 'meteorologi', 'klimatologi', 'geofisika', 'badan',
        'informasi', 'data', 'stasiun', 'pemantauan'
    ]
    
    # Check cuaca
    if any(keyword in question_lower for keyword in cuaca_keywords):
        return 'cuaca'
    
    # Check gempa
    if any(keyword in question_lower for keyword in gempa_keywords):
        return 'gempa'
    
    # Check BMKG
    if any(keyword in question_lower for keyword in bmkg_keywords):
        return 'umum'
    
    # Default
    return 'umum'

def extract_location_from_question(question):
    """Extract location dari pertanyaan"""
    question_lower = question.lower()
    
    # Common Indonesian cities
    cities = [
        'jakarta', 'bandung', 'surabaya', 'yogyakarta', 'medan', 'bali',
        'semarang', 'bekasi', 'malang', 'papua', 'aceh', 'sumatra',
        'kalimantan', 'sulawesi', 'jawa', 'banten', 'jabar', 'jateng',
        'jatim', 'sumut', 'sumsel', 'lampung', 'riau', 'kepri',
        'bengkulu', 'jambi', 'kaltim', 'kalteng', 'kalsel', 'kaltara',
        'sulut', 'sulteng', 'sulsel', 'sultra', 'gorontalo', 'maluku',
        'malut', 'ntb', 'ntt', 'papuabarat', 'papuabaratdaya'
    ]
    
    for city in cities:
        if city in question_lower:
            return city.title()
    
    return None

def generate_response_for_intent(intent, question):
    """Generate response berdasarkan intent"""
    if intent == 'cuaca':
        return f"Informasi cuaca untuk pertanyaan: {question}"
    elif intent == 'gempa':
        return f"Informasi gempa untuk pertanyaan: {question}"
    else:
        return f"Informasi umum BMKG untuk pertanyaan: {question}"

def backfill_null_data():
    """Backfill data yang masih NULL"""
    print("Backfilling NULL data with intent analysis...")
    
    connection = connect_database()
    if not connection:
        return 0
    
    try:
        cursor = connection.cursor()
        
        # Get records with NULL intent
        cursor.execute("""
            SELECT id, question FROM user_questions 
            WHERE intent IS NULL OR location IS NULL OR response IS NULL
            ORDER BY timestamp DESC
        """)
        
        records = cursor.fetchall()
        print(f"[INFO] Found {len(records)} records with NULL values")
        
        updated_count = 0
        
        for record_id, question in records:
            # Analyze intent
            intent = analyze_intent(question)
            
            # Extract location
            location = extract_location_from_question(question)
            
            # Generate response
            response = generate_response_for_intent(intent, question)
            
            # Update record
            update_query = """
            UPDATE user_questions 
            SET intent = %s, location = %s, response = %s, updated_at = CURRENT_TIMESTAMP
            WHERE id = %s
            """
            cursor.execute(update_query, (intent, location, response, record_id))
            updated_count += 1
            
            if updated_count % 100 == 0:
                print(f"[PROGRESS] Updated {updated_count} records...")
        
        connection.commit()
        cursor.close()
        connection.close()
        
        print(f"[OK] Backfilled {updated_count} records")
        return updated_count
        
    except mysql.connector.Error as e:
        print(f"[ERROR] Error backfilling data: {e}")
        return 0

def show_null_stats():
    """Show statistics about NULL values"""
    print("Checking NULL values statistics...")
    
    connection = connect_database()
    if not connection:
        return
    
    try:
        cursor = connection.cursor()
        
        # Count NULL values
        cursor.execute("SELECT COUNT(*) FROM user_questions WHERE intent IS NULL")
        null_intent = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM user_questions WHERE location IS NULL")
        null_location = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM user_questions WHERE response IS NULL")
        null_response = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM user_questions")
        total_records = cursor.fetchone()[0]
        
        cursor.close()
        connection.close()
        
        print(f"[STATS] Total Records: {total_records:,}")
        print(f"[STATS] NULL Intent: {null_intent:,}")
        print(f"[STATS] NULL Location: {null_location:,}")
        print(f"[STATS] NULL Response: {null_response:,}")
        
        if null_intent == 0 and null_location == 0 and null_response == 0:
            print("[SUCCESS] No NULL values found!")
        else:
            print("[INFO] Some NULL values still exist")
        
    except mysql.connector.Error as e:
        print(f"[ERROR] Error getting stats: {e}")

def main():
    """Main function untuk backfill data"""
    print("BMKG Data Backfill - Fix NULL Values")
    print("=" * 50)
    
    # Test database connection
    connection = connect_database()
    if not connection:
        print("[ERROR] Cannot connect to database. Please check MySQL connection.")
        return False
    
    connection.close()
    print("[OK] Database connection successful")
    print()
    
    # Show current stats
    show_null_stats()
    print()
    
    # Backfill data
    updated_count = backfill_null_data()
    
    # Show final stats
    print()
    show_null_stats()
    
    print()
    print(f"[SUCCESS] Backfill completed!")
    print(f"[SUMMARY] Updated records: {updated_count:,}")
    print()
    print("Next steps:")
    print("   1. Check phpMyAdmin to verify data")
    print("   2. Test chatbot to see new data with intent/location")
    print("   3. Check admin dashboard analytics")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

