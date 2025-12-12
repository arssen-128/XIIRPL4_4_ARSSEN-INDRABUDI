#!/usr/bin/env python3
"""
Script untuk setup database MySQL BMKG Chatbot
Jalankan script ini untuk membuat database dan tabel yang diperlukan
"""

import mysql.connector
import json
import os
import sys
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

def create_database():
    """Buat database jika belum ada"""
    config = load_database_config()
    
    try:
        # Connect tanpa database untuk membuat database
        connection = mysql.connector.connect(
            host=config['host'],
            port=config['port'],
            user=config['user'],
            password=config['password'],
            charset=config['charset']
        )
        
        cursor = connection.cursor()
        
        # Buat database
        create_db_query = f"""
        CREATE DATABASE IF NOT EXISTS {config['database']} 
        CHARACTER SET {config['charset']} 
        COLLATE utf8mb4_unicode_ci
        """
        
        cursor.execute(create_db_query)
        print(f"[OK] Database '{config['database']}' created successfully")
        
        cursor.close()
        connection.close()
        
        return True
        
    except mysql.connector.Error as e:
        print(f"[ERROR] Error creating database: {e}")
        return False

def create_tables():
    """Buat tabel-tabel yang diperlukan"""
    config = load_database_config()
    
    try:
        connection = mysql.connector.connect(**config)
        cursor = connection.cursor()
        
        # Tabel untuk menyimpan pertanyaan user
        create_questions_table = """
        CREATE TABLE IF NOT EXISTS user_questions (
            id INT AUTO_INCREMENT PRIMARY KEY,
            timestamp DATETIME NOT NULL,
            user_id VARCHAR(100) NOT NULL,
            session_id VARCHAR(100) NOT NULL,
            question TEXT NOT NULL,
            intent VARCHAR(50),
            location VARCHAR(100),
            response TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            INDEX idx_timestamp (timestamp),
            INDEX idx_user_id (user_id),
            INDEX idx_session_id (session_id),
            INDEX idx_intent (intent),
            INDEX idx_location (location)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """
        
        # Tabel untuk menyimpan session user
        create_sessions_table = """
        CREATE TABLE IF NOT EXISTS user_sessions (
            id INT AUTO_INCREMENT PRIMARY KEY,
            session_id VARCHAR(100) UNIQUE NOT NULL,
            user_id VARCHAR(100) NOT NULL,
            start_time DATETIME NOT NULL,
            end_time DATETIME,
            total_questions INT DEFAULT 0,
            last_activity DATETIME,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            INDEX idx_session_id (session_id),
            INDEX idx_user_id (user_id),
            INDEX idx_start_time (start_time)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """
        
        # Tabel untuk menyimpan analisis data
        create_analytics_table = """
        CREATE TABLE IF NOT EXISTS analytics_data (
            id INT AUTO_INCREMENT PRIMARY KEY,
            date DATE NOT NULL,
            total_questions INT DEFAULT 0,
            unique_users INT DEFAULT 0,
            intent_cuaca INT DEFAULT 0,
            intent_gempa INT DEFAULT 0,
            intent_umum INT DEFAULT 0,
            top_location VARCHAR(100),
            avg_response_time DECIMAL(10,2),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            UNIQUE KEY unique_date (date),
            INDEX idx_date (date)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """
        
        # Tabel untuk menyimpan API usage
        create_api_usage_table = """
        CREATE TABLE IF NOT EXISTS api_usage (
            id INT AUTO_INCREMENT PRIMARY KEY,
            api_key VARCHAR(200) NOT NULL,
            request_count INT DEFAULT 0,
            last_used DATETIME,
            total_tokens INT DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            INDEX idx_api_key (api_key),
            INDEX idx_last_used (last_used)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """
        
        cursor.execute(create_questions_table)
        cursor.execute(create_sessions_table)
        cursor.execute(create_analytics_table)
        cursor.execute(create_api_usage_table)
        
        connection.commit()
        cursor.close()
        connection.close()
        
        print("[OK] All tables created successfully")
        return True
        
    except mysql.connector.Error as e:
        print(f"[ERROR] Error creating tables: {e}")
        return False

def migrate_existing_data():
    """Migrate data dari file pertanyaan.txt ke database"""
    config = load_database_config()
    pertanyaan_file = os.path.join(os.path.dirname(__file__), 'pertanyaan.txt')
    
    if not os.path.exists(pertanyaan_file):
        print("[INFO] No existing pertanyaan.txt file found, skipping migration")
        return True
    
    try:
        connection = mysql.connector.connect(**config)
        cursor = connection.cursor()
        
        migrated_count = 0
        
        with open(pertanyaan_file, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line:
                    # Parse format: [timestamp] user_id | session_id | question
                    import re
                    match = re.match(r'\[(.*?)\] (.*?) \| (.*?) \| (.*)', line)
                    if match:
                        timestamp_str, user_id, session_id, question = match.groups()
                        try:
                            timestamp = datetime.fromisoformat(timestamp_str)
                            
                            # Insert ke database
                            insert_query = """
                            INSERT INTO user_questions (timestamp, user_id, session_id, question)
                            VALUES (%s, %s, %s, %s)
                            """
                            cursor.execute(insert_query, (timestamp, user_id, session_id, question))
                            migrated_count += 1
                            
                        except ValueError:
                            continue
        
        connection.commit()
        cursor.close()
        connection.close()
        
        print(f"[OK] Migrated {migrated_count} records from pertanyaan.txt to database")
        return True
        
    except mysql.connector.Error as e:
        print(f"[ERROR] Error migrating data: {e}")
        return False

def test_connection():
    """Test koneksi ke database"""
    config = load_database_config()
    
    try:
        connection = mysql.connector.connect(**config)
        cursor = connection.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM user_questions")
        count = cursor.fetchone()[0]
        
        cursor.close()
        connection.close()
        
        print(f"[OK] Database connection successful! Found {count} records in user_questions table")
        return True
        
    except mysql.connector.Error as e:
        print(f"[ERROR] Database connection failed: {e}")
        return False

def main():
    """Main function untuk setup database"""
    print("BMKG Chatbot Database Setup")
    print("=" * 50)
    
    # Load config
    config = load_database_config()
    print(f"Database Config:")
    print(f"   Host: {config['host']}")
    print(f"   Port: {config['port']}")
    print(f"   User: {config['user']}")
    print(f"   Database: {config['database']}")
    print()
    
    # Step 1: Create database
    print("Step 1: Creating database...")
    if not create_database():
        print("[ERROR] Failed to create database. Please check your MySQL connection.")
        return False
    
    # Step 2: Create tables
    print("\nStep 2: Creating tables...")
    if not create_tables():
        print("[ERROR] Failed to create tables.")
        return False
    
    # Step 3: Migrate existing data
    print("\nStep 3: Migrating existing data...")
    migrate_existing_data()
    
    # Step 4: Test connection
    print("\nStep 4: Testing connection...")
    if not test_connection():
        print("[ERROR] Database setup failed.")
        return False
    
    print("\n[SUCCESS] Database setup completed successfully!")
    print("\nNext steps:")
    print("   1. Start your chatbot: python app.py")
    print("   2. Start admin dashboard: python admin/admin_app.py")
    print("   3. Check phpMyAdmin to view your data")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
