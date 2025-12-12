import random
import logging
# import re  # REMOVED - NO REGEX MATCHING!
import requests
import json

logger = logging.getLogger(__name__)

class GemmaAIHandler:
    """Handler untuk AI Gemma yang menggunakan Ollama API untuk semua response"""
    
    def __init__(self, chatbot):
        self.chatbot = chatbot
        self.conversation_history = {}
        
        # Konfigurasi Ollama
        self.OLLAMA_URL = "http://localhost:11434/api/generate"
        self.OLLAMA_MODEL = "gemma2:latest"
        self.OLLAMA_TIMEOUT = 15
        
    def handle_general_question(self, message, user_id):
        """Handle pertanyaan umum dengan AI Gemma via Ollama"""
        # Simpan history untuk context awareness
        if user_id not in self.conversation_history:
            self.conversation_history[user_id] = []
        self.conversation_history[user_id].append(message)
        
        # Gunakan Ollama API untuk generate response
        response = self.generate_ollama_response(message, user_id)
        
        return response
    
    def handle_casual_conversation(self, message, user_id):
        """Handle percakapan santai dengan AI Gemma via Ollama"""
        # Simpan history untuk context awareness
        if user_id not in self.conversation_history:
            self.conversation_history[user_id] = []
        self.conversation_history[user_id].append(message)
        
        # Gunakan Ollama API untuk generate response
        response = self.generate_ollama_response(message, user_id)
        
        return response
    
    def generate_ollama_response(self, message, user_id):
        """Generate response menggunakan Ollama API"""
        try:
            # Buat prompt yang sesuai
            prompt = self.create_prompt(message, user_id)
            
            # Kirim request ke Ollama
            payload = {
                "model": self.OLLAMA_MODEL,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0.8,
                    "top_p": 0.9,
                    "max_tokens": 800
                }
            }
            
            logger.info(f"Sending request to Ollama: {message}")
            
            response = requests.post(
                self.OLLAMA_URL,
                json=payload,
                timeout=self.OLLAMA_TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                ai_response = data.get('response', '').strip()
                
                # Format response dengan AI branding
                formatted_response = f"""🤖 **GEMMA AI RESPONSE:**

{ai_response}

**💡 Tips:**
• Saya bisa membantu dengan berbagai topik
• Gunakan perintah `/cuaca`, `/gempa`, `/edukasi` untuk info BMKG
• Atau ajukan pertanyaan umum lainnya!

**Saya siap membantu Anda!** ✨"""
                
                logger.info(f"Ollama response generated successfully")
                return formatted_response
                
            else:
                logger.error(f"Ollama API error: {response.status_code}")
                return self.get_fallback_response(message)
                
        except requests.exceptions.Timeout:
            logger.error("Ollama API timeout")
            return self.get_fallback_response(message)
        except Exception as e:
            logger.error(f"Error calling Ollama API: {e}")
            return self.get_fallback_response(message)
    
    def create_prompt(self, message, user_id):
        """Buat prompt yang sesuai untuk Ollama"""
        # Ambil history conversation untuk context
        history = self.conversation_history.get(user_id, [])
        recent_history = history[-5:] if len(history) > 5 else history
        
        # Buat context dari history
        context = ""
        if recent_history:
            context = "Berdasarkan percakapan sebelumnya:\n"
            for i, hist_msg in enumerate(recent_history[-3:], 1):
                context += f"User: {hist_msg}\n"
        
        # Buat prompt yang sesuai dengan konteks
        prompt = f"""Kamu adalah Gemma, AI assistant yang friendly dan helpful untuk BMKG (Badan Meteorologi, Klimatologi, dan Geofisika). Kamu bisa membantu dengan berbagai topik seperti:

- Cuaca dan prakiraan cuaca
- Data gempa bumi terkini
- Edukasi meteorologi dan geofisika
- Teknologi, pendidikan, kesehatan, bisnis, hiburan, dan transportasi
- Pertanyaan umum lainnya

Berikan jawaban yang natural, friendly, dan informatif. Gunakan bahasa Indonesia yang mudah dipahami. Jangan gunakan template yang kaku, tapi berikan jawaban yang dinamis dan natural.

{context}
User: {message}

Gemma: """
        
        return prompt
    
    def get_fallback_response(self, message):
        """Response fallback jika Ollama tidak tersedia"""
        return f"""🤖 **GEMMA AI RESPONSE:**

Maaf, untuk sementara AI Gemma sedang tidak tersedia. Tapi saya tetap bisa membantu Anda!

**Yang bisa saya bantu:**
• **Pertanyaan Umum** - Tentang berbagai topik
• **Teknologi** - AI, programming, internet
• **Edukasi** - Pembelajaran dan pengetahuan
• **Hiburan** - Film, musik, hobi
• **Kesehatan** - Tips hidup sehat
• **Bisnis** - Karir dan investasi
• **BMKG** - Cuaca, gempa, edukasi

**Atau gunakan perintah khusus:**
• `/cuaca` - Info cuaca
• `/gempa` - Data gempa
• `/edukasi` - Materi pembelajaran

**Silakan ajukan pertanyaan Anda!** 🚀"""
    
    def test_ollama_connection(self):
        """Test koneksi ke Ollama"""
        try:
            response = requests.get("http://localhost:11434/api/tags", timeout=5)
            if response.status_code == 200:
                return True
            return False
        except:
            return False 