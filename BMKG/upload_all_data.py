#!/usr/bin/env python3
"""
Script untuk upload semua data dari file BMKG ke database MySQL
Mengupload data dari pertanyaan.txt dan file-file lainnya ke database
"""

import mysql.connector
import json
import os
import sys
import re
from datetime import datetime, timedelta
import random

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

def upload_pertanyaan_data():
    """Upload data dari pertanyaan.txt ke database"""
    print("Step 1: Uploading data from pertanyaan.txt...")
    
    pertanyaan_file = os.path.join(os.path.dirname(__file__), 'pertanyaan.txt')
    if not os.path.exists(pertanyaan_file):
        print("[INFO] pertanyaan.txt not found, skipping...")
        return 0
    
    connection = connect_database()
    if not connection:
        return 0
    
    try:
        cursor = connection.cursor()
        
        # Check existing data
        cursor.execute("SELECT COUNT(*) FROM user_questions")
        existing_count = cursor.fetchone()[0]
        
        if existing_count > 0:
            print(f"[INFO] Database already has {existing_count} records")
            print("[INFO] Adding more data from pertanyaan.txt...")
        
        uploaded_count = 0
        
        with open(pertanyaan_file, 'r', encoding='utf-8') as f:
            for line_num, line in enumerate(f, 1):
                line = line.strip()
                if line:
                    # Parse format: [timestamp] user_id | session_id | question
                    match = re.match(r'\[(.*?)\] (.*?) \| (.*?) \| (.*)', line)
                    if match:
                        timestamp_str, user_id, session_id, question = match.groups()
                        try:
                            timestamp = datetime.fromisoformat(timestamp_str)
                            
                            # Check if record already exists
                            cursor.execute("""
                                SELECT id FROM user_questions 
                                WHERE timestamp = %s AND user_id = %s AND session_id = %s AND question = %s
                            """, (timestamp, user_id, session_id, question))
                            
                            if cursor.fetchone():
                                continue  # Skip duplicate
                            
                            # Insert new record
                            insert_query = """
                            INSERT INTO user_questions (timestamp, user_id, session_id, question)
                            VALUES (%s, %s, %s, %s)
                            """
                            cursor.execute(insert_query, (timestamp, user_id, session_id, question))
                            uploaded_count += 1
                            
                            if uploaded_count % 100 == 0:
                                print(f"[PROGRESS] Uploaded {uploaded_count} records...")
                                
                        except ValueError:
                            print(f"[WARNING] Invalid timestamp at line {line_num}: {timestamp_str}")
                            continue
        
        connection.commit()
        cursor.close()
        connection.close()
        
        print(f"[OK] Uploaded {uploaded_count} new records from pertanyaan.txt")
        return uploaded_count
        
    except mysql.connector.Error as e:
        print(f"[ERROR] Error uploading pertanyaan.txt: {e}")
        return 0

def generate_sample_data():
    """Generate sample data untuk testing"""
    print("Step 2: Generating sample data...")
    
    connection = connect_database()
    if not connection:
        return 0
    
    try:
        cursor = connection.cursor()
        
        # Sample questions dengan berbagai intent
        sample_questions = [
            # Cuaca questions
            ("Bagaimana cuaca hari ini?", "cuaca", "Jakarta"),
            ("Apakah akan hujan besok?", "cuaca", "Bandung"),
            ("Berapa suhu di Surabaya?", "cuaca", "Surabaya"),
            ("Cuaca di Yogyakarta bagaimana?", "cuaca", "Yogyakarta"),
            ("Apakah cerah di Medan?", "cuaca", "Medan"),
            
            # Gempa questions
            ("Ada gempa terbaru?", "gempa", None),
            ("Gempa di Bali?", "gempa", "Bali"),
            ("Apakah ada gempa kemarin?", "gempa", None),
            ("Gempa terbaru di Jawa?", "gempa", "Jawa"),
            ("Berita gempa hari ini?", "gempa", None),
            
            # Umum questions
            ("Apa itu BMKG?", "umum", None),
            ("Bagaimana cara kerja BMKG?", "umum", None),
            ("Informasi tentang BMKG", "umum", None),
            ("BMKG itu apa?", "umum", None),
            ("Tentang BMKG", "umum", None),
        ]
        
        # Generate data untuk 30 hari terakhir
        start_date = datetime.now() - timedelta(days=30)
        generated_count = 0
        
        for day in range(30):
            current_date = start_date + timedelta(days=day)
            
            # Generate 5-15 questions per day
            questions_per_day = random.randint(5, 15)
            
            for i in range(questions_per_day):
                # Random time dalam sehari
                random_hour = random.randint(8, 22)
                random_minute = random.randint(0, 59)
                random_second = random.randint(0, 59)
                
                timestamp = current_date.replace(
                    hour=random_hour,
                    minute=random_minute,
                    second=random_second
                )
                
                # Random question
                question, intent, location = random.choice(sample_questions)
                
                # Generate user_id dan session_id
                user_id = f"user_{random.randint(1000000, 9999999)}"
                session_id = f"{timestamp.strftime('%Y%m%d%H%M%S')}-{user_id}"
                
                # Check if record already exists
                cursor.execute("""
                    SELECT id FROM user_questions 
                    WHERE timestamp = %s AND user_id = %s AND session_id = %s
                """, (timestamp, user_id, session_id))
                
                if cursor.fetchone():
                    continue  # Skip duplicate
                
                # Insert sample data
                insert_query = """
                INSERT INTO user_questions (timestamp, user_id, session_id, question, intent, location)
                VALUES (%s, %s, %s, %s, %s, %s)
                """
                cursor.execute(insert_query, (
                    timestamp, user_id, session_id, question, intent, location
                ))
                generated_count += 1
        
        connection.commit()
        cursor.close()
        connection.close()
        
        print(f"[OK] Generated {generated_count} sample records")
        return generated_count
        
    except mysql.connector.Error as e:
        print(f"[ERROR] Error generating sample data: {e}")
        return 0

def upload_test_data():
    """Upload data dari file test ke database"""
    print("Step 3: Processing test files...")
    
    test_files = [
        'test_chatbot_questions.py',
        'test_tricky_weather_questions.py',
        'test_web_bug_scenarios.py'
    ]
    
    connection = connect_database()
    if not connection:
        return 0
    
    try:
        cursor = connection.cursor()
        uploaded_count = 0
        
        for test_file in test_files:
            file_path = os.path.join(os.path.dirname(__file__), test_file)
            if not os.path.exists(file_path):
                continue
            
            print(f"[INFO] Processing {test_file}...")
            
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                
                # Extract questions from test files
                questions = []
                
                # Look for question patterns
                patterns = [
                    r'"([^"]*\?[^"]*)"',  # Questions in quotes
                    r"'([^']*\?[^']*)'",  # Questions in single quotes
                    r'question[=:]\s*["\']([^"\']*)["\']',  # question = "..."
                    r'input[=:]\s*["\']([^"\']*)["\']',  # input = "..."
                ]
                
                for pattern in patterns:
                    matches = re.findall(pattern, content, re.IGNORECASE)
                    for match in matches:
                        if '?' in match and len(match) > 10:
                            questions.append(match.strip())
                
                # Upload extracted questions
                for question in questions[:20]:  # Limit to 20 questions per file
                    timestamp = datetime.now() - timedelta(days=random.randint(1, 30))
                    user_id = f"test_user_{random.randint(1000, 9999)}"
                    session_id = f"test_session_{random.randint(1000, 9999)}"
                    
                    # Determine intent based on question content
                    intent = "umum"
                    if any(word in question.lower() for word in ['cuaca', 'hujan', 'suhu', 'cerah']):
                        intent = "cuaca"
                    elif any(word in question.lower() for word in ['gempa', 'bumi']):
                        intent = "gempa"
                    
                    # Check if record already exists
                    cursor.execute("""
                        SELECT id FROM user_questions 
                        WHERE question = %s AND user_id = %s
                    """, (question, user_id))
                    
                    if cursor.fetchone():
                        continue  # Skip duplicate
                    
                    # Insert test data
                    insert_query = """
                    INSERT INTO user_questions (timestamp, user_id, session_id, question, intent)
                    VALUES (%s, %s, %s, %s, %s)
                    """
                    cursor.execute(insert_query, (
                        timestamp, user_id, session_id, question, intent
                    ))
                    uploaded_count += 1
        
        connection.commit()
        cursor.close()
        connection.close()
        
        print(f"[OK] Uploaded {uploaded_count} test records")
        return uploaded_count
        
    except mysql.connector.Error as e:
        print(f"[ERROR] Error uploading test data: {e}")
        return 0

def update_analytics():
    """Update analytics data"""
    print("Step 4: Updating analytics data...")
    
    connection = connect_database()
    if not connection:
        return 0
    
    try:
        cursor = connection.cursor()
        
        # Get analytics data
        cursor.execute("""
            SELECT 
                DATE(timestamp) as date,
                COUNT(*) as total_questions,
                COUNT(DISTINCT user_id) as unique_users,
                SUM(CASE WHEN intent = 'cuaca' THEN 1 ELSE 0 END) as intent_cuaca,
                SUM(CASE WHEN intent = 'gempa' THEN 1 ELSE 0 END) as intent_gempa,
                SUM(CASE WHEN intent = 'umum' THEN 1 ELSE 0 END) as intent_umum
            FROM user_questions 
            WHERE timestamp >= DATE_SUB(NOW(), INTERVAL 30 DAY)
            GROUP BY DATE(timestamp)
            ORDER BY date DESC
        """)
        
        analytics_data = cursor.fetchall()
        
        # Insert/update analytics
        for row in analytics_data:
            date, total, unique_users, cuaca, gempa, umum = row
            
            cursor.execute("""
                INSERT INTO analytics_data 
                (date, total_questions, unique_users, intent_cuaca, intent_gempa, intent_umum)
                VALUES (%s, %s, %s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE
                total_questions = VALUES(total_questions),
                unique_users = VALUES(unique_users),
                intent_cuaca = VALUES(intent_cuaca),
                intent_gempa = VALUES(intent_gempa),
                intent_umum = VALUES(intent_umum),
                updated_at = CURRENT_TIMESTAMP
            """, (date, total, unique_users, cuaca, gempa, umum))
        
        connection.commit()
        cursor.close()
        connection.close()
        
        print(f"[OK] Updated analytics for {len(analytics_data)} days")
        return len(analytics_data)
        
    except mysql.connector.Error as e:
        print(f"[ERROR] Error updating analytics: {e}")
        return 0

def show_database_stats():
    """Show database statistics"""
    print("Step 5: Database Statistics...")
    
    connection = connect_database()
    if not connection:
        return
    
    try:
        cursor = connection.cursor()
        
        # Total questions
        cursor.execute("SELECT COUNT(*) FROM user_questions")
        total_questions = cursor.fetchone()[0]
        
        # Unique users
        cursor.execute("SELECT COUNT(DISTINCT user_id) FROM user_questions")
        unique_users = cursor.fetchone()[0]
        
        # Intent breakdown
        cursor.execute("""
            SELECT intent, COUNT(*) as count 
            FROM user_questions 
            WHERE intent IS NOT NULL 
            GROUP BY intent 
            ORDER BY count DESC
        """)
        intent_stats = cursor.fetchall()
        
        # Recent activity
        cursor.execute("""
            SELECT COUNT(*) FROM user_questions 
            WHERE timestamp >= DATE_SUB(NOW(), INTERVAL 24 HOUR)
        """)
        recent_questions = cursor.fetchone()[0]
        
        # Date range
        cursor.execute("""
            SELECT MIN(timestamp), MAX(timestamp) FROM user_questions
        """)
        date_range = cursor.fetchone()
        
        cursor.close()
        connection.close()
        
        print(f"[STATS] Total Questions: {total_questions:,}")
        print(f"[STATS] Unique Users: {unique_users:,}")
        print(f"[STATS] Recent (24h): {recent_questions:,}")
        print(f"[STATS] Date Range: {date_range[0]} to {date_range[1]}")
        print(f"[STATS] Intent Breakdown:")
        for intent, count in intent_stats:
            print(f"         {intent}: {count:,}")
        
    except mysql.connector.Error as e:
        print(f"[ERROR] Error getting stats: {e}")

def main():
    """Main function untuk upload semua data"""
    print("BMKG Data Upload to Database")
    print("=" * 50)
    
    # Test database connection
    connection = connect_database()
    if not connection:
        print("[ERROR] Cannot connect to database. Please check MySQL connection.")
        return False
    
    connection.close()
    print("[OK] Database connection successful")
    print()
    
    total_uploaded = 0
    
    # Step 1: Upload pertanyaan.txt
    uploaded = upload_pertanyaan_data()
    total_uploaded += uploaded
    
    # Step 2: Generate sample data
    generated = generate_sample_data()
    total_uploaded += generated
    
    # Step 3: Upload test data
    test_uploaded = upload_test_data()
    total_uploaded += test_uploaded
    
    # Step 4: Update analytics
    analytics_updated = update_analytics()
    
    # Step 5: Show stats
    print()
    show_database_stats()
    
    print()
    print(f"[SUCCESS] Data upload completed!")
    print(f"[SUMMARY] Total new records: {total_uploaded:,}")
    print(f"[SUMMARY] Analytics updated: {analytics_updated} days")
    print()
    print("Next steps:")
    print("   1. Check phpMyAdmin to view your data")
    print("   2. Start chatbot: python app.py")
    print("   3. Start admin dashboard: python admin/admin_app.py")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
