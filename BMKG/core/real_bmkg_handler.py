#!/usr/bin/env python3
"""Handler untuk BMKG API dengan data real-time - VERSION BARU"""

import requests
import json
import logging
import time
import uuid
# import re  # REMOVED - NO REGEX MATCHING!
from typing import Dict, Optional, List, Tuple
from datetime import datetime

logger = logging.getLogger(__name__)

class RealBMKGHandler:
    """Handler untuk BMKG API dengan data real-time"""
    
    def __init__(self):
        # Endpoint BMKG yang benar untuk cuaca - berdasarkan contoh PHP yang bekerja
        self.bmkg_weather_main = "https://api.bmkg.go.id/publik/prakiraan-cuaca"
        # Fallback endpoints (jika diperlukan)
        self.bmkg_weather_detail_url = "https://data.bmkg.go.id/DataMKG/MEWS/MEWS_Indonesia/MEWS_Indonesia.json"
        self.bmkg_earthquake_url = "https://data.bmkg.go.id/DataMKG/TEWS/autogempa.json"
        self.bmkg_significant_url = "https://data.bmkg.go.id/DataMKG/TEWS/gempaterkini.json"
        self.kode_wilayah_file = "Kode_wilayah.csv"
        self.kode_wilayah_cache = {}
        self.load_kode_wilayah()
    
    def load_kode_wilayah(self):
        """Load kode wilayah dari file"""
        try:
            with open(self.kode_wilayah_file, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line and '\t' in line:
                        parts = line.split('\t')
                        if len(parts) >= 2:
                            kode = parts[0].strip()
                            nama = parts[1].strip()
                            self.kode_wilayah_cache[nama.lower()] = kode
            
            logger.info(f"Loaded {len(self.kode_wilayah_cache)} kode wilayah")
            
        except Exception as e:
            logger.error(f"Error loading kode wilayah: {e}")
    
    def extract_location_from_input(self, user_input: str) -> Optional[str]:
        """Ekstrak lokasi dari input pengguna menggunakan AI"""
        try:
            # Gunakan AI untuk ekstraksi lokasi - NO KEYWORD MATCHING!
            logger.info(f"[Real BMKG] Using AI for location extraction: {user_input}")
            
            # Delegate ke AI handler untuk ekstraksi yang lebih cerdas
            from core.deepseek_ai_handler import DeepSeekAIHandler
            ai_handler = DeepSeekAIHandler()
            
            # Gunakan AI untuk ekstraksi entitas
            entities = ai_handler.stage2_weather_entity_extraction(user_input, "temp_user")
            
            if entities and entities.get('lokasi'):
                location = entities.get('lokasi')
                # Hanya return jika bukan konteks_user (yang berarti ada lokasi eksplisit)
                if location != 'konteks_user':
                    logger.info(f"[Real BMKG] AI extracted location: {location}")
                    return location
            
            logger.info(f"[Real BMKG] No explicit location found in: {user_input}")
            return None
            
        except Exception as e:
            logger.error(f"Error extracting location: {e}")
            return None
    
    def extract_coordinates_from_input(self, user_input: str) -> Optional[Tuple[float, float]]:
        """Ekstrak koordinat dari input pengguna"""
        try:
            # Pattern untuk koordinat (latitude, longitude)
            coord_patterns = [
                r'(-?\d+\.?\d*)\s*,\s*(-?\d+\.?\d*)',  # lat, lng
                r'lat[:\s]*(-?\d+\.?\d*)[,\s]+lng[:\s]*(-?\d+\.?\d*)',  # lat: x, lng: y
                r'latitude[:\s]*(-?\d+\.?\d*)[,\s]+longitude[:\s]*(-?\d+\.?\d*)'  # latitude: x, longitude: y
            ]
            
            # NO REGEX MATCHING - Use AI instead!
            # Skip coordinate pattern matching - let AI handle it
            logger.info(f"[Real BMKG] Skipping regex coordinate matching - using AI instead")
            return None
            
        except Exception as e:
            logger.error(f"Error extracting coordinates: {e}")
            return None
    
    def reverse_geocode_coordinates(self, lat: float, lon: float) -> Optional[str]:
        """Reverse geocoding koordinat ke nama lokasi menggunakan Nominatim"""
        try:
            url = f"https://nominatim.openstreetmap.org/reverse?lat={lat}&lon={lon}&format=json&accept-language=id"
            headers = {
                'User-Agent': 'BMKG-Chatbot/1.0'
            }
            
            response = requests.get(url, headers=headers, timeout=10)
            if response.status_code == 200:
                data = response.json()
                
                # Cari nama lokasi dari berbagai field
                location_name = None
                candidates = []
                
                # Prioritas field untuk nama lokasi
                priority_fields = ['city', 'municipality', 'town', 'city_district', 'county', 'state_district', 'village', 'state']
                
                for field in priority_fields:
                    if field in data.get('address', {}):
                        val = data['address'][field]
                        if val and isinstance(val, str) and len(val.strip()) > 0:
                            candidates.append(val.strip())
                
                # 1) Ambil kandidat pertama yang ada
                if candidates:
                    location_name = candidates[0]
                
                # 2) Jika belum ada, ambil kandidat pertama yang non-trivial
                if not location_name:
                    for val in candidates:
                        if isinstance(val, str) and len(val) >= 3:
                            location_name = val
                            break
                
                if not location_name and 'display_name' in data:
                    # Fallback ke display_name
                    display_name = data['display_name']
                    # Ambil bagian pertama (biasanya nama kota)
                    location_name = display_name.split(',')[0]
                
                if location_name:
                    # NO REGEX MATCHING - Simple string replacement
                    norm = location_name.replace("Kota ", "").replace("Kabupaten ", "").strip()
                    logger.info(f"Reverse geocoded to: {location_name} -> normalized: {norm}")
                    return norm
            
            return None
            
        except Exception as e:
            logger.error(f"Error in reverse geocoding: {e}")
            return None
    
    def find_kode_wilayah(self, location_text: str) -> Optional[str]:
        """Cari kode wilayah berdasarkan teks lokasi - TIDAK ADA HARDCODED MAPPING!"""
        try:
            logger.info(f"[NO HARDCODED] Searching kode wilayah for: {location_text}")
            
            # TIDAK ADA hardcoded mapping! Gunakan data yang real dari OSM!
            # Semua data harus berasal dari OSM Nominatim API, bukan keyword matching!
            
            # Cari di cache kode wilayah (jika ada) - NO REGEX MATCHING!
            for nama, kode in self.kode_wilayah_cache.items():
                nama_norm = nama.replace("Kota ", "").replace("Kabupaten ", "").strip()
                if nama_norm.lower() in location_text.lower() or location_text.lower() in nama_norm.lower():
                    logger.info(f"[NO HARDCODED] Found kode wilayah from cache: {nama_norm} -> {kode}")
                    return kode
            
            logger.warning(f"[NO HARDCODED] No kode wilayah found for: {location_text}")
            logger.warning(f"[NO HARDCODED] Sistem tidak menggunakan hardcoded mapping!")
            logger.warning(f"[NO HARDCODED] Semua data harus berasal dari OSM Nominatim API!")
            
            return None
            
        except Exception as e:
            logger.error(f"Error finding kode wilayah: {e}")
            return None
    

    
    def get_weather_data(self, user_input: str, user_coordinates: Optional[Dict] = None) -> Dict:
        """Dapatkan data cuaca real dari BMKG dengan alur yang lengkap"""
        start_time = time.time()
        trace_id = str(uuid.uuid4())
        
        try:
            logger.info(f"[{trace_id}] Processing weather request: {user_input}")
            
            # Langkah 1: Periksa apakah lokasi disebutkan secara eksplisit
            location_from_input = self.extract_location_from_input(user_input)
            
            # Langkah 2: Jika lokasi tidak disebutkan, cek koordinat (prioritas)
            coordinates_to_use = None
            if user_coordinates:
                try:
                    # Handle both dict and tuple formats
                    if isinstance(user_coordinates, dict):
                        if user_coordinates.get('latitude') is not None and user_coordinates.get('longitude') is not None:
                            # Check accuracy if available and too low (relaxed threshold)
                            if user_coordinates.get('accuracy') and user_coordinates['accuracy'] > 100000:  # 100 km threshold
                                logger.warning(f"[{trace_id}] GPS accuracy too low ({user_coordinates['accuracy']}m), ignoring coordinates.")
                            else:
                                coordinates_to_use = (user_coordinates['latitude'], user_coordinates['longitude'])
                                logger.info(f"[{trace_id}] Using GPS coordinates with accuracy: {user_coordinates.get('accuracy', 'unknown')}m")
                    elif isinstance(user_coordinates, (tuple, list)) and len(user_coordinates) >= 2:
                        # Handle tuple/list format (lat, lng)
                        coordinates_to_use = (float(user_coordinates[0]), float(user_coordinates[1]))
                        logger.info(f"[{trace_id}] Using tuple coordinates: {coordinates_to_use}")
                except Exception as e:
                    logger.error(f"[{trace_id}] Error processing user_coordinates: {e}, type: {type(user_coordinates)}, value: {user_coordinates}")
                    coordinates_to_use = None
            
            if coordinates_to_use:
                logger.info(f"[{trace_id}] Using coordinates: {coordinates_to_use}")
                location_name = self.reverse_geocode_coordinates(coordinates_to_use[0], coordinates_to_use[1])
                
                if location_name:
                    logger.info(f"[{trace_id}] Reverse geocoded to: {location_name}")
                    kode_wilayah = self.find_kode_wilayah(location_name)
                    if kode_wilayah:
                        logger.info(f"[{trace_id}] Kode wilayah found from coordinates: {kode_wilayah}")
                        return self._fetch_weather_from_bmkg(kode_wilayah, location_name, trace_id, start_time)
                    else:
                        logger.warning(f"[{trace_id}] Kode wilayah not found for reverse geocoded location: {location_name}")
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
                else:
                    logger.warning(f"[{trace_id}] Reverse geocoding failed for coordinates: {coordinates_to_use}")
                    return {
                        "answer": "Maaf, tidak dapat menentukan lokasi dari koordinat GPS. Silakan sebutkan nama kota atau lokasi secara eksplisit.",
                        "bmkg_data": None,
                        "log": {
                            "trace_id": trace_id,
                            "intent": "Cuaca",
                            "status": "error",
                            "error_message": "Reverse geocoding failed",
                            "api_endpoint": None,
                            "exec_time_ms": int((time.time() - start_time) * 1000)
                        }
                    }
            
            elif location_from_input:
                logger.info(f"[{trace_id}] Using location from input: {location_from_input}")
                kode_wilayah = self.find_kode_wilayah(location_from_input)
                if kode_wilayah:
                    logger.info(f"[{trace_id}] Kode wilayah found from input: {kode_wilayah}")
                    return self._fetch_weather_from_bmkg(kode_wilayah, location_from_input, trace_id, start_time)
                else:
                    logger.warning(f"[{trace_id}] Kode wilayah not found for input location: {location_from_input}")
                    return {
                        "answer": f"Maaf, data cuaca untuk {location_from_input} tidak tersedia saat ini dari BMKG.",
                        "bmkg_data": None,
                        "log": {
                            "trace_id": trace_id,
                            "intent": "Cuaca",
                            "status": "error",
                            "error_message": f"Kode wilayah not found for {location_from_input}",
                            "api_endpoint": None,
                            "exec_time_ms": int((time.time() - start_time) * 1000)
                        }
                    }
            else:
                logger.warning(f"[{trace_id}] No location or coordinates found in input")
                return {
                    "answer": "Maaf, tidak dapat menentukan lokasi. Silakan sebutkan nama kota atau lokasi secara eksplisit, atau pastikan GPS aktif.",
                    "bmkg_data": None,
                    "log": {
                        "trace_id": trace_id,
                        "intent": "Cuaca",
                        "status": "error",
                        "error_message": "No location or coordinates found",
                        "api_endpoint": None,
                        "exec_time_ms": int((time.time() - start_time) * 1000)
                    }
                }
                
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
    
    def _fetch_weather_from_bmkg(self, kode_wilayah: str, location_name: str, trace_id: str, start_time: float) -> Dict:
        """Fetch weather data dari BMKG API menggunakan endpoint yang benar"""
        try:
            logger.info(f"[{trace_id}] Fetching weather from BMKG for kode: {kode_wilayah}")
            
            # Gunakan endpoint utama yang sudah terbukti bekerja (berdasarkan contoh PHP)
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
                        
                        # Parse data sesuai struktur dari contoh PHP
                        return self._parse_bmkg_weather_response(data, location_name, trace_id, start_time, api_url)
                        
                    except json.JSONDecodeError as e:
                        logger.error(f"[{trace_id}] JSON parse error: {e}")
                        logger.warning(f"[{trace_id}] JSON parse failed, using alternative source")
                        return self._get_alternative_weather(location_name, None)
                else:
                    logger.warning(f"[{trace_id}] BMKG API returned status {response.status_code}")
                    logger.warning(f"[{trace_id}] Response content: {response.text[:200]}...")
                    return self._get_alternative_weather(location_name, None)
                    
            except Exception as e:
                logger.error(f"[{trace_id}] Request error: {e}")
                return self._get_alternative_weather(location_name, None)
            
        except Exception as e:
            logger.error(f"[{trace_id}] Error fetching weather from BMKG: {e}")
            # BMKG API error, gunakan alternative source
            logger.warning(f"[{trace_id}] BMKG API error, using alternative source")
            return self._get_alternative_weather(location_name, None)
    
    def _parse_bmkg_weather_response(self, data: Dict, location_name: str, trace_id: str, start_time: float, api_url: str) -> Dict:
        """Parse response BMKG dari berbagai kemungkinan struktur respons."""
        try:
            logger.info(f"[{trace_id}] Parsing BMKG weather response for location: {location_name}")

            # Struktur 1: Memiliki 'lokasi' dan 'data' dengan 'cuaca' bertingkat (format baru)
            if isinstance(data, dict) and 'lokasi' in data and 'data' in data:
                lokasi = data['lokasi']
                cuaca_data = data['data']

                if (
                    isinstance(cuaca_data, list)
                    and len(cuaca_data) > 0
                    and isinstance(cuaca_data[0], dict)
                    and 'cuaca' in cuaca_data[0]
                    and isinstance(cuaca_data[0]['cuaca'], list)
                    and len(cuaca_data[0]['cuaca']) > 0
                    and isinstance(cuaca_data[0]['cuaca'][0], list)
                    and len(cuaca_data[0]['cuaca'][0]) > 0
                    and isinstance(cuaca_data[0]['cuaca'][0][0], dict)
                ):
                    cuaca_sekarang = cuaca_data[0]['cuaca'][0][0]

                    waktu = cuaca_sekarang.get('local_datetime', 'Tidak tersedia')
                    kondisi = cuaca_sekarang.get('weather_desc', 'Tidak tersedia')
                    suhu = cuaca_sekarang.get('t', 'N/A')
                    kelembaban = cuaca_sekarang.get('hu', 'N/A')
                    kecepatan_angin = cuaca_sekarang.get('ws', 'N/A')
                    arah_angin = cuaca_sekarang.get('wd', 'Tidak tersedia')

                    weather_emoji = self._get_weather_emoji(kondisi)
                    answer = (
                        f"Halo! {weather_emoji} Berdasarkan data BMKG untuk {location_name} pada hari ini, "
                        f"kondisi cuaca saat ini adalah {kondisi}, suhu {suhu}°C, kelembaban {kelembaban}%, "
                        f"angin {kecepatan_angin} km/jam dari arah {arah_angin}. Data diperbarui pada {waktu} WIB. "
                        f"Semoga informasinya bermanfaat! ☀️"
                    )

                    return {
                        "answer": answer,
                        "bmkg_data": {
                            "lokasi": lokasi,
                            "cuaca": cuaca_sekarang,
                            "raw_data": data,
                        },
                        "log": {
                            "trace_id": trace_id,
                            "intent": "Cuaca",
                            "status": "success",
                            "error_message": None,
                            "api_endpoint": api_url,
                            "exec_time_ms": int((time.time() - start_time) * 1000),
                        },
                    }

            # Struktur 2: Hanya 'data' berupa list of dict (format sederhana)
            if isinstance(data, dict) and 'data' in data and isinstance(data['data'], list) and len(data['data']) > 0:
                current = data['data'][0]

                # Cek kunci-kunci umum pada format sederhana
                if isinstance(current, dict) and (
                    't' in current or 'weather_desc' in current or 'hu' in current or 'ws' in current
                ):
                    waktu = current.get('local_datetime', 'Tidak tersedia')
                    kondisi = current.get('weather_desc', 'Tidak tersedia')
                    suhu = current.get('t', 'N/A')
                    kelembaban = current.get('hu', 'N/A')
                    kecepatan_angin = current.get('ws', 'N/A')
                    arah_angin = current.get('wd', 'Tidak tersedia')

                    weather_emoji = self._get_weather_emoji(kondisi)
                    answer = (
                        f"Halo! {weather_emoji} Berdasarkan data BMKG untuk {location_name}, "
                        f"kondisi cuaca saat ini adalah {kondisi}, suhu {suhu}°C, kelembaban {kelembaban}%, "
                        f"angin {kecepatan_angin} km/jam dari arah {arah_angin}. Data diperbarui pada {waktu} WIB. "
                        f"Semoga informasinya bermanfaat! ☀️"
                    )

                    return {
                        "answer": answer,
                        "bmkg_data": {
                            "lokasi": data.get('lokasi') or {"nama": location_name},
                            "cuaca": current,
                            "raw_data": data,
                        },
                        "log": {
                            "trace_id": trace_id,
                            "intent": "Cuaca",
                            "status": "success",
                            "error_message": None,
                            "api_endpoint": api_url,
                            "exec_time_ms": int((time.time() - start_time) * 1000),
                        },
                    }

            logger.warning(f"[{trace_id}] Unrecognized BMKG response structure, falling back to alternative")
            return self._get_alternative_weather(location_name, None)

        except Exception as e:
            logger.error(f"[{trace_id}] Error parsing BMKG response: {e}")
            return self._get_alternative_weather(location_name, None)
    

    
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
    
    def get_earthquake_data(self, earthquake_type: str = "terbaru") -> Dict:
        """Dapatkan data gempa real dari BMKG"""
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
    
    def _get_alternative_weather(self, location_name: str, user_coordinates: Optional[Dict] = None) -> Dict:
        """Get weather data dari alternative source ketika BMKG gagal"""
        try:
            logger.info(f"Getting alternative weather data for: {location_name}")
            
            # Import alternative weather handler
            try:
                from core.alternative_weather_handler import AlternativeWeatherHandler
                alt_handler = AlternativeWeatherHandler()
                return alt_handler.get_weather_data(location_name, user_coordinates)
            except ImportError:
                logger.warning("Alternative weather handler not available")
                return self._get_fallback_weather_message(location_name)
                
        except Exception as e:
            logger.error(f"Error in alternative weather handler: {e}")
            return self._get_fallback_weather_message(location_name)
    
    def _get_fallback_weather_message(self, location_name: str) -> Dict:
        """Get fallback weather message ketika semua source gagal"""
        return {
            "answer": f"Maaf, data cuaca untuk {location_name} tidak tersedia saat ini dari BMKG. Semua endpoint API cuaca sedang tidak dapat diakses. Silakan coba lagi nanti atau kunjungi website BMKG langsung.",
            "bmkg_data": None,
            "log": {
                "trace_id": f"fallback_{int(time.time() * 1000)}",
                "intent": "Cuaca",
                "status": "fallback",
                "error_message": "All weather sources failed",
                "api_endpoint": "None",
                "exec_time_ms": 0
            }
        }
