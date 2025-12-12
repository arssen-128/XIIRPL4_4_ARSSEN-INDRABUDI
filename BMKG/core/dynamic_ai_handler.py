import random
import logging
import requests
import json

logger = logging.getLogger(__name__)

class DynamicAIHandler:
    """AI Handler dinamis yang mengikuti flowchart - AI menentukan sendiri kapan butuh data"""
    
    def __init__(self, chatbot):
        self.chatbot = chatbot
        self.conversation_history = {}
        
        # Konfigurasi DeepSeek via OpenRouter
        self.OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
        self.DEEPSEEK_MODEL = "deepseek/deepseek-chat"
        self.API_KEY = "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"
        self.TIMEOUT = 30
        
        # Import handlers
        from core.location_handler import LocationHandler
        from core.weather_handler import WeatherHandler
        from core.earthquake_handler import EarthquakeHandler
        
        self.location_handler = LocationHandler()
        self.weather_handler = WeatherHandler()
        self.earthquake_handler = EarthquakeHandler()
    
    def process_message(self, message, user_id, user_location=None):
        """Proses pesan dengan AI yang menentukan sendiri kapan butuh data"""
        try:
            # Simpan history
            if user_id not in self.conversation_history:
                self.conversation_history[user_id] = []
            self.conversation_history[user_id].append(message)
            
            # AI menganalisis apakah butuh data lokasi atau data BMKG
            ai_analysis = self.analyze_ai_needs(message, user_id)
            
            # Jika AI butuh lokasi user
            if ai_analysis.get('needs_location'):
                logger.info(f"AI needs user location for user {user_id}")
                location_data = self.get_user_location(user_location)
                return self.generate_response_with_location(message, user_id, location_data)
            
            # Jika AI butuh data cuaca/gempa real-time
            elif ai_analysis.get('needs_bmkg_data'):
                logger.info(f"AI needs BMKG data for user {user_id}")
                bmkg_data = self.get_bmkg_data(ai_analysis.get('data_type', 'weather'))
                return self.generate_response_with_bmkg_data(message, user_id, bmkg_data)
            
            # Jika tidak butuh data khusus, gunakan AI saja
            else:
                logger.info(f"AI processing general conversation for user {user_id}")
                return self.generate_ai_response(message, user_id)
                
        except Exception as e:
            logger.error(f"Error in dynamic AI processing: {e}")
            return self.get_fallback_response(message)
    
    def analyze_ai_needs(self, message, user_id):
        """AI menganalisis apakah butuh data lokasi atau data BMKG"""
        try:
            # Buat prompt untuk analisis
            analysis_prompt = f"""
            Analisis pesan user berikut dan tentukan:
            1. Apakah AI butuh lokasi user? (true/false)
            2. Apakah AI butuh data cuaca/gempa real-time dari BMKG? (true/false)
            3. Jika butuh data BMKG, jenis data apa? (weather/earthquake/both)
            
            Pesan user: "{message}"
            
            Berikan jawaban dalam format JSON:
            {{
                "needs_location": true/false,
                "needs_bmkg_data": true/false,
                "data_type": "weather/earthquake/both",
                "reason": "alasan analisis"
            }}
            """
            
            # Gunakan DeepSeek untuk analisis
            response = self.call_deepseek_api(analysis_prompt, user_id, "analysis")
            
            if response:
                try:
                    # Coba parse JSON dari response
                    json_start = response.find('{')
                    json_end = response.rfind('}') + 1
                    if json_start != -1 and json_end != -1:
                        json_str = response[json_start:json_end]
                        analysis = json.loads(json_str)
                        return analysis
                except:
                    pass
            
            # Fallback: analisis sederhana berdasarkan kata kunci
            return self.simple_analysis(message)
            
        except Exception as e:
            logger.error(f"Error in AI analysis: {e}")
            return self.simple_analysis(message)
    
    def simple_analysis(self, message):
        """Analisis sederhana jika AI gagal - 100% AI-based, NO KEYWORDS!"""
        # Jika AI gagal, gunakan default yang aman
        # TIDAK ADA KEYWORD DETECTION!
        return {
            "needs_location": True,
            "needs_bmkg_data": True,
            "data_type": "both",
            "reason": "AI-based analysis only"
        }
    
    def get_user_location(self, user_location=None):
        """Dapatkan lokasi user"""
        try:
            if user_location:
                # Gunakan lokasi dari browser
                lat = user_location.get('lat')
                lng = user_location.get('lng')
                
                if lat and lng:
                    detailed_location = self.location_handler.get_detailed_location(lat, lng)
                    return {
                        'success': True,
                        'lat': lat,
                        'lng': lng,
                        'city': detailed_location.get('district', 'Unknown'),
                        'region': 'Jakarta',
                        'country': 'Indonesia',
                        'district': detailed_location.get('district', 'Unknown'),
                        'subdistrict': detailed_location.get('subdistrict', 'Unknown'),
                        'address': detailed_location.get('address', 'Unknown')
                    }
            
            # Fallback: deteksi otomatis
            return self.location_handler.detect_user_location()
            
        except Exception as e:
            logger.error(f"Error getting user location: {e}")
            return {'success': False, 'message': 'Tidak dapat mendeteksi lokasi'}
    
    def get_bmkg_data(self, data_type):
        """Dapatkan data dari BMKG"""
        try:
            data = {}
            
            if data_type in ['weather', 'both']:
                # Ambil data cuaca
                weather_data = self.weather_handler.get_current_weather()
                data['weather'] = weather_data
            
            if data_type in ['earthquake', 'both']:
                # Ambil data gempa
                earthquake_data = self.earthquake_handler.get_latest_earthquake()
                data['earthquake'] = earthquake_data
            
            return data
            
        except Exception as e:
            logger.error(f"Error getting BMKG data: {e}")
            return {}
    
    def generate_response_with_location(self, message, user_id, location_data):
        """Generate response dengan data lokasi"""
        try:
            # Buat prompt dengan data lokasi
            location_info = f"""
            Data lokasi user:
            - Kota: {location_data.get('city', 'Unknown')}
            - Kecamatan: {location_data.get('district', 'Unknown')}
            - Kelurahan: {location_data.get('subdistrict', 'Unknown')}
            - Koordinat: {location_data.get('lat', 'Unknown')}°S, {location_data.get('lng', 'Unknown')}°E
            """
            
            prompt = f"""
            User bertanya: "{message}"
            
            {location_info}
            
            Berikan jawaban yang informatif dan personal berdasarkan lokasi user. 
            Jika pertanyaan tentang cuaca, berikan informasi cuaca untuk lokasi tersebut.
            Gunakan bahasa Indonesia yang friendly dan natural.
            """
            
            return self.call_deepseek_api(prompt, user_id, "location")
            
        except Exception as e:
            logger.error(f"Error generating response with location: {e}")
            return self.get_fallback_response(message)
    
    def generate_response_with_bmkg_data(self, message, user_id, bmkg_data):
        """Generate response dengan data BMKG"""
        try:
            # Format data BMKG
            bmkg_info = ""
            
            if 'weather' in bmkg_data:
                weather = bmkg_data['weather']
                bmkg_info += f"""
                Data Cuaca BMKG:
                - Lokasi: {weather.get('location', 'Unknown')}
                - Suhu: {weather.get('temperature', 'Unknown')}
                - Kondisi: {weather.get('condition', 'Unknown')}
                - Kelembaban: {weather.get('humidity', 'Unknown')}
                - Angin: {weather.get('wind_speed', 'Unknown')} {weather.get('wind_direction', '')}
                """
            
            if 'earthquake' in bmkg_data:
                earthquake = bmkg_data['earthquake']
                bmkg_info += f"""
                Data Gempa Terbaru:
                - Lokasi: {earthquake.get('location', 'Unknown')}
                - Magnitudo: {earthquake.get('magnitude', 'Unknown')}
                - Kedalaman: {earthquake.get('depth', 'Unknown')}
                - Waktu: {earthquake.get('time', 'Unknown')}
                """
            
            prompt = f"""
            User bertanya: "{message}"
            
            {bmkg_info}
            
            Berikan jawaban yang informatif berdasarkan data BMKG terbaru.
            Jelaskan dengan bahasa yang mudah dipahami dan berikan insight yang bermanfaat.
            Gunakan bahasa Indonesia yang friendly dan natural.
            """
            
            return self.call_deepseek_api(prompt, user_id, "bmkg")
            
        except Exception as e:
            logger.error(f"Error generating response with BMKG data: {e}")
            return self.get_fallback_response(message)
    
    def generate_ai_response(self, message, user_id):
        """Generate response AI umum"""
        try:
            prompt = f"""
            User bertanya: "{message}"
            
            Kamu adalah AI assistant BMKG yang friendly dan knowledgeable.
            Berikan jawaban yang informatif, helpful, dan engaging dalam bahasa Indonesia.
            Jika user bertanya tentang cuaca, gempa, atau meteorologi, berikan informasi yang akurat.
            """
            
            return self.call_deepseek_api(prompt, user_id, "general")
            
        except Exception as e:
            logger.error(f"Error generating AI response: {e}")
            return self.get_fallback_response(message)
    
    def call_deepseek_api(self, prompt, user_id, context):
        """Panggil API DeepSeek"""
        try:
            messages = [
                {
                    "role": "system",
                    "content": "Kamu adalah AI assistant BMKG yang sangat helpful dan friendly. Berikan jawaban dalam bahasa Indonesia yang natural dan informatif."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ]
            
            payload = {
                "model": self.DEEPSEEK_MODEL,
                "messages": messages,
                "temperature": 0.8,
                "max_tokens": 600,
                "top_p": 0.9
            }
            
            headers = {
                "Authorization": f"Bearer {self.API_KEY}",
                "Content-Type": "application/json",
                "HTTP-Referer": "https://bmkg-chatbot.com",
                "X-Title": "BMKG AI Chatbot"
            }
            
            response = requests.post(
                self.OPENROUTER_URL,
                headers=headers,
                json=payload,
                timeout=self.TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                ai_response = data.get('choices', [{}])[0].get('message', {}).get('content', '').strip()
                
                # Format response yang bersih
                formatted_response = f"🤖 **AI Response:**\n\n{ai_response}"
                
                logger.info(f"DeepSeek response generated successfully for user {user_id} (context: {context})")
                return formatted_response
                
            else:
                logger.error(f"DeepSeek API error: {response.status_code} - {response.text}")
                return self.get_fallback_response(prompt)
                
        except requests.exceptions.Timeout:
            logger.error(f"DeepSeek API timeout")
            return self.get_fallback_response(prompt)
        except Exception as e:
            logger.error(f"Error calling DeepSeek API: {e}")
            return self.get_fallback_response(prompt)
    
    def get_fallback_response(self, message):
        """Response fallback jika AI tidak tersedia"""
        fallback_responses = [
            f"Wah, pertanyaan yang menarik! 😊 Maaf, untuk sementara AI sedang tidak tersedia. Tapi saya tetap bisa membantu Anda dengan berbagai hal seputar BMKG!",
            f"Hmm, pertanyaan yang bagus! 🌟 Sepertinya AI sedang offline. Tapi jangan khawatir, saya masih bisa membantu dengan informasi cuaca, gempa, dan edukasi!",
            f"Menarik sekali pertanyaannya! ✨ AI sedang tidak tersedia saat ini, tapi saya tetap siap membantu dengan berbagai topik BMKG!",
            f"Ah, pertanyaan yang tepat! 🤔 AI sedang offline, tapi saya masih bisa memberikan informasi yang bermanfaat seputar meteorologi dan geofisika!"
        ]
        
        return random.choice(fallback_responses) 