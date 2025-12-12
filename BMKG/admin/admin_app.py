#!/usr/bin/env python3
"""
Admin Dashboard untuk BMKG AI Chatbot
Fitur: Login, Analisis Pertanyaan, Monitoring
"""

from flask import Flask, render_template, request, jsonify, session, redirect, url_for, send_file
from datetime import datetime, timedelta
import json
import os
import re
from collections import Counter, defaultdict
import pandas as pd
from io import BytesIO
import base64
import requests

# Setup logging
import logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Import API Config Manager
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.api_config_manager import api_config_manager
from core.database_handler import database_handler

# Import PDF Export Handler
from pdf_export_handler import pdf_export_handler

# Import Admin Credentials Manager
from admin_credentials_manager import admin_credentials_manager

# Inisialisasi Flask app dengan static folder
admin_app = Flask(__name__, 
                  static_folder='static',
                  static_url_path='/static',
                  template_folder='templates')
admin_app.secret_key = 'bmkg_admin_2024'

# Session configuration untuk persistence
admin_app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(days=7)  # Session 7 hari
admin_app.config['SESSION_COOKIE_SECURE'] = False  # Set True untuk HTTPS
admin_app.config['SESSION_COOKIE_HTTPONLY'] = True
admin_app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'

# Konfigurasi admin - sekarang menggunakan dynamic config
# ADMIN_USERNAME dan ADMIN_PASSWORD diambil dari admin_credentials_manager

# OpenRouter API configuration
OPENROUTER_API_KEY = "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"
OPENROUTER_API_URL = "https://openrouter.ai/api/v1"

class TokenManager:
    """Manager untuk monitoring token usage dan sisa token"""
    
    def __init__(self):
        self.api_key = OPENROUTER_API_KEY
        self.api_url = OPENROUTER_API_URL
    
    def get_token_info(self):
        """Mendapatkan informasi token dari OpenRouter API"""
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            # Get account info
            response = requests.get(f"{self.api_url}/auth/key", headers=headers, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                return {
                    'success': True,
                    'data': data
                }
            else:
                return {
                    'success': False,
                    'error': f"API Error: {response.status_code}",
                    'data': None
                }
                
        except requests.exceptions.RequestException as e:
            return {
                'success': False,
                'error': f"Request Error: {str(e)}",
                'data': None
            }
        except Exception as e:
            return {
                'success': False,
                'error': f"Unexpected Error: {str(e)}",
                'data': None
            }
    
    def get_usage_stats(self):
        """Mendapatkan statistik penggunaan token"""
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            # Get usage data (this might need to be adjusted based on OpenRouter API)
            response = requests.get(f"{self.api_url}/auth/usage", headers=headers, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                return {
                    'success': True,
                    'data': data
                }
            else:
                # Fallback: return basic info
                return {
                    'success': True,
                    'data': {
                        'usage': 'Data usage tidak tersedia',
                        'limit': 'Tidak terbatas',
                        'remaining': 'Tidak terbatas'
                    }
                }
                
        except Exception as e:
            return {
                'success': True,
                'data': {
                    'usage': 'Data usage tidak tersedia',
                    'limit': 'Tidak terbatas', 
                    'remaining': 'Tidak terbatas',
                    'note': f'Error: {str(e)}'
                }
            }

class QuestionAnalyzer:
    """Analisis pertanyaan dari database MySQL atau file fallback"""
    
    def __init__(self, pertanyaan_file="../pertanyaan.txt"):
        self.pertanyaan_file = pertanyaan_file
        self.data = []
        self.use_database = True
        self.load_data()
    
    def load_data(self):
        """Load data dari database MySQL atau file fallback"""
        try:
            # Clear data terlebih dahulu untuk mencegah duplikasi
            self.data = []
            
            # Coba load dari database dulu
            if self.use_database and database_handler.connect():
                try:
                    db_data = database_handler.get_questions(limit=10000)  # Load max 10k records
                    for item in db_data:
                        self.data.append({
                            'timestamp': item['timestamp'],
                            'user_id': item['user_id'],
                            'session_id': item['session_id'],
                            'question': item['question'],
                            'intent': item.get('intent'),
                            'location': item.get('location'),
                            'response': item.get('response')
                        })
                    database_handler.disconnect()
                    logger.info(f"Data loaded from database: {len(self.data)} records")
                    return
                except Exception as e:
                    logger.warning(f"Database load failed, falling back to file: {e}")
                    database_handler.disconnect()
                    self.use_database = False
            
            # Fallback ke file jika database tidak tersedia
            if not os.path.exists(self.pertanyaan_file):
                logger.warning(f"File {self.pertanyaan_file} tidak ditemukan")
                return
            
            with open(self.pertanyaan_file, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line:
                        # Parse format: [timestamp] user_id | session_id | question
                        match = re.match(r'\[(.*?)\] (.*?) \| (.*?) \| (.*)', line)
                        if match:
                            timestamp_str, user_id, session_id, question = match.groups()
                            try:
                                timestamp = datetime.fromisoformat(timestamp_str)
                                self.data.append({
                                    'timestamp': timestamp,
                                    'user_id': user_id,
                                    'session_id': session_id,
                                    'question': question,
                                    'intent': None,
                                    'location': None,
                                    'response': None
                                })
                            except ValueError:
                                continue
            
            logger.info(f"Data loaded from file: {len(self.data)} records")
        except Exception as e:
            logger.error(f"Error loading data: {e}")
    
    def get_top_questions(self, limit=3, data=None):
        """Top pertanyaan yang paling sering muncul - dibatasi 3 teratas"""
        data_to_use = data if data is not None else self.data
        if not data_to_use:
            return []
        
        question_counts = Counter([item['question'] for item in data_to_use])
        return question_counts.most_common(limit)
    
    def get_intent_analysis(self, data=None):
        """Analisis intent berdasarkan kata kunci"""
        data_to_use = data if data is not None else self.data
        if not data_to_use:
            return {}
        
        intent_keywords = {
            'cuaca': ['cuaca', 'hujan', 'suhu', 'angin', 'prakiraan', 'cerah', 'mendung'],
            'gempa': ['gempa', 'bumi', 'getaran', 'episentrum', 'magnitudo', 'kedalaman'],
            'umum': ['halo', 'hai', 'apa kabar', 'terima kasih', 'help', 'bantuan']
        }
        
        intent_counts = defaultdict(int)
        
        for item in data_to_use:
            question_lower = item['question'].lower()
            matched_intent = 'umum'  # default
            
            for intent, keywords in intent_keywords.items():
                if any(keyword in question_lower for keyword in keywords):
                    matched_intent = intent
                    break
            
            intent_counts[matched_intent] += 1
        
        total = sum(intent_counts.values())
        return {intent: (count, round(count/total*100, 1)) for intent, count in intent_counts.items()}
    
    def get_location_analysis(self, data=None):
        """Analisis lokasi yang paling sering ditanya"""
        data_to_use = data if data is not None else self.data
        if not data_to_use:
            return []
        
        location_keywords = [
            'jakarta', 'bandung', 'surabaya', 'medan', 'semarang', 'makassar',
            'bekasi', 'tangerang', 'depok', 'bogor', 'yogyakarta', 'malang',
            'bali', 'lombok', 'sumatra', 'jawa', 'kalimantan', 'sulawesi',
            'papua', 'aceh', 'riau', 'jambi', 'sumatera', 'banten'
        ]
        
        location_counts = defaultdict(int)
        
        for item in data_to_use:
            question_lower = item['question'].lower()
            for location in location_keywords:
                if location in question_lower:
                    location_counts[location.title()] += 1
        
        return Counter(location_counts).most_common(10)
    
    def get_quantity_analysis(self, data=None):
        """Analisis jumlah data yang sering diminta"""
        data_to_use = data if data is not None else self.data
        if not data_to_use:
            return []
        
        quantity_patterns = [
            r'(\d+)\s+data',
            r'(\d+)\s+gempa',
            r'(\d+)\s+cuaca',
            r'(\d+)\s+terakhir',
            r'(\d+)\s+hari'
        ]
        
        quantity_counts = defaultdict(int)
        
        for item in data_to_use:
            question = item['question']
            for pattern in quantity_patterns:
                matches = re.findall(pattern, question.lower())
                for match in matches:
                    quantity_counts[f"{match} data"] += 1
        
        return Counter(quantity_counts).most_common(10)
    
    def get_time_analysis(self, data=None):
        """Analisis tren waktu"""
        data_to_use = data if data is not None else self.data
        if not data_to_use:
            return {}
        
        # Analisis per jam
        hour_counts = defaultdict(int)
        day_counts = defaultdict(int)
        
        for item in data_to_use:
            hour = item['timestamp'].hour
            day = item['timestamp'].strftime('%A')
            
            hour_counts[hour] += 1
            day_counts[day] += 1
        
        return {
            'by_hour': dict(hour_counts),
            'by_day': dict(day_counts)
        }
    
    def get_unanswered_questions(self, data=None):
        """Pertanyaan yang mungkin tidak terjawab (berdasarkan pola)"""
        data_to_use = data if data is not None else self.data
        if not data_to_use:
            return []
        
        # Pola pertanyaan yang mungkin sulit dijawab
        difficult_patterns = [
            r'kenapa',
            r'mengapa',
            r'bagaimana cara',
            r'apa itu',
            r'definisi',
            r'penjelasan',
            r'lebih detail',
            r'lebih lengkap'
        ]
        
        difficult_questions = []
        
        for item in data_to_use:
            question = item['question'].lower()
            for pattern in difficult_patterns:
                if re.search(pattern, question):
                    difficult_questions.append({
                        'question': item['question'],
                        'timestamp': item['timestamp'],
                        'user_id': item['user_id']
                    })
                    break
        
        return difficult_questions[:20]  # Top 20

# Inisialisasi analyzer dan token manager
analyzer = QuestionAnalyzer()
token_manager = TokenManager()

# Context processor untuk inject version (cache busting)
@admin_app.context_processor
def inject_version():
    """Inject version untuk cache busting CSS/JS"""
    import time
    return dict(cache_version=int(time.time()))

# Routes
@admin_app.route('/')
def admin_login():
    """Halaman login admin"""
    if 'admin_logged_in' in session:
        return redirect(url_for('dashboard'))
    return render_template('admin_login.html')

@admin_app.route('/login', methods=['POST'])
def admin_login_post():
    """Proses login admin"""
    username = request.form.get('username')
    password = request.form.get('password')
    
    # Validate credentials menggunakan admin credentials manager
    if admin_credentials_manager.validate_credentials(username, password):
        session['admin_logged_in'] = True
        session.permanent = True  # Make session permanent
        logger.info(f"Admin login successful: {username}")
        return redirect(url_for('dashboard'))
    else:
        logger.warning(f"Admin login failed: {username}")
        return render_template('admin_login.html', error='Username atau password salah')

@admin_app.route('/logout')
def admin_logout():
    """Logout admin"""
    session.pop('admin_logged_in', None)
    return redirect(url_for('admin_login'))

@admin_app.route('/export-pdf')
def export_pdf_page():
    """Halaman Export PDF"""
    if 'admin_logged_in' not in session:
        return redirect(url_for('admin_login'))
    return render_template('export_pdf.html')

@admin_app.route('/recent-data')
def recent_data_page():
    """Halaman Data Terbaru"""
    if 'admin_logged_in' not in session:
        return redirect(url_for('admin_login'))
    return render_template('recent_data.html')

@admin_app.route('/change-password')
def change_password_page():
    """Halaman Ganti Password"""
    if 'admin_logged_in' not in session:
        return redirect(url_for('admin_login'))
    return render_template('change_password.html')

@admin_app.route('/change-username')
def change_username_page():
    """Halaman Ganti Username"""
    if 'admin_logged_in' not in session:
        return redirect(url_for('admin_login'))
    return render_template('change_username.html')

@admin_app.route('/clear-data')
def clear_data_page():
    """Halaman Clear Data"""
    if 'admin_logged_in' not in session:
        return redirect(url_for('admin_login'))
    return render_template('clear_data.html')

@admin_app.route('/dashboard')
def dashboard():
    """Dashboard utama admin"""
    if 'admin_logged_in' not in session:
        return redirect(url_for('admin_login'))
    
    # Refresh data
    analyzer.load_data()
    
    # Analisis data
    top_questions = analyzer.get_top_questions(3)  # Hanya 3 teratas
    intent_analysis = analyzer.get_intent_analysis()
    location_analysis = analyzer.get_location_analysis()
    quantity_analysis = analyzer.get_quantity_analysis()
    time_analysis = analyzer.get_time_analysis()
    # unanswered_questions = analyzer.get_unanswered_questions()  # Dihapus sesuai permintaan
    
    # Token information
    token_info = token_manager.get_token_info()
    usage_stats = token_manager.get_usage_stats()
    
    # Statistik umum
    total_questions = len(analyzer.data)
    unique_users = len(set(item['user_id'] for item in analyzer.data))
    
    # Data terbaru (24 jam terakhir)
    recent_cutoff = datetime.now() - timedelta(hours=24)
    recent_questions = [item for item in analyzer.data if item['timestamp'] > recent_cutoff]
    
    return render_template('admin_dashboard.html',
                         total_questions=total_questions,
                         unique_users=unique_users,
                         recent_questions=len(recent_questions),
                         top_questions=top_questions,
                         intent_analysis=intent_analysis,
                         location_analysis=location_analysis,
                         quantity_analysis=quantity_analysis,
                         time_analysis=time_analysis,
                         # unanswered_questions=unanswered_questions,  # Dihapus sesuai permintaan
                         token_info=token_info,
                         usage_stats=usage_stats)

@admin_app.route('/api/latest-date')
def api_latest_date():
    """API untuk mendapatkan tanggal terbaru dari data"""
    if 'admin_logged_in' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    try:
        # Refresh data
        analyzer.load_data()
        
        if not analyzer.data:
            return jsonify({'latest_date': None, 'message': 'No data available'})
        
        # Cari tanggal terbaru
        latest_timestamp = max(item['timestamp'] for item in analyzer.data)
        latest_date = latest_timestamp.strftime('%Y-%m-%d')
        
        return jsonify({
            'latest_date': latest_date,
            'latest_timestamp': latest_timestamp.isoformat()
        })
    except Exception as e:
        logger.error(f"Error getting latest date: {e}")
        return jsonify({'error': str(e)}), 500

@admin_app.route('/api/data')
def api_data():
    """API untuk mendapatkan data chart"""
    if 'admin_logged_in' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    # Refresh data
    analyzer.load_data()
    
    # Analisis data
    intent_analysis = analyzer.get_intent_analysis()
    location_analysis = analyzer.get_location_analysis()
    time_analysis = analyzer.get_time_analysis()
    
    return jsonify({
        'intent_analysis': intent_analysis,
        'location_analysis': location_analysis,
        'time_analysis': time_analysis
    })

@admin_app.route('/api/refresh')
def api_refresh():
    """API untuk refresh data"""
    if 'admin_logged_in' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    analyzer.load_data()
    return jsonify({'status': 'success', 'total_questions': len(analyzer.data)})

@admin_app.route('/api/token-info')
def api_token_info():
    """API untuk mendapatkan informasi token terbaru"""
    if 'admin_logged_in' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    token_info = token_manager.get_token_info()
    usage_stats = token_manager.get_usage_stats()
    
    return jsonify({
        'token_info': token_info,
        'usage_stats': usage_stats
    })


@admin_app.route('/api/export', methods=['POST'])
def api_export():
    """Export data ke PDF lengkap dengan filter"""
    if 'admin_logged_in' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    try:
        # Get filters from request
        filters = request.get_json() or {}
        
        # Refresh data
        analyzer.load_data()
        
        # Apply filters to data
        filtered_data = apply_filters(analyzer.data, filters)
        
        # Prepare data untuk PDF berdasarkan filter content
        export_data = {}
        
        if filters.get('content', ['summary']).__contains__('summary') or not filters.get('content'):
            export_data.update({
                'total_questions': len(filtered_data),
                'unique_users': len(set(item['user_id'] for item in filtered_data)),
                'recent_questions': len([item for item in filtered_data if item['timestamp'] > datetime.now() - timedelta(hours=24)])
            })
        
        if filters.get('content', ['topQuestions']).__contains__('topQuestions') or not filters.get('content'):
            export_data['top_questions'] = analyzer.get_top_questions(3, filtered_data)
        
        if filters.get('content', ['intentAnalysis']).__contains__('intentAnalysis') or not filters.get('content'):
            export_data['intent_analysis'] = analyzer.get_intent_analysis(filtered_data)
        
        if filters.get('content', ['locationAnalysis']).__contains__('locationAnalysis') or not filters.get('content'):
            export_data['location_analysis'] = analyzer.get_location_analysis(filtered_data)
        
        if filters.get('content', ['timeAnalysis']).__contains__('timeAnalysis') or not filters.get('content'):
            export_data['time_analysis'] = analyzer.get_time_analysis(filtered_data)
        
        if filters.get('content', ['rawData']).__contains__('rawData') or not filters.get('content'):
            export_data['raw_data'] = filtered_data[:50]  # Limit to 50 records
        
        # Generate PDF filename
        pdf_filename = f"bmkg_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        pdf_path = os.path.join('admin', 'exports', pdf_filename)
        os.makedirs(os.path.dirname(pdf_path), exist_ok=True)
        
        # Generate PDF with date range info
        date_range_info = {
            'startDate': filters.get('startDate'),
            'endDate': filters.get('endDate')
        }
        success = pdf_export_handler.generate_pdf(export_data, pdf_path, date_range_info)
        
        if success and os.path.exists(pdf_path):
            # Langsung return file untuk download
            return send_file(
                pdf_path, 
                as_attachment=True, 
                download_name=pdf_filename,
                mimetype='application/pdf'
            )
        else:
            return jsonify({'error': 'Gagal membuat PDF report'}), 500
            
    except Exception as e:
        logger.error(f"Error exporting PDF: {e}")
        return jsonify({'error': f'Error: {str(e)}'}), 500

def apply_filters(data, filters):
    """Apply filters to data"""
    filtered_data = data.copy()
    
    # Date range filter
    if filters.get('startDate'):
        start_date_str = filters['startDate']
        # Ensure format is correct (YYYY-MM-DD)
        if 'T' not in start_date_str:
            start_date = datetime.fromisoformat(start_date_str + 'T00:00:00')
        else:
            start_date = datetime.fromisoformat(start_date_str)
        # Filter: timestamp >= start_date (include start date)
        filtered_data = [item for item in filtered_data if item['timestamp'].date() >= start_date.date()]
    
    if filters.get('endDate'):
        end_date_str = filters['endDate']
        # Ensure format is correct (YYYY-MM-DD)
        if 'T' not in end_date_str:
            end_date = datetime.fromisoformat(end_date_str + 'T23:59:59')
        else:
            end_date = datetime.fromisoformat(end_date_str)
        # Filter: timestamp <= end_date (include end date)
        filtered_data = [item for item in filtered_data if item['timestamp'].date() <= end_date.date()]
    
    # Intent filter
    if filters.get('intents'):
        intent_keywords = {
            'cuaca': ['cuaca', 'hujan', 'panas', 'dingin', 'angin', 'prakiraan', 'suhu'],
            'gempa': ['gempa', 'guncangan', 'magnitudo', 'episentrum', 'hiposentrum'],
            'umum': ['bmkg', 'tentang', 'apa', 'bagaimana', 'hai', 'halo']
        }
        
        def classify_intent(question):
            question_lower = question.lower()
            for intent, keywords in intent_keywords.items():
                if any(keyword in question_lower for keyword in keywords):
                    return intent
            return 'umum'
        
        filtered_data = [item for item in filtered_data if classify_intent(item['question']) in filters['intents']]
    
    # Location filter
    if filters.get('location') and filters['location'] != 'all':
        location_keywords = {
            'jakarta': ['jakarta', 'dki'],
            'bandung': ['bandung'],
            'surabaya': ['surabaya'],
            'yogyakarta': ['yogyakarta', 'jogja'],
            'medan': ['medan'],
            'bali': ['bali', 'denpasar'],
            'semarang': ['semarang'],
            'bekasi': ['bekasi'],
            'malang': ['malang'],
            'papua': ['papua', 'jayapura']
        }
        
        location = filters['location'].lower()
        if location in location_keywords:
            keywords = location_keywords[location]
            filtered_data = [item for item in filtered_data if any(keyword in item['question'].lower() for keyword in keywords)]
    
    return filtered_data

@admin_app.route('/download/<filename>')
def download_file(filename):
    """Serve PDF files untuk download"""
    if 'admin_logged_in' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    try:
        file_path = os.path.join('admin', 'exports', filename)
        if os.path.exists(file_path):
            return send_file(file_path, as_attachment=True, download_name=filename)
        else:
            return jsonify({'error': 'File not found'}), 404
    except Exception as e:
        logger.error(f"Error serving file {filename}: {e}")
        return jsonify({'error': f'Error: {str(e)}'}), 500

# ===== API KEY MANAGEMENT ENDPOINTS =====

@admin_app.route('/api/api-keys')
def api_get_api_keys():
    """Dapatkan informasi API keys"""
    if 'admin_logged_in' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    try:
        config_info = api_config_manager.get_config_info()
        all_keys = api_config_manager.get_all_api_keys()
        
        # Format keys untuk display (hide sebagian)
        formatted_keys = []
        for i, key in enumerate(all_keys):
            formatted_keys.append({
                'index': i,
                'key_preview': key[:20] + "..." + key[-10:],
                'is_active': i == config_info['active_key_index'],
                'full_key': key  # Untuk testing
            })
        
        return jsonify({
            'status': 'success',
            'config_info': config_info,
            'keys': formatted_keys
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@admin_app.route('/api/api-keys/add', methods=['POST'])
def api_add_api_key():
    """Tambah API key baru"""
    if 'admin_logged_in' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    try:
        data = request.get_json()
        new_key = data.get('api_key', '').strip()
        
        if not new_key:
            return jsonify({'error': 'API key tidak boleh kosong'}), 400
        
        if not new_key.startswith('sk-or-v1-'):
            return jsonify({'error': 'Format API key tidak valid. Harus dimulai dengan sk-or-v1-'}), 400
        
        # Test API key terlebih dahulu
        test_result = api_config_manager.test_api_key(new_key)
        if not test_result['valid']:
            return jsonify({
                'error': f'API key tidak valid: {test_result["message"]}'
            }), 400
        
        # Tambahkan API key
        success = api_config_manager.add_api_key(new_key, updated_by="admin")
        
        if success:
            return jsonify({
                'status': 'success',
                'message': 'API key berhasil ditambahkan dan sudah ditest'
            })
        else:
            return jsonify({'error': 'Gagal menambahkan API key'}), 500
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@admin_app.route('/api/api-keys/remove', methods=['POST'])
def api_remove_api_key():
    """Hapus API key"""
    if 'admin_logged_in' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    try:
        data = request.get_json()
        key_to_remove = data.get('api_key', '').strip()
        
        if not key_to_remove:
            return jsonify({'error': 'API key tidak boleh kosong'}), 400
        
        # Hapus API key
        success = api_config_manager.remove_api_key(key_to_remove, updated_by="admin")
        
        if success:
            return jsonify({
                'status': 'success',
                'message': 'API key berhasil dihapus'
            })
        else:
            return jsonify({'error': 'Gagal menghapus API key atau tidak ada key yang cukup'}), 500
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@admin_app.route('/api/api-keys/set-active', methods=['POST'])
def api_set_active_key():
    """Set API key aktif"""
    if 'admin_logged_in' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    try:
        data = request.get_json()
        key_index = data.get('key_index')
        
        if key_index is None:
            return jsonify({'error': 'Key index tidak boleh kosong'}), 400
        
        # Set active key
        success = api_config_manager.set_active_key(key_index, updated_by="admin")
        
        if success:
            return jsonify({
                'status': 'success',
                'message': f'API key index {key_index} berhasil diaktifkan'
            })
        else:
            return jsonify({'error': 'Gagal mengaktifkan API key'}), 500
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@admin_app.route('/api/api-keys/test', methods=['POST'])
def api_test_api_key():
    """Test API key"""
    if 'admin_logged_in' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    try:
        data = request.get_json()
        api_key = data.get('api_key', '').strip()
        
        if not api_key:
            return jsonify({'error': 'API key tidak boleh kosong'}), 400
        
        # Test API key
        test_result = api_config_manager.test_api_key(api_key)
        
        return jsonify({
            'status': 'success',
            'test_result': test_result
        })
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@admin_app.route('/api/api-keys/reload', methods=['POST'])
def api_reload_api_keys():
    """Reload API keys dari config file"""
    if 'admin_logged_in' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    try:
        # Reload config
        api_config_manager.reload_config()
        
        return jsonify({
            'status': 'success',
            'message': 'API keys berhasil di-reload dari config file'
        })
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ===== ADMIN CREDENTIALS MANAGEMENT ENDPOINTS =====

@admin_app.route('/api/admin-info')
def api_get_admin_info():
    """Get admin information"""
    if 'admin_logged_in' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    try:
        admin_info = admin_credentials_manager.get_admin_info()
        if admin_info:
            return jsonify({
                'status': 'success',
                'admin_info': admin_info
            })
        else:
            return jsonify({'error': 'Failed to get admin info'}), 500
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@admin_app.route('/api/change-password', methods=['POST'])
def api_change_password():
    """Change admin password"""
    if 'admin_logged_in' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    try:
        data = request.get_json()
        old_password = data.get('old_password', '').strip()
        new_password = data.get('new_password', '').strip()
        
        if not old_password or not new_password:
            return jsonify({'error': 'Password lama dan baru tidak boleh kosong'}), 400
        
        result = admin_credentials_manager.change_password(old_password, new_password, updated_by="admin")
        
        if result['success']:
            return jsonify({
                'status': 'success',
                'message': result['message']
            })
        else:
            return jsonify({'error': result['message']}), 400
            
    except Exception as e:
        logger.error(f"Error changing password: {e}")
        return jsonify({'error': str(e)}), 500

@admin_app.route('/api/change-username', methods=['POST'])
def api_change_username():
    """Change admin username"""
    if 'admin_logged_in' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    try:
        data = request.get_json()
        current_password = data.get('current_password', '').strip()
        new_username = data.get('new_username', '').strip()
        
        if not current_password or not new_username:
            return jsonify({'error': 'Password saat ini dan username baru tidak boleh kosong'}), 400
        
        result = admin_credentials_manager.change_username(current_password, new_username, updated_by="admin")
        
        if result['success']:
            return jsonify({
                'status': 'success',
                'message': result['message']
            })
        else:
            return jsonify({'error': result['message']}), 400
            
    except Exception as e:
        logger.error(f"Error changing username: {e}")
        return jsonify({'error': str(e)}), 500

# ===== DATA MANAGEMENT ENDPOINTS =====

@admin_app.route('/api/data-info')
def api_get_data_info():
    """Get information about data source"""
    if 'admin_logged_in' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    try:
        pertanyaan_file = "../pertanyaan.txt"
        file_exists = os.path.exists(pertanyaan_file)
        
        info = {
            'file_exists': file_exists,
            'file_path': pertanyaan_file,
            'data_source': 'Real chatbot data (not dummy)',
            'description': 'Data berasal dari pertanyaan real user yang chat dengan BMKG chatbot'
        }
        
        if file_exists:
            with open(pertanyaan_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            info.update({
                'total_lines': len(lines),
                'file_size': os.path.getsize(pertanyaan_file),
                'last_modified': datetime.fromtimestamp(os.path.getmtime(pertanyaan_file)).isoformat()
            })
            
            if lines:
                # Parse last few lines to show recent data
                recent_questions = []
                for line in lines[-5:]:
                    line = line.strip()
                    if line:
                        match = re.match(r'\[(.*?)\] (.*?) \| (.*?) \| (.*)', line)
                        if match:
                            timestamp_str, user_id, session_id, question = match.groups()
                            recent_questions.append({
                                'timestamp': timestamp_str,
                                'user_id': user_id,
                                'question': question[:50] + "..." if len(question) > 50 else question
                            })
                
                info['recent_questions'] = recent_questions
        
        return jsonify({
            'status': 'success',
            'data_info': info
        })
        
    except Exception as e:
        logger.error(f"Error getting data info: {e}")
        return jsonify({'error': str(e)}), 500

@admin_app.route('/modals')
def modals():
    """Serve modals HTML"""
    return render_template('modals.html')

@admin_app.route('/api/verify-password', methods=['POST'])
def api_verify_password():
    """Verify admin password for sensitive operations"""
    if 'admin_logged_in' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    try:
        data = request.get_json()
        password = data.get('password', '')
        
        if not password:
            return jsonify({'error': 'Password tidak boleh kosong'}), 400
        
        # Verify password using admin credentials manager
        is_valid = admin_credentials_manager.verify_password(password)
        
        if is_valid:
            return jsonify({'status': 'success', 'message': 'Password valid'})
        else:
            return jsonify({'error': 'Password salah'}), 401
            
    except Exception as e:
        logger.error(f"Error verifying password: {e}")
        return jsonify({'error': str(e)}), 500

@admin_app.route('/api/clear-data', methods=['POST'])
def api_clear_data():
    """Clear all data from pertanyaan.txt (DANGEROUS!)"""
    if 'admin_logged_in' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    try:
        data = request.get_json()
        confirm = data.get('confirm', False)
        password = data.get('password', '')
        
        if not confirm:
            return jsonify({'error': 'Konfirmasi diperlukan untuk menghapus data'}), 400
        
        if not password:
            return jsonify({'error': 'Password diperlukan untuk menghapus data'}), 400
        
        # Verify password before clearing data
        is_valid = admin_credentials_manager.verify_password(password)
        if not is_valid:
            return jsonify({'error': 'Password salah. Verifikasi gagal.'}), 401
        
        pertanyaan_file = "../pertanyaan.txt"
        
        if os.path.exists(pertanyaan_file):
            # Backup file sebelum dihapus
            backup_file = f"../pertanyaan_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            os.rename(pertanyaan_file, backup_file)
            
            # Create empty file
            with open(pertanyaan_file, 'w', encoding='utf-8') as f:
                f.write("")
            
            logger.warning(f"Data cleared by admin. Backup created: {backup_file}")
            
            return jsonify({
                'status': 'success',
                'message': f'Data berhasil dihapus. Backup tersimpan di: {backup_file}'
            })
        else:
            return jsonify({'error': 'File pertanyaan.txt tidak ditemukan'}), 404
            
    except Exception as e:
        logger.error(f"Error clearing data: {e}")
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("Starting BMKG Admin Dashboard...")
    print("Features:")
    print("   - Login system")
    print("   - Question analysis")
    print("   - Intent tracking")
    print("   - Location popularity")
    print("   - Time trends")
    print("   - API Key Management")
    print("   - PDF Export")
    print("Access: http://localhost:5001")
    print("Login: admin / bmkg2024")
    print("=" * 50)
    
    admin_app.run(debug=False, host='0.0.0.0', port=5001)
