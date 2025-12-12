import mysql.connector
import logging
from datetime import datetime
import os
from typing import List, Dict, Optional

logger = logging.getLogger(__name__)

class DatabaseHandler:
    """Handler untuk koneksi dan operasi database MySQL"""
    
    def __init__(self):
        self.connection = None
        self.config = self._load_database_config()
        
    def _load_database_config(self):
        """Load konfigurasi database dari file atau environment"""
        return {
            'host': os.getenv('DB_HOST', 'localhost'),
            'port': int(os.getenv('DB_PORT', 3306)),
            'user': os.getenv('DB_USER', 'root'),
            'password': os.getenv('DB_PASSWORD', ''),
            'database': os.getenv('DB_NAME', 'bmkg_chatbot'),
            'charset': 'utf8mb4',
            'collation': 'utf8mb4_unicode_ci'
        }
    
    def connect(self):
        """Koneksi ke database MySQL"""
        try:
            self.connection = mysql.connector.connect(**self.config)
            logger.info("Database connection established successfully")
            return True
        except mysql.connector.Error as e:
            logger.error(f"Database connection failed: {e}")
            return False
    
    def disconnect(self):
        """Tutup koneksi database"""
        if self.connection and self.connection.is_connected():
            self.connection.close()
            logger.info("Database connection closed")
    
    def create_tables(self):
        """Buat tabel-tabel yang diperlukan"""
        try:
            cursor = self.connection.cursor()
            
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
            
            cursor.execute(create_questions_table)
            cursor.execute(create_sessions_table)
            cursor.execute(create_analytics_table)
            
            self.connection.commit()
            cursor.close()
            
            logger.info("Database tables created successfully")
            return True
            
        except mysql.connector.Error as e:
            logger.error(f"Error creating tables: {e}")
            return False
    
    def save_question(self, user_id: str, session_id: str, question: str, 
                     intent: str = None, location: str = None, response: str = None):
        """Simpan pertanyaan user ke database"""
        try:
            cursor = self.connection.cursor()
            
            # Insert pertanyaan
            insert_query = """
            INSERT INTO user_questions (timestamp, user_id, session_id, question, intent, location, response)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """
            
            timestamp = datetime.now()
            cursor.execute(insert_query, (
                timestamp, user_id, session_id, question, intent, location, response
            ))
            
            # Update session info
            self._update_session_info(session_id, user_id, timestamp)
            
            self.connection.commit()
            cursor.close()
            
            logger.info(f"Question saved to database: {user_id} | {question[:50]}...")
            return True
            
        except mysql.connector.Error as e:
            logger.error(f"Error saving question: {e}")
            return False
    
    def _update_session_info(self, session_id: str, user_id: str, timestamp: datetime):
        """Update informasi session user"""
        try:
            cursor = self.connection.cursor()
            
            # Check if session exists
            check_query = "SELECT id FROM user_sessions WHERE session_id = %s"
            cursor.execute(check_query, (session_id,))
            result = cursor.fetchone()
            
            if result:
                # Update existing session
                update_query = """
                UPDATE user_sessions 
                SET total_questions = total_questions + 1, 
                    last_activity = %s,
                    updated_at = CURRENT_TIMESTAMP
                WHERE session_id = %s
                """
                cursor.execute(update_query, (timestamp, session_id))
            else:
                # Create new session
                insert_query = """
                INSERT INTO user_sessions (session_id, user_id, start_time, last_activity, total_questions)
                VALUES (%s, %s, %s, %s, 1)
                """
                cursor.execute(insert_query, (session_id, user_id, timestamp, timestamp))
            
            cursor.close()
            
        except mysql.connector.Error as e:
            logger.error(f"Error updating session info: {e}")
    
    def get_questions(self, limit: int = None, start_date: datetime = None, 
                     end_date: datetime = None, intent: str = None) -> List[Dict]:
        """Ambil data pertanyaan dari database"""
        try:
            cursor = self.connection.cursor(dictionary=True)
            
            query = "SELECT * FROM user_questions WHERE 1=1"
            params = []
            
            if start_date:
                query += " AND timestamp >= %s"
                params.append(start_date)
            
            if end_date:
                query += " AND timestamp <= %s"
                params.append(end_date)
            
            if intent:
                query += " AND intent = %s"
                params.append(intent)
            
            query += " ORDER BY timestamp DESC"
            
            if limit:
                query += " LIMIT %s"
                params.append(limit)
            
            cursor.execute(query, params)
            results = cursor.fetchall()
            cursor.close()
            
            return results
            
        except mysql.connector.Error as e:
            logger.error(f"Error getting questions: {e}")
            return []
    
    def get_analytics_data(self, start_date: datetime = None, end_date: datetime = None) -> Dict:
        """Ambil data analisis dari database"""
        try:
            cursor = self.connection.cursor(dictionary=True)
            
            # Total questions
            total_query = "SELECT COUNT(*) as total FROM user_questions"
            if start_date and end_date:
                total_query += " WHERE timestamp BETWEEN %s AND %s"
                cursor.execute(total_query, (start_date, end_date))
            else:
                cursor.execute(total_query)
            total_questions = cursor.fetchone()['total']
            
            # Unique users
            unique_query = "SELECT COUNT(DISTINCT user_id) as unique_users FROM user_questions"
            if start_date and end_date:
                unique_query += " WHERE timestamp BETWEEN %s AND %s"
                cursor.execute(unique_query, (start_date, end_date))
            else:
                cursor.execute(unique_query)
            unique_users = cursor.fetchone()['unique_users']
            
            # Recent questions (24 hours)
            recent_query = """
            SELECT COUNT(*) as recent FROM user_questions 
            WHERE timestamp >= DATE_SUB(NOW(), INTERVAL 24 HOUR)
            """
            cursor.execute(recent_query)
            recent_questions = cursor.fetchone()['recent']
            
            # Intent analysis
            intent_query = """
            SELECT intent, COUNT(*) as count 
            FROM user_questions 
            WHERE intent IS NOT NULL
            """
            if start_date and end_date:
                intent_query += " AND timestamp BETWEEN %s AND %s"
                cursor.execute(intent_query, (start_date, end_date))
            else:
                cursor.execute(intent_query)
            intent_data = cursor.fetchall()
            
            # Location analysis
            location_query = """
            SELECT location, COUNT(*) as count 
            FROM user_questions 
            WHERE location IS NOT NULL AND location != ''
            """
            if start_date and end_date:
                location_query += " AND timestamp BETWEEN %s AND %s"
                cursor.execute(location_query, (start_date, end_date))
            else:
                cursor.execute(location_query)
            location_data = cursor.fetchall()
            
            cursor.close()
            
            return {
                'total_questions': total_questions,
                'unique_users': unique_users,
                'recent_questions': recent_questions,
                'intent_analysis': {item['intent']: item['count'] for item in intent_data},
                'location_analysis': {item['location']: item['count'] for item in location_data}
            }
            
        except mysql.connector.Error as e:
            logger.error(f"Error getting analytics data: {e}")
            return {}
    
    def clear_all_data(self):
        """Hapus semua data dari database"""
        try:
            cursor = self.connection.cursor()
            
            # Backup data sebelum hapus (optional)
            backup_query = """
            CREATE TABLE IF NOT EXISTS user_questions_backup AS 
            SELECT * FROM user_questions
            """
            cursor.execute(backup_query)
            
            # Hapus data
            cursor.execute("DELETE FROM user_questions")
            cursor.execute("DELETE FROM user_sessions")
            cursor.execute("DELETE FROM analytics_data")
            
            self.connection.commit()
            cursor.close()
            
            logger.warning("All data cleared from database")
            return True
            
        except mysql.connector.Error as e:
            logger.error(f"Error clearing data: {e}")
            return False

# Global instance
database_handler = DatabaseHandler()
