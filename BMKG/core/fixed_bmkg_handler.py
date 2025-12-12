#!/usr/bin/env python3
"""Fixed BMKG Handler dengan format kode wilayah yang benar dan endpoint yang diperbaiki"""

import requests
import json
import logging
import time
import uuid
from typing import Dict, Optional, List, Tuple
from datetime import datetime

logger = logging.getLogger(__name__)

class FixedBMKGHandler:
    """Handler untuk BMKG API dengan format kode wilayah yang benar"""
    
    def __init__(self):
        # Endpoint BMKG yang benar dan diperbaiki
        self.bmkg_weather_main = "https://api.bmkg.go.id/publik/prakiraan-cuaca"
        self.bmkg_weather_detail = "https://data.bmkg.go.id/DataMKG/MEWS/MEWS_Indonesia/MEWS_Indonesia.json"
        self.bmkg_earthquake_url = "https://data.bmkg.go.id/DataMKG/TEWS/autogempa.json"
        self.bmkg_significant_url = "https://data.bmkg.go.id/DataMKG/TEWS/gempaterkini.json"
        
        # Import smart location handler
        try:
            from core.smart_location_handler import SmartLocationHandler
            self.location_handler = SmartLocationHandler()
        except ImportError:
            logger.warning("SmartLocationHandler not available")
            self.location_handler = None
    
    def get_weather_data(self, user_input: str, user_coordinates: Optional[Dict] = None) -> Dict:
        """Dapatkan data cuaca dari BMKG dengan format kode wilayah yang benar"""
        start_time = time.time()
        trace_id = str(uuid.uuid4())
        
        try:
            logger.info(f"[{trace_id}] Processing weather request: {user_input}")
            
            # Langkah 1: Deteksi lokasi dari input atau koordinat
            location_info = self._detect_location(user_input, user_coordinates, trace_id)
            
            if not location_info.get('success'):
                return {
                    "answer": location_info.get('error', 'Tidak dapat menentukan lokasi'),
                    "bmkg_data": None,
                    "log": {
                        "trace_id": trace_id,
                        "intent": "Cuaca",
                        "status": "error",
                        "error_message": location_info.get('error', 'Location detection failed'),
                        "api_endpoint": None,
                        "exec_time_ms": int((time.time() - start_time) * 1000)
                    }
                }
            
            # Langkah 2: Dapatkan kode wilayah yang benar
            kode_wilayah = location_info.get('kode_wilayah')
            location_name = location_info.get('location_info', {}).get('kabupaten') or location_info.get('location_info', {}).get('kecamatan')
            
            if not kode_wilayah:
                return {
                    "answer": f"Maaf, data cuaca untuk {location_name} tidak tersedia saat ini dari BMKG.",
                    "bmkg_data": None,
                    "log": {
                        "trace_id": trace_id,
                        "intent": "Cuaca",
                        "status": "error",
                        "error_message": f"Kode wilayah not found for {location_name}",
                        "api_endpoint": None,
                        "exec_time_ms": int((time.time() - start_time) * 1000)
                    }
                }
            
            # Langkah 3: Fetch data cuaca dari BMKG
            logger.info(f"[{trace_id}] Fetching weather for kode: {kode_wilayah}")
            weather_data = self._fetch_weather_from_bmkg(kode_wilayah, location_name, trace_id, start_time)
            
            return weather_data
            
        except Exception as e:
            logger.error(f"[{trace_id}] Unexpected error: {e}")
            return {
                "answer": f"Maaf, terjadi kesalahan yang tidak terduga. ({str(e)})",
                "bmkg_data": None,
                "log": {
                    "trace_id": trace_id,
                    "intent": "Cuaca",
                    "status": "error",
                    "error_message": f"Unexpected error: {str(e)}",
                    "api_endpoint": None,
                    "exec_time_ms": int((time.time() - start_time) * 1000)
                }
            }
    
    def _detect_location(self, user_input: str, user_coordinates: Optional[Dict], trace_id: str) -> Dict:
        """Deteksi lokasi dari input user atau koordinat GPS"""
        try:
            # Prioritas 1: Koordinat GPS jika tersedia
            if user_coordinates and user_coordinates.get('latitude') and user_coordinates.get('longitude'):
                logger.info(f"[{trace_id}] Using GPS coordinates: {user_coordinates['latitude']}, {user_coordinates['longitude']}")
                
                if self.location_handler:
                    location_result = self.location_handler.get_weather_by_location(
                        "gps_location", 
                        user_coordinates
                    )
                    
                    if location_result.get('success'):
                        logger.info(f"[{trace_id}] GPS location resolved successfully")
                        return location_result
                    else:
                        logger.warning(f"[{trace_id}] GPS location resolution failed: {location_result.get('error')}")
            
            # Prioritas 2: Extract lokasi dari input text
            if self.location_handler:
                # Coba dengan nama lokasi yang disebutkan dalam input
                extracted_location = self._extract_location_from_text(user_input)
                
                if extracted_location:
                    logger.info(f"[{trace_id}] Extracted location from text: {extracted_location}")
                    
                    location_result = self.location_handler.get_weather_by_location(extracted_location)
                    
                    if location_result.get('success'):
                        logger.info(f"[{trace_id}] Text location resolved successfully")
                        return location_result
                    else:
                        logger.warning(f"[{trace_id}] Text location resolution failed: {location_result.get('error')}")
            
            # Fallback: Default ke Bekasi (lebih umum untuk Jabodetabek)
            logger.warning(f"[{trace_id}] Using default location: Bekasi")
            return {
                'success': True,
                'location_info': {
                    'provinsi': 'Jawa Barat',
                    'kabupaten': 'Kota Bekasi',
                    'kecamatan': 'Bekasi'
                },
                'kode_wilayah': '32.75.01',  # Kode wilayah Bekasi
                'source': 'default_fallback'
            }
            
        except Exception as e:
            logger.error(f"[{trace_id}] Error in location detection: {e}")
            return {
                'success': False,
                'error': f'Error detecting location: {str(e)}'
            }
    
    def _extract_location_from_text(self, user_input: str) -> Optional[str]:
        """Extract nama lokasi dari input text user menggunakan AI"""
        try:
            # Gunakan AI untuk ekstraksi lokasi - NO KEYWORD MATCHING!
            logger.info(f"[Fixed BMKG] Using AI for location extraction: {user_input}")
            
            # Delegate ke AI handler untuk ekstraksi yang lebih cerdas
            from core.deepseek_ai_handler import DeepSeekAIHandler
            ai_handler = DeepSeekAIHandler()
            
            # Gunakan AI untuk ekstraksi entitas
            entities = ai_handler.stage2_weather_entity_extraction(user_input, "temp_user")
            
            if entities and entities.get('lokasi'):
                location = entities.get('lokasi')
                # Hanya return jika bukan konteks_user (yang berarti ada lokasi eksplisit)
                if location != 'konteks_user':
                    logger.info(f"[Fixed BMKG] AI extracted location: {location}")
                    return location
            
            logger.info(f"[Fixed BMKG] No explicit location found in: {user_input}")
            return None
            
        except Exception as e:
            logger.error(f"Error extracting location from text: {e}")
            return None
    
    def _fetch_weather_from_bmkg(self, kode_wilayah: str, location_name: str, trace_id: str, start_time: float) -> Dict:
        """Fetch weather data dari BMKG API dengan format kode wilayah yang benar"""
        try:
            logger.info(f"[{trace_id}] Fetching weather from BMKG for kode: {kode_wilayah}")
            
            # Gunakan endpoint utama dengan parameter yang benar
            api_url = f"{self.bmkg_weather_main}?adm4={kode_wilayah}"
            logger.info(f"[{trace_id}] Using BMKG API: {api_url}")
            
            headers = {
                'User-Agent': 'BMKG-Chatbot/1.0',
                'Accept': 'application/json'
            }
            
            # Request ke BMKG API
            try:
                response = requests.get(api_url, headers=headers, timeout=15)
                logger.info(f"[{trace_id}] BMKG API response status: {response.status_code}")
                
                if response.status_code == 200:
                    # Parse JSON response
                    try:
                        data = response.json()
                        logger.info(f"[{trace_id}] BMKG response keys: {list(data.keys()) if isinstance(data, dict) else 'Not a dict'}")
                        
                        # Parse data sesuai struktur BMKG yang benar
                        return self._parse_bmkg_weather_response(data, location_name, trace_id, start_time, api_url)
                        
                    except json.JSONDecodeError as e:
                        logger.error(f"[{trace_id}] JSON parse error: {e}")
                        logger.warning(f"[{trace_id}] JSON parse failed, using alternative source")
                        return self._get_alternative_weather(location_name, trace_id, start_time)
                else:
                    logger.warning(f"[{trace_id}] BMKG API returned status {response.status_code}")
                    logger.warning(f"[{trace_id}] Response content: {response.text[:200]}...")
                    return self._get_alternative_weather(location_name, trace_id, start_time)
                    
            except Exception as e:
                logger.error(f"[{trace_id}] Request error: {e}")
                return self._get_alternative_weather(location_name, trace_id, start_time)
            
        except Exception as e:
            logger.error(f"[{trace_id}] Error fetching weather from BMKG: {e}")
            return self._get_alternative_weather(location_name, trace_id, start_time)
    
    def _parse_bmkg_weather_response(self, data: Dict, location_name: str, trace_id: str, start_time: float, api_url: str) -> Dict:
        """Parse response BMKG dengan struktur yang benar"""
        try:
            logger.info(f"[{trace_id}] Parsing BMKG weather response for location: {location_name}")
            
            # Parse data sesuai struktur BMKG yang benar
            if 'lokasi' in data and 'data' in data:
                lokasi = data['lokasi']
                cuaca_data = data['data']
                
                # Ambil data cuaca hari pertama, jam pertama (saat ini)
                if (isinstance(cuaca_data, list) and len(cuaca_data) > 0 and 
                    'cuaca' in cuaca_data[0] and isinstance(cuaca_data[0]['cuaca'], list) and 
                    len(cuaca_data[0]['cuaca']) > 0 and isinstance(cuaca_data[0]['cuaca'][0], list) and
                    len(cuaca_data[0]['cuaca'][0]) > 0):
                    
                    cuaca_sekarang = cuaca_data[0]['cuaca'][0][0]  # Jam pertama hari pertama
                    
                    # Extract data cuaca
                    waktu = cuaca_sekarang.get('local_datetime', 'Tidak tersedia')
                    kondisi = cuaca_sekarang.get('weather_desc', 'Tidak tersedia')
                    suhu = cuaca_sekarang.get('t', 'N/A')
                    kelembaban = cuaca_sekarang.get('hu', 'N/A')
                    kecepatan_angin = cuaca_sekarang.get('ws', 'N/A')
                    arah_angin = cuaca_sekarang.get('wd', 'Tidak tersedia')
                    jarak_pandang = cuaca_sekarang.get('vs_text', 'Tidak tersedia')
                    
                    # Pilih emoji berdasarkan kondisi cuaca
                    weather_emoji = self._get_weather_emoji(kondisi)
                    
                    # Format jawaban yang informatif
                    answer = f"Halo! {weather_emoji} Berdasarkan data BMKG untuk {location_name} pada hari ini, kondisi cuaca saat ini adalah {kondisi}, suhu {suhu}°C, kelembaban {kelembaban}%, angin {kecepatan_angin} km/jam dari arah {arah_angin}. Data diperbarui pada {waktu} WIB. Semoga informasinya bermanfaat! ☀️"
                    
                    return {
                        "answer": answer,
                        "bmkg_data": {
                            "lokasi": lokasi,
                            "cuaca": cuaca_sekarang,
                            "raw_data": data
                        },
                        "log": {
                            "trace_id": trace_id,
                            "intent": "Cuaca",
                            "status": "success",
                            "error_message": None,
                            "api_endpoint": api_url,
                            "exec_time_ms": int((time.time() - start_time) * 1000)
                        }
                    }
                else:
                    logger.warning(f"[{trace_id}] Invalid cuaca data structure")
                    return self._get_alternative_weather(location_name, trace_id, start_time)
            else:
                logger.warning(f"[{trace_id}] Invalid BMKG response structure")
                return self._get_alternative_weather(location_name, trace_id, start_time)
                
        except Exception as e:
            logger.error(f"[{trace_id}] Error parsing BMKG response: {e}")
            return self._get_alternative_weather(location_name, trace_id, start_time)
    
    def _get_weather_emoji(self, condition: str) -> str:
        """Dapatkan emoji berdasarkan kondisi cuaca"""
        condition_lower = condition.lower()
        
        if 'cerah' in condition_lower:
            return '☀️'
        elif 'berawan' in condition_lower:
            return '⛅'
        elif 'hujan' in condition_lower:
            return '🌧️'
        elif 'mendung' in condition_lower:
            return '☁️'
        elif 'angin' in condition_lower:
            return '💨'
        else:
            return '🌤️'
    
    def _get_alternative_weather(self, location_name: str, trace_id: str, start_time: float) -> Dict:
        """Get weather data dari alternative source ketika BMKG gagal"""
        try:
            logger.info(f"[{trace_id}] Getting alternative weather data for: {location_name}")
            
            # Import alternative weather handler
            try:
                from core.alternative_weather_handler import AlternativeWeatherHandler
                alt_handler = AlternativeWeatherHandler()
                result = alt_handler.get_weather_data(location_name)
                
                # Tambahkan log yang sesuai
                if isinstance(result, dict) and 'answer' in result:
                    result['log'] = {
                        "trace_id": trace_id,
                        "intent": "Cuaca",
                        "status": "alternative_source",
                        "error_message": "BMKG API failed, using alternative source",
                        "api_endpoint": "alternative_weather_handler",
                        "exec_time_ms": int((time.time() - start_time) * 1000)
                    }
                    return result
                else:
                    return self._get_fallback_weather_message(location_name, trace_id, start_time)
                    
            except ImportError:
                logger.warning("Alternative weather handler not available")
                return self._get_fallback_weather_message(location_name, trace_id, start_time)
                
        except Exception as e:
            logger.error(f"[{trace_id}] Error in alternative weather handler: {e}")
            return self._get_fallback_weather_message(location_name, trace_id, start_time)
    
    def _get_fallback_weather_message(self, location_name: str, trace_id: str, start_time: float) -> Dict:
        """Get fallback weather message ketika semua source gagal"""
        return {
            "answer": f"Maaf, data cuaca untuk {location_name} tidak tersedia saat ini dari BMKG. Semua endpoint API cuaca sedang tidak dapat diakses. Silakan coba lagi nanti atau kunjungi website BMKG langsung.",
            "bmkg_data": None,
            "log": {
                "trace_id": trace_id,
                "intent": "Cuaca",
                "status": "fallback",
                "error_message": "All weather sources failed",
                "api_endpoint": "None",
                "exec_time_ms": int((time.time() - start_time) * 1000)
            }
        }
    
    def get_earthquake_data(self, earthquake_type: str = "terbaru") -> Dict:
        """Dapatkan data gempa dari BMKG"""
        start_time = time.time()
        trace_id = str(uuid.uuid4())
        
        try:
            logger.info(f"[{trace_id}] Getting earthquake data: {earthquake_type}")
            
            # Pilih endpoint berdasarkan jenis gempa
            if earthquake_type == "signifikan":
                api_url = self.bmkg_significant_url
            else:
                api_url = self.bmkg_earthquake_url
            
            headers = {
                'User-Agent': 'BMKG-Chatbot/1.0',
                'Accept': 'application/json'
            }
            
            logger.info(f"[{trace_id}] Requesting BMKG API: {api_url}")
            response = requests.get(api_url, headers=headers, timeout=30)
            
            if response.status_code != 200:
                return {
                    "answer": f"Maaf, data gempa tidak dapat diambil dari BMKG saat ini. (HTTP {response.status_code})",
                    "bmkg_data": None,
                    "log": {
                        "trace_id": trace_id,
                        "intent": "Gempa",
                        "status": "error",
                        "error_message": f"BMKG API returned HTTP {response.status_code}",
                        "api_endpoint": api_url,
                        "exec_time_ms": int((time.time() - start_time) * 1000)
                    }
                }
            
            # Parse response
            try:
                data = response.json()
            except Exception as e:
                logger.error(f"[{trace_id}] JSON parse error: {e}")
                return {
                    "answer": "Maaf, data gempa tidak dapat diproses dari BMKG saat ini.",
                    "bmkg_data": None,
                    "log": {
                        "trace_id": trace_id,
                        "intent": "Gempa",
                        "status": "error",
                        "error_message": f"JSON parse error: {str(e)}",
                        "api_endpoint": api_url,
                        "exec_time_ms": int((time.time() - start_time) * 1000)
                    }
                }
            
            # Ambil data gempa terbaru
            if earthquake_type == "signifikan":
                if 'Infogempa' in data and 'gempa' in data['Infogempa']:
                    earthquake_data = data['Infogempa']['gempa']
                else:
                    earthquake_data = None
            else:
                if 'Infogempa' in data and 'gempa' in data['Infogempa']:
                    earthquake_data = data['Infogempa']['gempa']
                else:
                    earthquake_data = None
            
            if not earthquake_data:
                return {
                    "answer": "Maaf, data gempa tidak tersedia dari BMKG saat ini.",
                    "bmkg_data": data,
                    "log": {
                        "trace_id": trace_id,
                        "intent": "Gempa",
                        "status": "error",
                        "error_message": "No earthquake data in BMKG response",
                        "api_endpoint": api_url,
                        "exec_time_ms": int((time.time() - start_time) * 1000)
                    }
                }
            
            # Format jawaban
            magnitude = earthquake_data.get('Magnitude', 'N/A')
            location = earthquake_data.get('Wilayah', 'Tidak diketahui')
            depth = earthquake_data.get('Kedalaman', 'Tidak diketahui')
            time_str = earthquake_data.get('Waktu', 'Tidak diketahui')
            tsunami_potential = earthquake_data.get('Potensi', 'Tidak berpotensi tsunami')
            
            answer = f"Gempa terbaru dengan magnitudo {magnitude} terjadi pada {time_str} di lokasi {location} dengan kedalaman {depth}. Gempa ini {tsunami_potential}. 🌏 #InfoGempa #BMKG"
            
            return {
                "answer": answer,
                "bmkg_data": earthquake_data,
                "log": {
                    "trace_id": trace_id,
                    "intent": "Gempa",
                    "status": "success",
                    "error_message": None,
                    "api_endpoint": api_url,
                    "exec_time_ms": int((time.time() - start_time) * 1000)
                }
            }
            
        except Exception as e:
            logger.error(f"[{trace_id}] Error getting earthquake data: {e}")
            return {
                "answer": f"Maaf, terjadi kesalahan saat mengambil data gempa dari BMKG. ({str(e)})",
                "bmkg_data": None,
                "log": {
                    "trace_id": trace_id,
                    "intent": "Gempa",
                    "status": "error",
                    "error_message": f"BMKG API error: {str(e)}",
                    "api_endpoint": api_url if 'api_url' in locals() else None,
                    "exec_time_ms": int((time.time() - start_time) * 1000)
                }
            }
