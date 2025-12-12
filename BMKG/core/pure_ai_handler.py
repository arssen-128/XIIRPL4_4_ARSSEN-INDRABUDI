#!/usr/bin/env python3
"""Pure AI Handler - 100% AI-based, NO KEYWORDS AT ALL!"""

import random
import logging
import requests
import json
# import re  # REMOVED - NO REGEX MATCHING!
from datetime import datetime

logger = logging.getLogger(__name__)

class PureAIHandler:
    """AI Handler yang benar-benar murni tanpa keyword sama sekali"""
    
    def __init__(self, chatbot):
        self.chatbot = chatbot
        self.conversation_history = {}
        
        # Konfigurasi DeepSeek via OpenRouter
        self.OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
        self.DEEPSEEK_MODEL = "deepseek/deepseek-chat"
        self.API_KEY = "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"
        self.TIMEOUT = 30
        
        # Import handlers yang sudah diperbaiki
        try:
            from core.smart_location_handler import SmartLocationHandler
            self.smart_location_handler = SmartLocationHandler()
        except ImportError:
            logger.warning("SmartLocationHandler not available")
            self.smart_location_handler = None
        
        try:
            from core.fixed_bmkg_handler import FixedBMKGHandler
            self.fixed_bmkg_handler = FixedBMKGHandler()
        except ImportError:
            logger.warning("FixedBMKGHandler not available")
            self.fixed_bmkg_handler = None
        
        # Import Smart Multi-Line Handler
        try:
            from core.smart_multi_line_handler import SmartMultiLineHandler
            self.multi_line_handler = SmartMultiLineHandler()
        except ImportError:
            logger.warning("SmartMultiLineHandler not available")
            self.multi_line_handler = None
    
    def handle_general_question(self, message, user_id):
        """Handle pertanyaan umum dengan sistem multi-stage"""
        return self.process_with_multi_stage(message, user_id, "general")
    
    def handle_casual_conversation(self, message, user_id):
        """Handle percakapan santai dengan sistem multi-stage"""
        return self.process_with_multi_stage(message, user_id, "casual")
    
    def process_with_multi_stage(self, message, user_id, context):
        """Proses pesan dengan sistem multi-stage AI - 100% AI-based, NO KEYWORDS!"""
        try:
            # Preprocess multi-line input jika handler tersedia
            if self.multi_line_handler:
                logger.info(f"Processing multi-line input: {repr(message)}")
                multi_line_result = self.multi_line_handler.process_multi_line_input(message)
                
                if multi_line_result.get('success') and multi_line_result.get('has_multi_line'):
                    logger.info(f"Multi-line input detected: {multi_line_result.get('line_count')} lines")
                    logger.info(f"Primary intent: {multi_line_result.get('primary_intent')}")
                    
                    # Gunakan processed input untuk AI processing
                    processed_message = multi_line_result.get('processed_input', message)
                    context_info = multi_line_result.get('context_info', {})
                    
                    # Log multi-line context
                    logger.info(f"Multi-line context: {context_info}")
                    
                    # Simpan multi-line info untuk digunakan di stage berikutnya
                    self._current_multi_line_info = multi_line_result
                else:
                    processed_message = message
                    self._current_multi_line_info = None
            else:
                processed_message = message
                self._current_multi_line_info = None
            
            # Simpan history
            if user_id not in self.conversation_history:
                self.conversation_history[user_id] = []
            self.conversation_history[user_id].append(processed_message)
            
            # Stage 1: Intent Classification dengan AI
            logger.info(f"[Stage AI 1/5] Memahami maksud pertanyaan pengguna: '{processed_message}'")
            intent_result = self.stage1_intent_classification(processed_message, user_id)
            intent = intent_result.get('intent', 'General')
            confidence = intent_result.get('confidence', 0.5)
            reasoning = intent_result.get('reasoning', 'Tidak ada alasan')
            
            logger.info(f"[Selesai 1/5] Intent: {intent} | Confidence: {confidence} | Reasoning: {reasoning}")
            
            # Stage 2-5 berdasarkan intent
            if intent == "Cuaca":
                logger.info("[Stage AI 2/5] Ekstraksi entitas terkait cuaca (lokasi/waktu/parameter)…")
                return self.stage_weather_processing(processed_message, user_id)
            elif intent == "Gempa":
                logger.info("[Stage AI 2/5] Ekstraksi entitas terkait gempa (jenis/lokasi/waktu)…")
                return self.stage_earthquake_processing(processed_message, user_id)
            else:
                logger.info("[Stage AI 2/5] Menangani pertanyaan umum…")
                return self.stage_general_processing(processed_message, user_id)
            
        except Exception as e:
            logger.error(f"Error in multi-stage process: {e}")
            return self.get_fallback_response(message)
    
    def get_multi_line_summary(self, message: str) -> str:
        """Get summary untuk multi-line input"""
        try:
            if not hasattr(self, '_current_multi_line_info') or not self._current_multi_line_info:
                return message
            
            multi_line_info = self._current_multi_line_info
            line_count = multi_line_info.get('line_count', 1)
            
            if line_count <= 1:
                return message
            
            # Generate summary untuk multi-line input
            lines = multi_line_info.get('structured_lines', [])
            primary_intent = multi_line_info.get('primary_intent', 'general')
            
            summary_parts = []
            summary_parts.append(f"📝 **Multi-line Input ({line_count} baris)**")
            
            # Tambahkan baris-baris yang relevan
            for i, line_info in enumerate(lines[:3]):  # Ambil 3 baris pertama
                line_num = line_info.get('line_number', i+1)
                content = line_info.get('content', '')
                intent = line_info.get('intent_hint', 'general')
                
                summary_parts.append(f"**Baris {line_num}:** {content} [{intent}]")
            
            if len(lines) > 3:
                summary_parts.append(f"... dan {len(lines) - 3} baris lainnya")
            
            summary_parts.append(f"🎯 **Primary Intent:** {primary_intent}")
            summary_parts.append(f"📊 **Context:** {multi_line_info.get('context_info', {})}")
            
            summary = '\n'.join(summary_parts)
            logger.info(f"Generated multi-line summary: {summary}")
            
            return summary
            
        except Exception as e:
            logger.error(f"Error generating multi-line summary: {e}")
            return message
    
    def stage1_intent_classification(self, message, user_id):
        """Stage 1 - Intent Classification dengan AI - 100% AI-based, NO KEYWORDS!"""
        try:
            intent_prompt = f"""
            TUGAS: Analisis mendalam maksud pertanyaan user secara kontekstual dan semantik.
            
            KATEGORI INTENT:
            1. **Cuaca** → Semua pertanyaan terkait:
               - Prakiraan cuaca, kondisi cuaca saat ini
               - Suhu, kelembaban, tekanan udara, angin, awan
               - Hujan, kemarau, musim, iklim
               - Cuaca esok, minggu depan, musim
               - Perubahan cuaca, cuaca ekstrem
               - Pertanyaan tentang kondisi atmosfer
               - Pertanyaan tentang pola cuaca di lokasi tertentu
               - Pertanyaan tentang suhu optimal untuk fenomena cuaca
               - Pertanyaan tentang musim hujan/kemarau
               - Pertanyaan tentang cuaca berdasarkan lokasi geografis
            
            2. **Gempa** → Semua pertanyaan terkait:
               - Gempa terbaru, gempa hari ini
               - Gempa signifikan, magnitudo tinggi
               - Lokasi gempa, kedalaman, episentrum
               - Potensi tsunami, peringatan dini
               - Sejarah gempa, gempa historis
            
            3. **General** → Pertanyaan umum:
               - Informasi BMKG, fungsi, layanan
               - Edukasi meteorologi/geofisika
               - Pertanyaan non-cuaca/non-gempa
               - Percakapan santai, sapaan
            
            INSTRUKSI KHUSUS:
            - Analisis maksud tersirat dari pertanyaan
            - Pertimbangkan konteks lokasi geografis
            - Pertimbangkan referensi ke fenomena cuaca
            - Pertimbangkan pertanyaan tentang kondisi atmosfer
            - Pertimbangkan pertanyaan tentang pola cuaca
            - JANGAN hanya melihat kata kunci eksplisit
            
            CONTOH ANALISIS:
            - "di suhu berapa biasanya di bekasi hujan?" → Cuaca (pertanyaan tentang suhu optimal untuk hujan di lokasi tertentu)
            - "kapan musim hujan di Bandung?" → Cuaca (pertanyaan tentang pola cuaca musiman)
            - "gimana cuaca hari ini?" → Cuaca (pertanyaan eksplisit tentang cuaca)
            - "ada gempa terbaru?" → Gempa (pertanyaan eksplisit tentang gempa)
            - "apa itu BMKG?" → General (pertanyaan tentang institusi)
            
            ANALISIS: Pertimbangkan konteks, sinonim, dan maksud tersirat.
            
            OUTPUT JSON:
            {{
              "intent": "Cuaca" | "Gempa" | "General",
              "confidence": 0.xx,
              "reasoning": "Alasan klasifikasi"
            }}

            PERTANYAAN USER: "{message}"
            """
            
            payload = {
                "model": self.DEEPSEEK_MODEL,
                "messages": [
                    {
                        "role": "system",
                        "content": "Kamu adalah sistem AI canggih untuk deteksi intent yang sangat akurat. Tugasmu menganalisis maksud pertanyaan user secara kontekstual, semantik, dan mendalam. Kamu TIDAK BOLEH menggunakan keyword matching sederhana. Kamu HARUS memahami maksud tersirat, konteks geografis, dan referensi ke fenomena cuaca/atmosfer. Kamu HARUS menganalisis apakah pertanyaan terkait dengan kondisi cuaca, iklim, atau atmosfer meskipun tidak menggunakan kata 'cuaca' secara eksplisit. Jawab HANYA dengan JSON sesuai format yang diminta, tanpa penjelasan tambahan."
                    },
                    {
                        "role": "user",
                        "content": intent_prompt
                    }
                ],
                "temperature": 0.1,
                "max_tokens": 100
            }
            
            headers = {
                "Authorization": f"Bearer {self.API_KEY}",
                "Content-Type": "application/json"
            }
            
            response = requests.post(
                self.OPENROUTER_URL,
                headers=headers,
                json=payload,
                timeout=self.TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                content = data.get('choices', [{}])[0].get('message', {}).get('content', '').strip()
                
                try:
                    result = json.loads(content)
                    return result
                except:
                    # Fallback AI-based detection - TIDAK ADA KEYWORD!
                    return self.ai_fallback_intent_detection(message)
            else:
                return self.ai_fallback_intent_detection(message)
                
        except Exception as e:
            logger.error(f"Error in intent classification: {e}")
            return self.ai_fallback_intent_detection(message)
    
    def ai_fallback_intent_detection(self, message):
        """Fallback intent detection - 100% AI-based, NO KEYWORDS!"""
        # Jika AI gagal, gunakan AI sederhana untuk fallback
        try:
            # Analisis konteks sederhana dengan AI
            fallback_prompt = f"""
            Analisis cepat: "{message}" - Cuaca, Gempa, atau General?
            
            PERTIMBANGKAN:
            - Jika ada referensi ke lokasi + fenomena cuaca → Cuaca
            - Jika ada referensi ke suhu, hujan, angin, musim → Cuaca
            - Jika ada referensi ke gempa, tsunami → Gempa
            - Jika tidak ada referensi cuaca/gempa → General
            
            Jawab: Cuaca, Gempa, atau General
            """
            
            payload = {
                "model": self.DEEPSEEK_MODEL,
                "messages": [
                    {
                        "role": "system",
                        "content": "Kamu adalah sistem AI untuk deteksi intent cepat. Analisis maksud tersirat dari pertanyaan. Jika ada referensi ke lokasi + fenomena cuaca (hujan, suhu, musim), jawab Cuaca. Jika ada referensi gempa, jawab Gempa. Jika tidak ada referensi cuaca/gempa, jawab General. Jawab singkat: Cuaca, Gempa, atau General"
                    },
                    {
                        "role": "user",
                        "content": fallback_prompt
                    }
                ],
                "temperature": 0.1,
                "max_tokens": 10
            }
            
            headers = {
                "Authorization": f"Bearer {self.API_KEY}",
                "Content-Type": "application/json"
            }
            
            response = requests.post(
                self.OPENROUTER_URL,
                headers=headers,
                json=payload,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                content = data.get('choices', [{}])[0].get('message', {}).get('content', '').strip().lower()
                
                if 'cuaca' in content:
                    return {"intent": "Cuaca", "confidence": 0.6, "reasoning": "AI fallback detection"}
                elif 'gempa' in content:
                    return {"intent": "Gempa", "confidence": 0.6, "reasoning": "AI fallback detection"}
                else:
                    return {"intent": "General", "confidence": 0.6, "reasoning": "AI fallback detection"}
            else:
                return {"intent": "General", "confidence": 0.5, "reasoning": "AI fallback failed"}
                
        except Exception as e:
            logger.error(f"AI fallback intent detection failed: {e}")
            return {"intent": "General", "confidence": 0.5, "reasoning": "All AI methods failed"}
    
    def stage_weather_processing(self, message, user_id):
        """Stage 2-5: Weather Processing dengan sistem yang sudah diperbaiki"""
        try:
            # Simpan message untuk digunakan di stage 4
            self._current_message = message
            
            # Stage 2: Entity Extraction dengan AI
            logger.info(f"[Stage AI 2/5] Ekstraksi entitas cuaca dari: '{message}'")
            entities = self.stage2_weather_entity_extraction(message, user_id)
            confidence = entities.get('confidence', 'N/A')
            reasoning = entities.get('reasoning', 'N/A')
            logger.info(f"[Selesai 2/5] Entitas: Lokasi={entities.get('lokasi', 'N/A')} | Waktu={entities.get('waktu', 'N/A')} | Parameter={entities.get('parameter', 'N/A')} | Confidence={confidence} | Reasoning={reasoning}")
            
            # Stage 3: Location Normalization dengan Smart Location Handler
            logger.info(f"[Stage AI 3/5] Normalisasi lokasi: '{entities.get('lokasi', 'N/A')}' → kode wilayah BMKG")
            location_data = self.stage3_location_normalization(entities.get('lokasi', ''), user_id)
            logger.info(f"[Selesai 3/5] Lokasi: {location_data.get('nama_wilayah', 'N/A')} | Kode: {location_data.get('kode_wilayah', 'N/A')}")
            
            # Stage 4: API Request & Data Fetching dengan Fixed BMKG Handler
            logger.info(f"[Stage AI 4/5] Request data cuaca BMKG untuk: {location_data.get('nama_wilayah', 'N/A')}")
            weather_data = self.stage4_weather_api_request(location_data, entities, user_id)
            logger.info(f"[Selesai 4/5] Data cuaca: {'Berhasil' if weather_data else 'Gagal'}")
            
            # Stage 5: Output Formatting
            logger.info("[Stage AI 5/5] Menyusun jawaban akhir dengan data BMKG...")
            return self.stage5_weather_output_formatting(message, weather_data, entities, user_id)
            
        except Exception as e:
            logger.error(f"Error in weather processing: {e}")
            return self.get_weather_fallback_response(message)
    
    def stage2_weather_entity_extraction(self, message, user_id):
        """Stage 2 - Entity Extraction untuk Cuaca dengan AI Kontekstual - NO KEYWORDS!"""
        try:
            # Analisis konteks tambahan untuk membantu AI
            context_info = self._analyze_weather_context(message, user_id)
            logger.info(f"Weather context analysis: {context_info}")
            
            # Tambahkan konteks ke prompt
            enhanced_message = f"{message} [Konteks: {context_info}]"
            entity_prompt = f"""
            TUGAS: Ekstraksi mendalam entitas cuaca menggunakan AI kontekstual tanpa keyword matching.
            
            METODE ANALISIS:
            Kamu HARUS menganalisis maksud user secara semantik dan kontekstual, bukan mencari kata kunci.
            Pertimbangkan:
            - Konteks percakapan dan situasi
            - Sinonim dan ekspresi yang berbeda
            - Maksud tersirat dari pertanyaan
            - Referensi lokasi dan waktu yang implisit
            
            ENTITAS YANG DIEKSTRAK:
            1. **LOKASI** (Analisis Kontekstual):
               - Nama tempat eksplisit (Jakarta, Bandung, Surabaya, Bekasi)
               - Referensi relatif ("di sini", "sekitar", "dekat", "tempat saya")
               - Referensi implisit ("rumah", "kantor", "sekolah")
               - Koordinat geografis jika disebutkan
               - Default: "konteks_user" jika tidak ada konteks lokasi
            
            2. **WAKTU** (Analisis Temporal):
               - Waktu absolut: "hari ini", "besok", "minggu depan"
               - Waktu relatif: "nanti", "sebentar lagi", "kemarin"
               - Waktu kontekstual: "saat ini", "sekarang", "malam ini"
               - Periode: "pagi", "siang", "sore", "malam"
               - Musim: "musim hujan", "musim kemarau"
               - Default: "hari ini" jika tidak ada konteks waktu
            
            3. **PARAMETER CUACA** (Analisis Semantik):
               - Kondisi umum: "bagaimana cuaca", "seperti apa cuaca"
               - Parameter spesifik: "suhu", "hujan", "angin", "kelembaban"
               - Kualitas: "panas", "dingin", "cerah", "berawan"
               - Prakiraan: "akan hujan", "besok cerah", "minggu depan"
               - Default: "umum" jika tidak ada konteks parameter
            
            INSTRUKSI KHUSUS:
            - JANGAN gunakan keyword matching sederhana
            - Analisis maksud tersirat dari pertanyaan
            - Pertimbangkan konteks budaya dan bahasa Indonesia
            - Normalisasi nama lokasi secara cerdas
            - Konversi waktu relatif ke absolut
            - Gunakan pemahaman kontekstual untuk referensi lokasi
            
            CONTOH ANALISIS:
            - "Gimana cuaca?" → Lokasi: konteks_user, Waktu: hari ini, Parameter: umum
            - "Hujan nggak ya?" → Lokasi: konteks_user, Waktu: hari ini, Parameter: hujan
            - "Besok cerah nggak?" → Lokasi: konteks_user, Waktu: besok, Parameter: cerah
            - "Di sini panas banget" → Lokasi: konteks_user, Waktu: hari ini, Parameter: suhu panas
            - "Cuaca di Bekasi gimana?" → Lokasi: Bekasi, Waktu: hari ini, Parameter: umum
            
            OUTPUT JSON:
            {{
              "lokasi": "Nama lokasi yang dinormalisasi atau 'konteks_user'",
              "waktu": "Waktu yang spesifik dan absolut",
              "parameter": "Parameter cuaca yang diminta",
              "confidence": 0.xx,
              "reasoning": "Penjelasan analisis kontekstual yang dilakukan"
            }}

            PERTANYAAN USER: "{enhanced_message}"
            
            ANALISIS: Berdasarkan konteks dan maksud tersirat, ekstrak entitas dengan pemahaman semantik yang mendalam.
            """
            
            payload = {
                "model": self.DEEPSEEK_MODEL,
                "messages": [
                    {
                        "role": "system",
                        "content": "Kamu adalah sistem AI canggih untuk ekstraksi entitas cuaca yang menggunakan pemahaman semantik dan kontekstual tingkat tinggi. Kamu TIDAK BOLEH menggunakan keyword matching sederhana. Kamu HARUS menganalisis maksud tersirat, konteks budaya, dan referensi implisit. Kamu memiliki pemahaman mendalam tentang bahasa Indonesia, referensi lokasi relatif, konversi waktu, dan normalisasi nama tempat. Kamu HARUS memberikan reasoning yang jelas untuk setiap ekstraksi. Jawab HANYA dengan JSON sesuai format yang diminta, tanpa penjelasan tambahan."
                    },
                    {
                        "role": "user",
                        "content": entity_prompt
                    }
                ],
                "temperature": 0.1,
                "max_tokens": 150
            }
            
            headers = {
                "Authorization": f"Bearer {self.API_KEY}",
                "Content-Type": "application/json"
            }
            
            response = requests.post(
                self.OPENROUTER_URL,
                headers=headers,
                json=payload,
                timeout=self.TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                content = data.get('choices', [{}])[0].get('message', {}).get('content', '').strip()
                
                try:
                    result = json.loads(content)
                    # Validasi hasil ekstraksi
                    if not isinstance(result, dict):
                        logger.warning(f"Invalid entity extraction result type: {type(result)}")
                        return self.ai_fallback_weather_entity_extraction(message)
                    
                    # Pastikan field wajib ada
                    required_fields = ['lokasi', 'waktu', 'parameter']
                    missing_fields = [field for field in required_fields if field not in result]
                    if missing_fields:
                        logger.warning(f"Missing required fields in entity extraction: {missing_fields}")
                        return self.ai_fallback_weather_entity_extraction(message)
                    
                    # Tambahkan confidence dan reasoning jika tidak ada
                    if 'confidence' not in result:
                        result['confidence'] = 0.8
                    if 'reasoning' not in result:
                        result['reasoning'] = "Ekstraksi berhasil tanpa reasoning"
                    
                    logger.info(f"Entity extraction successful: {result}")
                    return result
                    
                except json.JSONDecodeError as e:
                    logger.error(f"JSON decode error in entity extraction: {e}")
                    return self.ai_fallback_weather_entity_extraction(message)
                except Exception as e:
                    logger.error(f"Unexpected error in entity extraction: {e}")
                    return self.ai_fallback_weather_entity_extraction(message)
            else:
                return self.ai_fallback_weather_entity_extraction(message)
                
        except Exception as e:
            logger.error(f"Error in weather entity extraction: {e}")
            return self.ai_fallback_weather_entity_extraction(message)
    
    def ai_fallback_weather_entity_extraction(self, message):
        """Fallback entity extraction - 100% AI-based, NO KEYWORDS!"""
        # Jika AI gagal, gunakan AI sederhana untuk fallback
        try:
            fallback_prompt = f"""
            Ekstraksi cepat entitas cuaca dari: "{message}"
            Output JSON: {{"lokasi": "lokasi", "waktu": "waktu", "parameter": "parameter"}}
            """
            
            payload = {
                "model": self.DEEPSEEK_MODEL,
                "messages": [
                    {
                        "role": "system",
                        "content": "Jawab dengan JSON singkat untuk ekstraksi entitas cuaca"
                    },
                    {
                        "role": "user",
                        "content": fallback_prompt
                    }
                ],
                "temperature": 0.1,
                "max_tokens": 50
            }
            
            headers = {
                "Authorization": f"Bearer {self.API_KEY}",
                "Content-Type": "application/json"
            }
            
            response = requests.post(
                self.OPENROUTER_URL,
                headers=headers,
                json=payload,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                content = data.get('choices', [{}])[0].get('message', {}).get('content', '').strip()
                
                try:
                    result = json.loads(content)
                    return result
                except:
                    pass
            
            # Jika semua AI gagal, gunakan default yang aman
            logger.warning(f"Using AI fallback entity extraction for: '{message}'")
            
            fallback_result = {
                "lokasi": "konteks_user",
                "waktu": "hari ini",
                "parameter": "umum",
                "confidence": 0.5,
                "reasoning": "AI fallback: semua metode AI gagal, menggunakan konteks user"
            }
            
            logger.info(f"AI fallback entity extraction result: {fallback_result}")
            return fallback_result
            
        except Exception as e:
            logger.error(f"AI fallback entity extraction failed: {e}")
            return {
                "lokasi": "konteks_user",
                "waktu": "hari ini",
                "parameter": "umum",
                "confidence": 0.5,
                "reasoning": "AI fallback failed: menggunakan default"
            }
    
    def stage3_location_normalization(self, location, user_id):
        """Stage 3 - Location Normalization dengan Smart Location Handler"""
        try:
            if self.smart_location_handler:
                # Gunakan smart location handler untuk mendapatkan kode wilayah hingga kecamatan
                location_data = self.smart_location_handler.get_location_code(location)
                
                # Jika tidak ada kode wilayah, coba dengan AI-based location search
                if not location_data.get('kode_wilayah'):
                    logger.info(f"Smart location handler tidak menemukan kode untuk: {location}")
                    # Coba dengan AI-based location search
                    ai_location = self.ai_based_location_search(location)
                    if ai_location:
                        location_data = ai_location
                
                return location_data
            else:
                return {"kode_wilayah": None, "nama_wilayah": location}
        except Exception as e:
            logger.error(f"Error in location normalization: {e}")
            return {"kode_wilayah": None, "nama_wilayah": location}
    
    def ai_based_location_search(self, location):
        """AI-based location search untuk menemukan lokasi yang tidak ada di database"""
        try:
            search_prompt = f"""
            Cari lokasi yang mirip dengan "{location}" di Indonesia.
            Output JSON: {{"kode_wilayah": "kode", "nama_wilayah": "nama", "provinsi": "prov", "kabupaten": "kab", "kecamatan": "kec"}}
            """
            
            payload = {
                "model": self.DEEPSEEK_MODEL,
                "messages": [
                    {
                        "role": "system",
                        "content": "Kamu adalah ahli geografi Indonesia. Cari lokasi yang mirip dan berikan kode wilayah yang sesuai."
                    },
                    {
                        "role": "user",
                        "content": search_prompt
                    }
                ],
                "temperature": 0.1,
                "max_tokens": 100
            }
            
            headers = {
                "Authorization": f"Bearer {self.API_KEY}",
                "Content-Type": "application/json"
            }
            
            response = requests.post(
                self.OPENROUTER_URL,
                headers=headers,
                json=payload,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                content = data.get('choices', [{}])[0].get('message', {}).get('content', '').strip()
                
                try:
                    result = json.loads(content)
                    return result
                except:
                    pass
            
            return None
            
        except Exception as e:
            logger.error(f"AI-based location search failed: {e}")
            return None
    
    def stage4_weather_api_request(self, location_data, entities, user_id):
        """Stage 4 - Weather API Request dengan Fixed BMKG Handler"""
        try:
            if self.fixed_bmkg_handler:
                # Gunakan message asli dan koordinat dari frontend (tanpa keyword)
                message = getattr(self, '_current_message', '')
                coords = None
                try:
                    loc = getattr(self.chatbot, '_last_user_location', None)
                    if isinstance(loc, dict) and 'latitude' in loc and 'longitude' in loc:
                        # Pass the original dict format to handler
                        coords = loc
                except Exception:
                    coords = None
                result = self.fixed_bmkg_handler.get_weather_data(message, user_coordinates=coords)
                return result
            else:
                return None
        except Exception as e:
            logger.error(f"Error in weather API request: {e}")
            return None
    
    def stage5_weather_output_formatting(self, message, weather_data, entities, user_id):
        """Stage 5 - Weather Output Formatting"""
        try:
            # Gunakan data langsung dari Fixed BMKG Handler
            if isinstance(weather_data, dict) and 'answer' in weather_data:
                return weather_data['answer']
            else:
                return "Maaf, data cuaca tidak tersedia saat ini."
                
        except Exception as e:
            logger.error(f"Error in weather output formatting: {e}")
            return self.get_weather_fallback_response(message)
    
    def stage_earthquake_processing(self, message, user_id):
        """Stage 2-5: Earthquake Processing dengan sistem yang sudah diperbaiki"""
        try:
            # Stage 2: Entity Extraction dengan AI
            logger.info(f"[Stage AI 2/5] Ekstraksi entitas gempa dari: '{message}'")
            entities = self.stage2_earthquake_entity_extraction(message, user_id)
            logger.info(f"[Selesai 2/5] Entitas: Jenis={entities.get('jenis_gempa', 'N/A')} | Lokasi={entities.get('lokasi', 'N/A')} | Waktu={entities.get('waktu', 'N/A')}")
            
            # Stage 3: API Request & Data Fetching dengan Fixed BMKG Handler
            logger.info(f"[Stage AI 3/5] Request data gempa BMKG jenis: {entities.get('jenis_gempa', 'N/A')}")
            earthquake_data = self.stage3_earthquake_api_request(entities, user_id)
            logger.info(f"[Selesai 3/5] Data gempa: {'Berhasil' if earthquake_data else 'Gagal'}")
            
            # Stage 4: Output Formatting
            logger.info("[Stage AI 4/5] Menyusun rangkuman data gempa dengan format yang jelas...")
            return self.stage4_earthquake_output_formatting(message, earthquake_data, entities, user_id)
            
        except Exception as e:
            logger.error(f"Error in earthquake processing: {e}")
            return self.get_earthquake_fallback_response(message)
    
    def stage2_earthquake_entity_extraction(self, message, user_id):
        """Stage 2 - Entity Extraction untuk Gempa dengan AI - NO KEYWORDS!"""
        try:
            entity_prompt = f"""
            TUGAS: Ekstraksi mendalam entitas gempa dari pertanyaan user menggunakan AI.
            
            ENTITAS YANG DIEKSTRAK:
            1. **JENIS GEMPA** (Prioritas Tinggi):
               - "terbaru" → gempa paling baru yang terjadi
               - "signifikan" → gempa dengan magnitudo tinggi (>5.0)
               - "historis" → gempa di masa lalu, gempa terkenal
               - "hari ini" → gempa yang terjadi hari ini
               - "minggu ini" → gempa dalam 7 hari terakhir
               - Default: "terbaru" jika tidak disebutkan
            
            2. **LOKASI** (Prioritas Sedang):
               - Nama provinsi/wilayah (Jawa, Sumatera, Sulawesi)
               - Nama kota/kabupaten spesifik
               - Koordinat geografis (jika ada)
               - Referensi lokasi ("di sini", "sekitar")
               - Default: "" (kosong) jika tidak disebutkan
            
            3. **WAKTU** (Prioritas Rendah):
               - Saat ini, hari ini, kemarin
               - Minggu ini, bulan ini, tahun ini
               - Pagi, siang, sore, malam
               - Default: "" (kosong) jika tidak disebutkan
            
            INSTRUKSI KHUSUS:
            - Analisis maksud tersirat dari pertanyaan
            - JANGAN gunakan keyword matching sederhana
            - Gunakan pemahaman kontekstual dan semantik
            
            OUTPUT JSON:
            {{
              "jenis_gempa": "Jenis gempa yang diminta",
              "lokasi": "Lokasi gempa (opsional)",
              "waktu": "Waktu gempa (opsional)",
              "confidence": 0.xx,
              "reasoning": "Alasan ekstraksi"
            }}

            PERTANYAAN USER: "{message}"
            """
            
            payload = {
                "model": self.DEEPSEEK_MODEL,
                "messages": [
                    {
                        "role": "system",
                        "content": "Kamu adalah sistem AI canggih untuk ekstraksi entitas gempa yang sangat akurat. Tugasmu menganalisis pertanyaan user dan mengekstrak jenis gempa, lokasi, dan waktu dengan pemahaman kontekstual yang mendalam. Kamu TIDAK BOLEH menggunakan keyword matching sederhana. Kamu HARUS memahami referensi waktu relatif, jenis gempa berdasarkan konteks, dan normalisasi lokasi. Jawab HANYA dengan JSON sesuai format yang diminta, tanpa penjelasan tambahan."
                    },
                    {
                        "role": "user",
                        "content": entity_prompt
                    }
                ],
                "temperature": 0.1,
                "max_tokens": 150
            }
            
            headers = {
                "Authorization": f"Bearer {self.API_KEY}",
                "Content-Type": "application/json"
            }
            
            response = requests.post(
                self.OPENROUTER_URL,
                headers=headers,
                json=payload,
                timeout=self.TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                content = data.get('choices', [{}])[0].get('message', {}).get('content', '').strip()
                
                try:
                    result = json.loads(content)
                    return result
                except:
                    return {"jenis_gempa": "terbaru", "lokasi": "", "waktu": ""}
            else:
                return {"jenis_gempa": "terbaru", "lokasi": "", "waktu": ""}
                
        except Exception as e:
            logger.error(f"Error in earthquake entity extraction: {e}")
            return {"jenis_gempa": "terbaru", "lokasi": "", "waktu": ""}
    
    def stage3_earthquake_api_request(self, entities, user_id):
        """Stage 3 - Earthquake API Request dengan Fixed BMKG Handler"""
        try:
            if self.fixed_bmkg_handler:
                jenis_gempa = entities.get('jenis_gempa', 'terbaru')
                result = self.fixed_bmkg_handler.get_earthquake_data(jenis_gempa)
                return result
            else:
                return None
        except Exception as e:
            logger.error(f"Error in earthquake API request: {e}")
            return None
    
    def stage4_earthquake_output_formatting(self, message, earthquake_data, entities, user_id):
        """Stage 4 - Earthquake Output Formatting"""
        try:
            # Gunakan data langsung dari Fixed BMKG Handler
            if isinstance(earthquake_data, dict) and 'answer' in earthquake_data:
                return earthquake_data['answer']
            else:
                return "Maaf, data gempa tidak tersedia saat ini."
                
        except Exception as e:
            logger.error(f"Error in earthquake output formatting: {e}")
            return self.get_earthquake_fallback_response(message)
    
    def stage_general_processing(self, message, user_id):
        """Stage General Processing untuk pertanyaan umum"""
        try:
            logger.info(f"[Stage AI 3/5] Menyusun respons informatif untuk: '{message}'")
            general_prompt = f"""
            TUGAS: Kamu adalah asisten BMKG yang ramah, informatif, dan profesional.
            
            PERAN DAN KEMAMPUAN:
            - **Ahli Meteorologi**: Cuaca, iklim, atmosfer, prakiraan
            - **Ahli Geofisika**: Gempa, tsunami, gunung api, struktur bumi
            - **Ahli Klimatologi**: Perubahan iklim, pola cuaca, musim
            - **Edukator**: Penjelasan ilmiah yang mudah dipahami
            - **Asisten Umum**: Pertanyaan non-BMKG dengan tetap ramah
            
            INSTRUKSI KHUSUS:
            - Gunakan bahasa Indonesia yang natural dan friendly
            - Berikan jawaban yang informatif dan bermanfaat
            - Jika pertanyaan tentang BMKG → jelaskan dengan detail
            - Jika pertanyaan umum → jawab dengan sopan dan helpful
            - Gunakan emoji yang sesuai untuk membuat jawaban lebih hidup
            - Maksimal 3-4 kalimat untuk jawaban yang ringkas
            
            KONTEKS: User bertanya: "{message}"
            
            BERIKAN JAWABAN yang natural, ramah, informatif, dan sesuai konteks.
            """
            
            payload = {
                "model": self.DEEPSEEK_MODEL,
                "messages": [
                    {
                        "role": "system",
                        "content": "Kamu adalah asisten BMKG yang sangat canggih, ramah, informatif, dan profesional. Kamu memiliki pengetahuan mendalam tentang meteorologi, geofisika, klimatologi, dan layanan BMKG. Kamu HARUS memberikan jawaban yang akurat, bermanfaat, dan sesuai konteks. Gunakan bahasa Indonesia yang natural, friendly, dan mudah dipahami. Jika pertanyaan tentang BMKG, berikan penjelasan detail. Jika pertanyaan umum, jawab dengan sopan dan helpful."
                    },
                    {
                        "role": "user",
                        "content": general_prompt
                    }
                ],
                "temperature": 0.7,
                "max_tokens": 200
            }
            
            headers = {
                "Authorization": f"Bearer {self.API_KEY}",
                "Content-Type": "application/json"
            }
            
            response = requests.post(
                self.OPENROUTER_URL,
                headers=headers,
                json=payload,
                timeout=self.TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                content = data.get('choices', [{}])[0].get('message', {}).get('content', '').strip()
                logger.info(f"[Stage AI 5/5] Respons umum berhasil dibuat untuk: '{message}'")
                return content
            else:
                return self.get_general_fallback_response(message)
                
        except Exception as e:
            logger.error(f"Error in general processing: {e}")
            return self.get_general_fallback_response(message)
    
    def get_weather_fallback_response(self, message):
        """Fallback response untuk cuaca"""
        responses = [
            "Maaf, data cuaca tidak tersedia saat ini. Silakan coba lagi nanti.",
            "Saat ini tidak dapat mengakses data cuaca. Coba lagi dalam beberapa menit.",
            "Data cuaca sedang tidak tersedia. Silakan tanyakan hal lain."
        ]
        return random.choice(responses)
    
    def get_earthquake_fallback_response(self, message):
        """Fallback response untuk gempa"""
        responses = [
            "Maaf, data gempa tidak tersedia saat ini. Silakan coba lagi nanti.",
            "Saat ini tidak dapat mengakses data gempa. Coba lagi dalam beberapa menit.",
            "Data gempa sedang tidak tersedia. Silakan tanyakan hal lain."
        ]
        return random.choice(responses)
    
    def get_general_fallback_response(self, message):
        """Fallback response untuk pertanyaan umum"""
        responses = [
            "Maaf, saya tidak dapat memproses pertanyaan Anda saat ini. Silakan coba lagi.",
            "Terjadi kesalahan dalam memproses pertanyaan. Coba lagi nanti.",
            "Saya sedang mengalami gangguan teknis. Silakan tanyakan hal lain."
        ]
        return random.choice(responses)
    
    def get_fallback_response(self, message):
        """General fallback response"""
        return "Maaf, terjadi kesalahan. Silakan coba lagi."
    
    def test_deepseek_connection(self):
        """Test koneksi ke DeepSeek"""
        try:
            payload = {
                "model": self.DEEPSEEK_MODEL,
                "messages": [
                    {
                        "role": "user",
                        "content": "Test connection"
                    }
                ],
                "max_tokens": 10
            }
            
            headers = {
                "Authorization": f"Bearer {self.API_KEY}",
                "Content-Type": "application/json"
            }
            
            response = requests.post(
                self.OPENROUTER_URL,
                headers=headers,
                json=payload,
                timeout=10
            )
            
            return response.status_code == 200
        except Exception as e:
            logger.error(f"DeepSeek connection test failed: {e}")
            return False
    
    def _analyze_weather_context(self, message, user_id):
        """Analisis konteks cuaca untuk membantu entity extraction - NO KEYWORDS!"""
        try:
            context_parts = []
            
            # Analisis waktu berdasarkan konteks
            current_hour = datetime.now().hour
            if 5 <= current_hour < 12:
                context_parts.append("pagi")
            elif 12 <= current_hour < 15:
                context_parts.append("siang")
            elif 15 <= current_hour < 18:
                context_parts.append("sore")
            else:
                context_parts.append("malam")
            
            # Analisis musim (sederhana)
            current_month = datetime.now().month
            if current_month in [10, 11, 12, 1, 2, 3]:
                context_parts.append("musim_hujan")
            else:
                context_parts.append("musim_kemarau")
            
            # Analisis lokasi user jika tersedia
            if hasattr(self.chatbot, '_last_user_location') and self.chatbot._last_user_location:
                context_parts.append("lokasi_user_tersedia")
            
            # Analisis tipe pertanyaan - TIDAK ADA KEYWORD!
            # Gunakan AI untuk analisis tipe pertanyaan
            try:
                question_analysis = self._ai_analyze_question_type(message)
                context_parts.append(question_analysis)
            except:
                context_parts.append("pertanyaan_umum")
            
            context_str = " | ".join(context_parts)
            logger.info(f"Weather context analysis result: {context_str}")
            return context_str
            
        except Exception as e:
            logger.error(f"Error in weather context analysis: {e}")
            return "konteks_default"
    
    def _ai_analyze_question_type(self, message):
        """AI-based analysis untuk tipe pertanyaan - NO KEYWORDS!"""
        try:
            analysis_prompt = f"""
            Analisis tipe pertanyaan: "{message}"
            Kategori: pertanyaan_kondisi, pertanyaan_prakiraan, pertanyaan_spesifik, pertanyaan_umum
            Jawab: salah satu kategori di atas
            """
            
            payload = {
                "model": self.DEEPSEEK_MODEL,
                "messages": [
                    {
                        "role": "system",
                        "content": "Jawab singkat dengan salah satu kategori: pertanyaan_kondisi, pertanyaan_prakiraan, pertanyaan_spesifik, pertanyaan_umum"
                    },
                    {
                        "role": "user",
                        "content": analysis_prompt
                    }
                ],
                "temperature": 0.1,
                "max_tokens": 20
            }
            
            headers = {
                "Authorization": f"Bearer {self.API_KEY}",
                "Content-Type": "application/json"
            }
            
            response = requests.post(
                self.OPENROUTER_URL,
                headers=headers,
                json=payload,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                content = data.get('choices', [{}])[0].get('message', {}).get('content', '').strip().lower()
                
                # Validasi response
                valid_types = ['pertanyaan_kondisi', 'pertanyaan_prakiraan', 'pertanyaan_spesifik', 'pertanyaan_umum']
                for valid_type in valid_types:
                    if valid_type in content:
                        return valid_type
                
                return "pertanyaan_umum"
            else:
                return "pertanyaan_umum"
                
        except Exception as e:
            logger.error(f"AI question type analysis failed: {e}")
            return "pertanyaan_umum"
