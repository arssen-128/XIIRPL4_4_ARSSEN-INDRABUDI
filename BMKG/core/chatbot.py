import random
import logging

logger = logging.getLogger(__name__)

class BMKGAIChatbot:
    """BMKG AI Chatbot dengan sistem intent detection otomatis"""
    
    def __init__(self):
        self.user_state = {}
        self.conversation_history = {}
        self.current_session_id = None
        # Simpan lokasi (koordinat) terakhir dari frontend
        self._last_user_location = None
        # Limit conversation history untuk mencegah memory leak
        self.MAX_HISTORY_PER_USER = 50
        
    def process_message(self, user_message, user_id="default", user_location=None, session_id=None):
        """Proses pesan user dengan sistem intent detection otomatis"""
        try:
            # Simpan session id agar handler bisa melog dengan korelasi yang sama
            self.current_session_id = session_id
            # Simpan lokasi terakhir agar dapat dipakai handler downstream (tanpa keyword)
            self._last_user_location = user_location
            logger.info(f"User {user_id}: {user_message}")
            
            # Semua pesan langsung diproses dengan AI intent detection
            
            return self.handle_conversation(user_message, user_id, user_location)
            
        except Exception as e:
            logger.error(f"Error processing message: {e}")
            return self.get_error_response()
        finally:
            # Bersihkan session id setelah selesai
            self.current_session_id = None
    
    def handle_conversation(self, message, user_id, user_location=None):
        """Handle semua percakapan dengan sistem intent detection"""
        # Gunakan AI untuk semua percakapan dengan intent detection
        return self.handle_casual_conversation(message, user_id) 
    
    def handle_general_question(self, message, user_id):
        """Handle pertanyaan umum dengan AI"""
        # Method ini akan di-override oleh DeepSeekAIHandler
        pass
    
    def handle_casual_conversation(self, message, user_id):
        """Handle percakapan santai dengan AI"""
        # Method ini akan di-override oleh DeepSeekAIHandler
        pass
    
    def get_error_response(self):
        """Response error yang simple"""
        return "Maaf, terjadi kesalahan. Silakan coba lagi." 