from flask import Flask, render_template, request, jsonify
from datetime import datetime
import logging
import requests
import json
import random
import re
from collections import defaultdict
import os

# Import modul-modul dari core
from core.chatbot import BMKGAIChatbot
from core.deepseek_ai_handler import DeepSeekAIHandler
from core.database_handler import database_handler

# Setup logging - aktifkan INFO dengan formatter yang jelas
logging.basicConfig(
	level=logging.INFO,
	format='[%(asctime)s] %(levelname)s %(name)s: %(message)s',
	datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)
 
# Logger terpisah untuk status agar format tepat sesuai kebutuhan user
log_dir = os.path.join(os.path.dirname(__file__), 'logs')
os.makedirs(log_dir, exist_ok=True)
status_log_path = os.path.join(log_dir, 'chat_status.log') 
status_handler = logging.FileHandler(status_log_path, encoding='utf-8')
status_handler.setLevel(logging.INFO)
status_formatter = logging.Formatter('%(message)s')
status_handler.setFormatter(status_formatter)
status_logger = logging.getLogger('status_logger')
status_logger.setLevel(logging.INFO)
status_logger.addHandler(status_handler)
status_logger.propagate = False

# Disable Werkzeug logs
werkzeug_logger = logging.getLogger('werkzeug')
werkzeug_logger.setLevel(logging.ERROR)

# Inisialisasi Flask app6
app = Flask(__name__)
app.secret_key = 'bmkg_ai_chatbot_2024'

# Aktifkan Flask logs
app.logger.disabled = False

# Inisialisasi chatbot dan DeepSeek AI handler
bmkg_ai_bot = BMKGAIChatbot()
deepseek_ai_handler = DeepSeekAIHandler(bmkg_ai_bot)

# Extend chatbot dengan DeepSeek AI dengan sistem intent detection
def extend_chatbot():
    """Extend chatbot dengan DeepSeek AI dan sistem intent detection"""
    # Semua response akan menggunakan DeepSeek AI dengan intent detection
    bmkg_ai_bot.handle_general_question = deepseek_ai_handler.handle_general_question
    bmkg_ai_bot.handle_casual_conversation = deepseek_ai_handler.handle_casual_conversation
# Extend chatbot
extend_chatbot()

# Catatan: kita tidak memakai server-side queue untuk simplifikasi

# Test koneksi DeepSeek
def test_deepseek():
    """Test koneksi ke DeepSeek"""
    try:
        if deepseek_ai_handler.test_deepseek_connection():
            logger.info("DeepSeek connection successful")
            return True
        else:
            logger.warning("DeepSeek connection failed")
            return False
    except Exception as e:
        logger.warning(f"DeepSeek not available: {e}")
        return False

# Test DeepSeek saat startup
deepseek_available = test_deepseek()

# Routes
@app.route('/')
def index():
    """Halaman utama"""
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    """Endpoint untuk chat dengan sistem intent detection otomatis dan disambiguation support"""
    try:
        data = request.get_json()
        user_message = data.get('message', '').strip()
        user_id = data.get('user_id', 'default')
        user_location = data.get('location', None)  # Data lokasi dari browser
        session_data = data.get('session_data', None)  # Data session untuk disambiguation
        session_id = f"{datetime.utcnow().strftime('%Y%m%d%H%M%S%f')}-{user_id}"
        
        # ===== Single-flight guard per user dengan flag in-memory =====
        # Catatan: ini mencegah proses ganda per user secara server-side (misal multi-tab)
        if 'user_processing' not in app.config:
            app.config['user_processing'] = defaultdict(bool)
        user_processing = app.config['user_processing']
        set_processing_flag = False
        
        if not user_message:
            return jsonify({'response': 'Silakan ketik pesan Anda!'})
        
        # Log input user
        try:
            logger.info(f"[{datetime.now().isoformat()}] USER_INPUT: {user_message}")
            status_logger.info(f"[{datetime.now().isoformat()}] USER_INPUT: {user_message}")
        except Exception:
            pass

        # Data akan disimpan setelah response dihasilkan
        
        # Jika masih ada proses berjalan untuk user ini, tolak sementara (dan log ignored)
        if user_processing[user_id]:
            try:
                logger.info(f"[{datetime.now().isoformat()}] STATUS: ignored")
                status_logger.info(f"[{datetime.now().isoformat()}] STATUS: ignored")
            except Exception:
                pass
            # Abaikan request berikutnya dan kembalikan status tanpa konten
            return jsonify({
                'response': '',
                'status': 'ignored',
                'isProcessing': True,
                'session_id': session_id
            })
        
        # Proses pesan dengan sistem intent detection otomatis
        logger.info(f"Sesi {session_id} | Menerima pertanyaan dari user {user_id}: {user_message}")
        # Set status processing
        user_processing[user_id] = True
        set_processing_flag = True
        try:
            logger.info(f"[{datetime.now().isoformat()}] STATUS: processing")
            status_logger.info(f"[{datetime.now().isoformat()}] STATUS: processing")
        except Exception:
            pass
        # Simpan GPS data ke chatbot untuk digunakan oleh AI handler
        if user_location and isinstance(user_location, dict):
            bmkg_ai_bot._last_user_location = user_location
            logger.info(f"GPS data saved: {user_location.get('latitude')}, {user_location.get('longitude')}")
        
        # Pass GPS real dari frontend ke backend dengan session_data untuk disambiguation
        if session_data:
            # This is a disambiguation response
            response = deepseek_ai_handler.process_with_multi_stage(user_message, user_id, "weather", session_data)
        else:
            # Normal message processing
            response = bmkg_ai_bot.process_message(user_message, user_id, user_location, session_id=session_id)
        
        # Check if response is disambiguation required
        if isinstance(response, dict) and response.get('type') == 'disambiguation_required':
            disambiguation_data = response.get('disambiguation_data')
            if disambiguation_data:
                try:
                    logger.info(f"Sesi {session_id} | Disambiguation required for user {user_id}")
                    status_logger.info(f"[{datetime.now().isoformat()}] STATUS: disambiguation_required")
                except Exception:
                    pass
                
                return jsonify({
                    'response': disambiguation_data['message'],
                    'session_id': session_id,
                    'status': 'disambiguation_required',
                    'isProcessing': False,
                    'disambiguation_data': disambiguation_data,
                    'requires_user_selection': True
                })
        
        try:
            trimmed = (response[:300] + '...') if isinstance(response, str) and len(response) > 300 else response
            logger.info(f"Sesi {session_id} | Jawaban siap dikirim ke user {user_id}: {trimmed}")
        except Exception:
            # Jangan ganggu alur jika trimming gagal
            pass
        
        
        try:
            logger.info(f"[{datetime.now().isoformat()}] STATUS: finished")
            status_logger.info(f"[{datetime.now().isoformat()}] STATUS: finished")
        except Exception:
            pass
        
        # Simpan pertanyaan dan response ke database MySQL (SETELAH response dihasilkan)
        try:
            if database_handler.connect():
                # Extract intent dari pertanyaan
                intent = None
                if any(word in user_message.lower() for word in ['cuaca', 'hujan', 'suhu', 'cerah', 'panas', 'dingin', 'angin']):
                    intent = 'cuaca'
                elif any(word in user_message.lower() for word in ['gempa', 'bumi', 'seismik', 'getaran']):
                    intent = 'gempa'
                else:
                    intent = 'umum'
                
                # Extract location dari response atau user_location
                location = None
                if user_location and isinstance(user_location, dict):
                    location = user_location.get('address', None)
                elif isinstance(response, str):
                    # Coba extract location dari response
                    import re
                    location_match = re.search(r'(?:di|di|di|di)\s+([A-Za-z\s]+?)(?:\s|,|\.|$)', response)
                    if location_match:
                        location = location_match.group(1).strip()
                
                # Simpan ke database dengan data lengkap
                database_handler.save_question(
                    user_id=user_id,
                    session_id=session_id,
                    question=user_message,
                    intent=intent,
                    location=location,
                    response=response if isinstance(response, str) else str(response)
                )
                database_handler.disconnect()
                logger.info(f"Question and response saved to database: {user_id} | Intent: {intent} | Location: {location}")
            else:
                # Fallback ke file jika database tidak tersedia
                pertanyaan_path = os.path.join(os.path.dirname(__file__), 'pertanyaan.txt')
                with open(pertanyaan_path, 'a', encoding='utf-8') as f:
                    f.write(f"[{datetime.utcnow().isoformat()}] {user_id} | {session_id} | {user_message}\n")
                logger.info(f"Question saved to file (database fallback): {user_id}")
        except Exception as e:
            logger.exception(f"Failed to save question and response: {e}")
            # Fallback ke file jika ada error
            try:
                pertanyaan_path = os.path.join(os.path.dirname(__file__), 'pertanyaan.txt')
                with open(pertanyaan_path, 'a', encoding='utf-8') as f:
                    f.write(f"[{datetime.utcnow().isoformat()}] {user_id} | {session_id} | {user_message}\n")
                logger.info(f"Question saved to file (error fallback): {user_id}")
            except Exception:
                logger.exception("Failed to write to pertanyaan.txt")
        
        return jsonify({'response': response, 'session_id': session_id, 'status': 'finished', 'isProcessing': False})
        
    except Exception as e:
        logger.error(f"Error in chat endpoint: {e}")
        return jsonify({'response': 'Maaf, terjadi kesalahan dalam memproses pertanyaan Anda.'})
    finally:
        # Reset flag processing untuk user terkait jika ada
        try:
            data = request.get_json(silent=True) or {}
            user_id = data.get('user_id', 'default')
            if 'user_processing' in app.config and set_processing_flag:
                app.config['user_processing'][user_id] = False
        except Exception:
            pass

@app.route('/health')
def health():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'timestamp': datetime.now().isoformat()})

@app.route('/api/reload-keys', methods=['POST'])
def reload_api_keys():
    """Reload API keys dari config file (untuk digunakan saat runtime)"""
    try:
        # Reload API keys di DeepSeek AI handler
        deepseek_ai_handler.reload_api_keys()
        
        logger.info("API keys reloaded successfully via endpoint")
        return jsonify({
            'status': 'success', 
            'message': 'API keys berhasil di-reload',
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        logger.error(f"Error reloading API keys: {e}")
        return jsonify({
            'status': 'error', 
            'message': f'Error reloading API keys: {str(e)}'
        }), 500

# CORS support
@app.after_request
def after_request(response):
    response.headers.add('Access-Control-Allow-Origin', '*')
    response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization')
    response.headers.add('Access-Control-Allow-Methods', 'GET,PUT,POST,DELETE,OPTIONS')
    try:
        logger.info(f"{request.remote_addr} {request.method} {request.path} -> {response.status}")
    except Exception:
        pass
    return response

if __name__ == '__main__':
    print("Starting BMKG AI Chatbot with Intent Detection...")
    print("Features:")
    print("   - Automatic intent detection")
    print("   - Real-time BMKG data integration")
    print("   - Natural language processing")
    print("   - No command system needed")
    print("   - Smart data fetching")
    print("Tips:")
    print("   - Buka browser ke http://localhost:5000")
    print("   - Tanyakan langsung: 'Bagaimana cuaca hari ini?'")
    print("   - Atau: 'Ada gempa terbaru?'")
    print("   - AI akan otomatis deteksi dan ambil data BMKG")
    print("   - Tekan Ctrl+C untuk menghentikan")
    print("=" * 50)
    
    app.run(debug=False, host='0.0.0.0', port=5000) 