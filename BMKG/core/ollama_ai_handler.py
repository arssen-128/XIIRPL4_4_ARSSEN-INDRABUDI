import random
import logging
import requests
import json

logger = logging.getLogger(__name__)

class OllamaAIHandler:
    """AI Handler yang menggunakan Ollama API untuk response yang benar-benar dinamis"""
    
    def __init__(self, chatbot):
        self.chatbot = chatbot
        self.conversation_history = {}
        
        # Konfigurasi Ollama
        self.OLLAMA_URL = "http://localhost:11434/api/generate"
        self.OLLAMA_MODEL = "gemma2:latest"
        self.OLLAMA_TIMEOUT = 15
    
    def handle_general_question(self, message, user_id):
        """Handle pertanyaan umum dengan Ollama AI"""
        return self.generate_ollama_response(message, user_id, "general")
    
    def handle_casual_conversation(self, message, user_id):
        """Handle percakapan santai dengan Ollama AI"""
        return self.generate_ollama_response(message, user_id, "casual")
    
    def generate_ollama_response(self, message, user_id, context):
        """Generate response menggunakan Ollama API"""
        try:
            # Simpan history
            if user_id not in self.conversation_history:
                self.conversation_history[user_id] = []
            self.conversation_history[user_id].append(message)
            
            # Buat prompt yang dinamis
            prompt = self.create_dynamic_prompt(message, user_id, context)
            
            payload = {
                "model": self.OLLAMA_MODEL,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0.9,  # Tinggi untuk variasi maksimal
                    "top_p": 0.9,
                    "max_tokens": 500
                }
            }
            
            logger.info(f"Sending request to Ollama for user {user_id}: {message}")
            
            response = requests.post(
                self.OLLAMA_URL,
                json=payload,
                timeout=self.OLLAMA_TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                ai_response = data.get('response', '').strip()
                
                # Format response yang menarik
                formatted_response = f"""🤖 **AI RESPONSE:**

{ai_response}

**💡 Tips:**
• Saya adalah AI assistant BMKG yang dinamis
• Setiap response berbeda dan unik
• Gunakan /cuaca, /gempa, /edukasi untuk info BMKG
• Atau ajukan pertanyaan umum lainnya!

**Saya siap membantu Anda!** ✨"""
                
                logger.info(f"Ollama response generated successfully for user {user_id}")
                return formatted_response
                
            else:
                logger.error(f"Ollama API error for user {user_id}: {response.status_code} - {response.text}")
                return self.get_fallback_response(message)
                
        except requests.exceptions.Timeout:
            logger.error(f"Ollama API timeout for user {user_id}")
            return self.get_fallback_response(message)
        except Exception as e:
            logger.error(f"Error calling Ollama API for user {user_id}: {e}")
            return self.get_fallback_response(message)
    
    def create_dynamic_prompt(self, message, user_id, context):
        """Buat prompt yang dinamis untuk Ollama"""
        history = self.conversation_history.get(user_id, [])
        recent_history = history[-3:] if len(history) > 3 else history
        
        # Buat context yang dinamis
        context_parts = []
        
        # Tambahkan personality yang dinamis
        personalities = [
            "Kamu adalah AI assistant BMKG yang sangat friendly dan enthusiastic. Kamu selalu excited untuk membantu dan memberikan jawaban yang informatif.",
            "Kamu adalah AI assistant BMKG yang passionate tentang meteorologi dan geofisika. Kamu suka menjelaskan hal-hal dengan cara yang mudah dipahami.",
            "Kamu adalah AI assistant BMKG yang creative dan innovative. Kamu selalu mencari cara baru untuk membantu user.",
            "Kamu adalah AI assistant BMKG yang wise dan knowledgeable. Kamu memberikan insight yang mendalam dan bermanfaat."
        ]
        
        personality = random.choice(personalities)
        context_parts.append(personality)
        
        # Tambahkan conversation history
        if recent_history:
            context_parts.append("Berdasarkan percakapan sebelumnya:")
            for i, hist_msg in enumerate(recent_history[-2:], 1):
                context_parts.append(f"User: {hist_msg}")
        
        # Tambahkan instruction yang dinamis
        instructions = [
            "Berikan jawaban yang natural, friendly, dan informatif. Gunakan bahasa Indonesia yang mudah dipahami.",
            "Jawab dengan cara yang engaging dan menarik. Berikan insight yang bermanfaat.",
            "Berikan response yang personal dan thoughtful. Tunjukkan bahwa kamu peduli dengan pertanyaan user.",
            "Jawab dengan enthusiasm dan positivity. Berikan informasi yang berguna dan actionable."
        ]
        
        instruction = random.choice(instructions)
        context_parts.append(instruction)
        
        # Gabungkan semua context
        full_context = "\n".join(context_parts)
        
        prompt = f"""{full_context}

User: {message}

AI Assistant: """
        
        return prompt
    
    def get_fallback_response(self, message):
        """Response fallback jika Ollama tidak tersedia"""
        fallback_responses = [
            f"Wah, pertanyaan yang menarik! 😊 Maaf, untuk sementara AI sedang tidak tersedia. Tapi saya tetap bisa membantu Anda dengan berbagai hal seputar BMKG!",
            f"Hmm, pertanyaan yang bagus! 🌟 Sepertinya AI sedang offline. Tapi jangan khawatir, saya masih bisa membantu dengan informasi cuaca, gempa, dan edukasi!",
            f"Menarik sekali pertanyaannya! ✨ AI sedang tidak tersedia saat ini, tapi saya tetap siap membantu dengan berbagai topik BMKG!",
            f"Ah, pertanyaan yang tepat! 🤔 AI sedang offline, tapi saya masih bisa memberikan informasi yang bermanfaat seputar meteorologi dan geofisika!"
        ]
        
        return random.choice(fallback_responses)
    
    def test_ollama_connection(self):
        """Test koneksi ke Ollama"""
        try:
            response = requests.get("http://localhost:11434/api/tags", timeout=5)
            if response.status_code == 200:
                return True
            return False
        except:
            return False 