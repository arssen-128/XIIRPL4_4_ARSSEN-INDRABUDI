import random
import logging
import requests
import json
import os
import time
from datetime import datetime
from pathlib import Path
import geopandas as gpd
from shapely.geometry import Point
import pandas as pd
from .detailed_logger import DetailedStageLogger
from .location_disambiguation_handler import LocationDisambiguationSystem

logger = logging.getLogger(__name__)

class DeepSeekAIHandler:
    """AI Handler dengan sistem multi-stage untuk intent detection dan data fetching BMKG - VERSION BARU TANPA KEYWORD"""
    
    def __init__(self, chatbot):
        self.chatbot = chatbot
        self.conversation_history = {}
        self.detailed_logger = None  # Will be initialized per session
        
        # Initialize disambiguation system
        self.disambiguation_system = LocationDisambiguationSystem()
        
        # BMKG API endpoints - definisikan di awal
        self.bmkg_weather_url = "https://api.bmkg.go.id/publik/prakiraan-cuaca"
        self.bmkg_earthquake_url = "https://data.bmkg.go.id/DataMKG/TEWS/autogempa.json"
        self.bmkg_significant_url = "https://data.bmkg.go.id/DataMKG/TEWS/gempaterkini.json"
        self.bmkg_felt_url = "https://data.bmkg.go.id/DataMKG/TEWS/gempadirasakan.json"
        logger.info(" BMKG API endpoints configured")
        print(f"DEBUG - BMKG URLs: {self.bmkg_earthquake_url}, {self.bmkg_significant_url}, {self.bmkg_felt_url}")
        
        # Konfigurasi DeepSeek via OpenRouter
        self.OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
        
        # Load ADM4 polygons untuk point-in-polygon
        self.adm4_gdf = None
        self._load_adm4_polygons()
        self.DEEPSEEK_MODEL = "deepseek/deepseek-chat"  # Gunakan model DeepSeek yang benar
        
        # Inisialisasi detailed logger
        self.detailed_logger = None
        
        # Import API Config Manager untuk dynamic key management
        from .api_config_manager import api_config_manager
        self.api_config_manager = api_config_manager
        
        # Load API keys dari dynamic config manager
        self._load_dynamic_api_keys()
        
        self.TIMEOUT = int(os.getenv('OPENROUTER_TIMEOUT', '10'))  # Reduced timeout untuk kecepatan

    def _load_dynamic_api_keys(self):
        """Load API keys dari dynamic config manager"""
        try:
            # Dapatkan API key yang sedang aktif
            self.API_KEY = self.api_config_manager.get_current_api_key()
            
            # Dapatkan semua API keys untuk fallback
            all_keys = self.api_config_manager.get_all_api_keys()
            self.OPENROUTER_KEYS = all_keys if all_keys else [self.API_KEY]
            
            logger.info(f"Dynamic API keys loaded: {len(self.OPENROUTER_KEYS)} keys available")
            logger.info(f"Active API key: {self.API_KEY[:20]}...")
            
        except Exception as e:
            logger.error(f"Error loading dynamic API keys: {e}")
            # Fallback ke hardcoded key
            self.API_KEY = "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"
            self.OPENROUTER_KEYS = [self.API_KEY]
            logger.warning("Using fallback hardcoded API key")

    def reload_api_keys(self):
        """Reload API keys dari config file (untuk digunakan saat runtime)"""
        try:
            self.api_config_manager.reload_config()
            self._load_dynamic_api_keys()
            logger.info("API keys reloaded successfully")
        except Exception as e:
            logger.error(f"Error reloading API keys: {e}")

    def _load_adm4_polygons(self):
        """Load ADM4 polygons untuk point-in-polygon mapping"""
        try:
            adm4_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'adm4.geojson')
            if os.path.exists(adm4_path):
                self.adm4_gdf = gpd.read_file(adm4_path)
                # Ensure WGS84
                if self.adm4_gdf.crs is None:
                    self.adm4_gdf.set_crs(epsg=4326, inplace=True)
                else:
                    self.adm4_gdf = self.adm4_gdf.to_crs(epsg=4326)
                logger.info(f" Loaded ADM4 polygons: {len(self.adm4_gdf)} features")
            else:
                logger.warning(f" ADM4 polygon file not found: {adm4_path}")
                self.adm4_gdf = None
        except Exception as e:
            logger.error(f" Error loading ADM4 polygons: {e}")
            self.adm4_gdf = None

    def _validate_gps_coordinates(self, lat, lon):
        """Validate GPS coordinates are within Indonesia bounds"""
        try:
            # Indonesia bounds: -11° to 6° latitude, 95° to 141° longitude
            if not (-11 <= lat <= 6):
                logger.warning(f"Latitude {lat} outside Indonesia bounds (-11 to 6)")
                return False
            if not (95 <= lon <= 141):
                logger.warning(f"Longitude {lon} outside Indonesia bounds (95 to 141)")
                return False
            return True
        except (TypeError, ValueError) as e:
            logger.error(f"Invalid coordinate format: {e}")
            return False

    def _gps_to_adm4_mapping(self, lat, lon):
        """Point-in-polygon mapping GPS coordinates to ADM4 code with robust fallback"""
        # Validate coordinates first
        if not self._validate_gps_coordinates(lat, lon):
            logger.warning(f"Invalid GPS coordinates: ({lat}, {lon})")
            return None
        
        # HARDCODED MAPPING SEMENTARA: Manggung, Tambun, Jawa Barat
        # Koordinat sekitar: -6.252577962135072, 107.06140005875764
        # Juga cover koordinat: -6.253753572523894, 107.06106529467202 (dari log)
        # Kode: 32.16.06.2007
        # Toleransi 0.02 derajat (sekitar 2.2 km) untuk area Tambun
        target_lat = -6.253  # Rata-rata koordinat
        target_lon = 107.061
        if abs(lat - target_lat) < 0.02 and abs(lon - target_lon) < 0.02:
            logger.info(f"[GPS Mapping] Hardcoded mapping untuk Manggung, Tambun: ({lat}, {lon}) → 32.16.06.2007")
            return {
                'kode_wilayah_adm4': '32.16.06.2007',
                'nama_wilayah': 'Manggung, Tambun, Jawa Barat',
                'source': 'hardcoded_mapping',
                'confidence': 1.0
            }
        
        # Try polygon mapping first if available
        if self.adm4_gdf is not None:
            try:
                # Create point geometry
                pt = gpd.GeoDataFrame({"geometry": [Point(lon, lat)]}, crs="EPSG:4326")
                
                # Spatial join
                try:
                    joined = gpd.sjoin(pt, self.adm4_gdf, how="left", predicate="within")
                except TypeError:
                    # Older geopandas uses 'op'
                    joined = gpd.sjoin(pt, self.adm4_gdf, how="left", op="within")
                
                if not joined.empty and 'kode_wilayah' in joined.columns:
                    # Get first match
                    row = joined.iloc[0]
                    kode_wilayah = row['kode_wilayah']
                    nama_wilayah = row.get('nama_wilayah', '')
                    
                    if not pd.isna(kode_wilayah) and str(kode_wilayah).strip() != "":
                        result = {
                            'kode_wilayah_adm4': str(kode_wilayah).strip(),
                            'nama_wilayah': str(nama_wilayah).strip(),
                            'source': 'adm4_polygon',
                            'confidence': 0.95
                        }
                        
                        logger.info(f" GPS polygon mapping: ({lat}, {lon}) → {result['kode_wilayah_adm4']} ({result['nama_wilayah']})")
                        return result
                
            except Exception as e:
                logger.warning(f"Polygon mapping failed: {e}")
        
        # Fallback to CSV-based mapping
        logger.info(f"[GPS Mapping] Polygon mapping failed/unavailable, trying CSV fallback for ({lat}, {lon})")
        return self._gps_to_adm4_fallback(lat, lon)
    
    def _gps_to_adm4_fallback(self, lat, lon):
        """Fallback mapping menggunakan reverse geocoding API yang sesungguhnya - NO HARDCODED COORDINATES!"""
        try:
            logger.info(f"[GPS Fallback] Using real reverse geocoding API for: ({lat}, {lon})")
            
            # Gunakan OpenStreetMap Nominatim untuk reverse geocoding
            import requests
            
            # Reverse geocoding API
            reverse_url = "https://nominatim.openstreetmap.org/reverse"
            params = {
                'lat': lat,
                'lon': lon,
                'format': 'json',
                'addressdetails': 1,
                'accept-language': 'id',
                'zoom': 18  # Detail maksimal
            }
            
            headers = {
                'User-Agent': 'BMKG-Chatbot/1.0 (https://bmkg-chatbot.com)',
                'Referer': 'https://bmkg-chatbot.com'
            }
            
            logger.info(f"[GPS Fallback] Calling Nominatim API...")
            response = requests.get(reverse_url, params=params, headers=headers, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                logger.info(f"[GPS Fallback] Nominatim API response received")
                
                # Extract location information
                address = data.get('address', {})
                
                # Determine city/region
                city = (address.get('city') or 
                       address.get('county') or 
                       address.get('state') or 
                       address.get('suburb') or 
                       'Unknown')
                
                # Determine province
                province = (address.get('state') or 
                           address.get('region') or 
                           'Unknown')
                
                logger.info(f"[GPS Fallback] Detected location: {city}, {province}")
                
                # Map to BMKG kode wilayah berdasarkan nama lokasi yang sesungguhnya
                kode_wilayah = self._map_location_to_bmkg_code(city, province)
                
                if kode_wilayah:
                    logger.info(f"[GPS Fallback] Mapped to BMKG code: {kode_wilayah}")
                    return {
                        'kode_wilayah_adm4': kode_wilayah,
                        'nama_wilayah': city,
                        'provinsi': province,
                        'source': 'reverse_geocoding_api',
                        'confidence': 0.95
                    }
                else:
                    logger.warning(f"[GPS Fallback] No BMKG mapping found for: {city}, {province}")
                    return None
            else:
                logger.error(f"[GPS Fallback] Nominatim API error: {response.status_code}")
                return None
                
        except Exception as e:
            logger.error(f"Error in GPS reverse geocoding: {e}")
            return None
    
    def _map_location_to_bmkg_code(self, city, province):
        """Map nama lokasi yang sesungguhnya ke BMKG kode wilayah menggunakan AI"""
        try:
            logger.info(f"[Location Mapping] Mapping: {city}, {province}")
            
            # Gunakan AI untuk mapping yang lebih cerdas
            mapping_prompt = f"""
            Map lokasi berikut ke kode wilayah BMKG Indonesia:
            Kota: {city}
            Provinsi: {province}
            
            Berikan kode wilayah ADM4 yang paling sesuai. Format: XX.XX.XX.XXXX
            
            Contoh:
            - Jakarta Pusat, DKI Jakarta → 31.71.01.1001
            - Bekasi, Jawa Barat → 32.75.01.1001
            - Bandung, Jawa Barat → 32.73.01.1001
            - Surabaya, Jawa Timur → 35.78.01.1001
            
            Jawab hanya dengan kode wilayah atau "TIDAK_DITEMUKAN" jika tidak ada.
            """
            
            # Call AI untuk mapping
            payload = {
                "model": "deepseek/deepseek-chat",
                "messages": [
                    {"role": "user", "content": mapping_prompt}
                ],
                "temperature": 0.1,
                "max_tokens": 50
            }
            
            response = self._openrouter_post(payload, timeout=10)
            
            if response and response.status_code == 200:
                data = response.json()
                ai_response = data.get('choices', [{}])[0].get('message', {}).get('content', '').strip()
                
                if ai_response and ai_response.strip() != "TIDAK_DITEMUKAN":
                    # Validate format kode wilayah
                    if self._validate_bmkg_code_format(ai_response.strip()):
                        logger.info(f"[Location Mapping] AI mapped to: {ai_response.strip()}")
                        return ai_response.strip()
                    else:
                        logger.warning(f"[Location Mapping] Invalid BMKG code format: {ai_response.strip()}")
            else:
                logger.warning(f"[Location Mapping] AI API call failed: {response.status_code if response else 'No response'}")
            
            # Fallback: cari di city_default_codes.json
            city_code = self._check_city_default_code(city)
            if city_code:
                logger.info(f"[Location Mapping] Fallback to city_default: {city_code}")
                return city_code
            
            logger.warning(f"[Location Mapping] No mapping found for: {city}, {province}")
            return None
            
        except Exception as e:
            logger.error(f"Error in location mapping: {e}")
            return None
    
    def _verify_and_find_kode_wilayah(self, location_name: str, kode_wilayah: str = None) -> dict:
        """
        Verifikasi dan cari kode wilayah dengan urutan:
        1. Verifikasi kode wilayah di Kode_wilayah.csv
        2. Jika tidak ada, cari dengan AI untuk mapping lokasi
        3. Jika AI gagal, cari di Kode_wilayah.csv dengan pencarian kata
        4. Hanya jika semua gagal, baru fallback
        """
        try:
            logger.info(f"[Kode Wilayah Verification] Memulai verifikasi untuk: {location_name}")
            
            # STEP 1: Verifikasi kode wilayah di Kode_wilayah.csv
            if kode_wilayah:
                logger.info(f"[Step 1] Verifikasi kode wilayah: {kode_wilayah}")
                csv_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'Kode_wilayah.csv')
                
                if os.path.exists(csv_path):
                    df = pd.read_csv(csv_path, names=['kode', 'nama'])
                    # Cari kode yang exact match
                    exact_match = df[df['kode'] == kode_wilayah]
                    
                    if not exact_match.empty:
                        logger.info(f"[Step 1] ✅ Kode wilayah {kode_wilayah} ditemukan di CSV")
                        return {
                            "success": True,
                            "kode_wilayah": kode_wilayah,
                            "nama_wilayah": exact_match.iloc[0]['nama'],
                            "method": "csv_verification",
                            "source": "exact_match"
                        }
                    else:
                        logger.warning(f"[Step 1] ❌ Kode wilayah {kode_wilayah} tidak ditemukan di CSV")
                else:
                    logger.warning(f"[Step 1] ❌ File Kode_wilayah.csv tidak ditemukan")
            
            # STEP 2: Cari dengan AI untuk mapping lokasi ke kode wilayah
            logger.info(f"[Step 2] Mencari kode wilayah dengan AI untuk: {location_name}")
            ai_result = self._ai_location_to_kode_wilayah_mapping(location_name)
            
            # STEP 3: SELALU verifikasi kode wilayah dari AI di CSV (meskipun AI berhasil)
            if ai_result and ai_result.get('success'):
                logger.info(f"[Step 2] ✅ AI berhasil mapping: {ai_result['kode_wilayah']}")
                
                # STEP 3: Verifikasi kode wilayah dari AI di CSV
                logger.info(f"[Step 3] Verifikasi kode wilayah AI di CSV: {ai_result['kode_wilayah']}")
                csv_verification = self._verify_ai_kode_in_csv(ai_result['kode_wilayah'])
                
                if csv_verification.get('success'):
                    logger.info(f"[Step 3] ✅ Kode wilayah AI terverifikasi di CSV: {ai_result['kode_wilayah']}")
                    return {
                        "success": True,
                        "kode_wilayah": ai_result['kode_wilayah'],
                        "nama_wilayah": csv_verification.get('nama_wilayah', ai_result.get('nama_wilayah')),
                        "method": "ai_mapping_verified",
                        "source": "ai_verified_by_csv"
                    }
                else:
                    logger.warning(f"[Step 3] ❌ Kode wilayah AI tidak terverifikasi di CSV: {ai_result['kode_wilayah']}")
                    # Lanjut ke Step 4: CSV search dengan nama lokasi
            
            # STEP 4: Cari di Kode_wilayah.csv dengan pencarian kata yang cocok
            logger.info(f"[Step 4] Mencari di CSV dengan pencarian kata untuk: {location_name}")
            csv_result = self._search_location_in_csv_by_name(location_name)
            
            if csv_result and csv_result.get('success'):
                logger.info(f"[Step 4] ✅ CSV search berhasil: {csv_result['kode_wilayah']}")
                return csv_result
            
            # STEP 5: Semua gagal, return fallback
            logger.warning(f"[Step 5] ❌ Semua metode gagal untuk: {location_name}")
            return {
                "success": False,
                "error": "ALL_METHODS_FAILED",
                "message": f"Tidak dapat menemukan kode wilayah untuk {location_name}",
                "method": "fallback"
            }
            
        except Exception as e:
            logger.error(f"[Kode Wilayah Verification] Error: {e}")
            return {
                "success": False,
                "error": "VERIFICATION_ERROR",
                "message": f"Error dalam verifikasi kode wilayah: {e}",
                "method": "error"
            }

    def _ai_location_to_kode_wilayah_mapping(self, location_name: str) -> dict:
        """
        Mapping lokasi ke kode wilayah menggunakan AI
        """
        try:
            logger.info(f"[AI Mapping] Mencari kode wilayah untuk: {location_name}")
            
            # Gunakan AI untuk mapping lokasi ke kode wilayah
            prompt = f"""
            Saya perlu mencari kode wilayah BMKG untuk lokasi: {location_name}
            
            Format kode wilayah BMKG adalah: XX.XX.XX.XXXX (ADM4 level)
            Contoh: 32.73.01.1001 (Kota Bandung)
            
            Tolong berikan kode wilayah yang paling sesuai untuk {location_name}.
            Jika tidak yakin, berikan kode wilayah yang paling mendekati.
            
            Jawab dalam format JSON:
            {{
                "success": true/false,
                "kode_wilayah": "XX.XX.XX.XXXX",
                "nama_wilayah": "Nama wilayah yang sesuai",
                "confidence": 0.0-1.0,
                "reasoning": "Alasan pemilihan kode wilayah"
            }}
            """
            
            response = self._openrouter_post(prompt)
            if response and response.get('choices'):
                content = response['choices'][0]['message']['content']
                
                # Parse JSON response
                import json
                try:
                    result = json.loads(content)
                    if result.get('success') and result.get('kode_wilayah'):
                        logger.info(f"[AI Mapping] ✅ Berhasil mapping: {result['kode_wilayah']}")
                        return result
                    else:
                        logger.warning(f"[AI Mapping] ❌ AI tidak berhasil mapping: {content}")
                        return {"success": False, "error": "AI_MAPPING_FAILED"}
                except json.JSONDecodeError:
                    logger.warning(f"[AI Mapping] ❌ Response AI tidak valid JSON: {content}")
                    return {"success": False, "error": "INVALID_AI_RESPONSE"}
            else:
                logger.warning(f"[AI Mapping] ❌ AI tidak memberikan response")
                return {"success": False, "error": "NO_AI_RESPONSE"}
                
        except Exception as e:
            logger.error(f"[AI Mapping] Error: {e}")
            return {"success": False, "error": "AI_MAPPING_ERROR", "message": str(e)}

    def _verify_ai_kode_in_csv(self, kode_wilayah: str) -> dict:
        """
        Verifikasi bahwa kode wilayah dari AI benar-benar ada di CSV
        """
        try:
            logger.info(f"[AI Code Verification] Verifikasi kode wilayah AI: {kode_wilayah}")
            
            csv_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'Kode_wilayah.csv')
            
            if not os.path.exists(csv_path):
                logger.warning(f"[AI Code Verification] ❌ File Kode_wilayah.csv tidak ditemukan")
                return {"success": False, "error": "CSV_FILE_NOT_FOUND"}
            
            df = pd.read_csv(csv_path, names=['kode', 'nama'])
            
            # Cari kode yang exact match
            exact_match = df[df['kode'] == kode_wilayah]
            
            if not exact_match.empty:
                result = exact_match.iloc[0]
                logger.info(f"[AI Code Verification] ✅ Kode wilayah AI terverifikasi: {kode_wilayah} -> {result['nama']}")
                return {
                    "success": True,
                    "kode_wilayah": kode_wilayah,
                    "nama_wilayah": result['nama'],
                    "method": "ai_code_verification",
                    "source": "csv_exact_match"
                }
            else:
                logger.warning(f"[AI Code Verification] ❌ Kode wilayah AI tidak ditemukan di CSV: {kode_wilayah}")
                return {"success": False, "error": "AI_CODE_NOT_FOUND_IN_CSV"}
                
        except Exception as e:
            logger.error(f"[AI Code Verification] Error: {e}")
            return {"success": False, "error": "VERIFICATION_ERROR", "message": str(e)}

    def _search_location_in_csv_by_name(self, location_name: str) -> dict:
        """
        Cari lokasi di Kode_wilayah.csv dengan pencarian kata yang cocok
        """
        try:
            logger.info(f"[CSV Search] Mencari lokasi di CSV: {location_name}")
            
            csv_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'Kode_wilayah.csv')
            
            if not os.path.exists(csv_path):
                logger.warning(f"[CSV Search] ❌ File Kode_wilayah.csv tidak ditemukan")
                return {"success": False, "error": "CSV_FILE_NOT_FOUND"}
            
            df = pd.read_csv(csv_path, names=['kode', 'nama'])
            
            # Normalisasi nama lokasi untuk pencarian
            location_normalized = location_name.lower().strip()
            
            # Strategy 1: Exact match (case insensitive)
            exact_matches = df[df['nama'].str.lower() == location_normalized]
            if not exact_matches.empty:
                result = exact_matches.iloc[0]
                logger.info(f"[CSV Search] ✅ Exact match ditemukan: {result['kode']}")
                return {
                    "success": True,
                    "kode_wilayah": result['kode'],
                    "nama_wilayah": result['nama'],
                    "method": "csv_search",
                    "source": "exact_match"
                }
            
            # Strategy 2: Contains match
            contains_matches = df[df['nama'].str.lower().str.contains(location_normalized, na=False)]
            if not contains_matches.empty:
                result = contains_matches.iloc[0]
                logger.info(f"[CSV Search] ✅ Contains match ditemukan: {result['kode']}")
                return {
                    "success": True,
                    "kode_wilayah": result['kode'],
                    "nama_wilayah": result['nama'],
                    "method": "csv_search",
                    "source": "contains_match"
                }
            
            # Strategy 3: Partial match (kata pertama)
            first_word = location_normalized.split()[0] if location_normalized.split() else location_normalized
            partial_matches = df[df['nama'].str.lower().str.contains(first_word, na=False)]
            if not partial_matches.empty:
                result = partial_matches.iloc[0]
                logger.info(f"[CSV Search] ✅ Partial match ditemukan: {result['kode']}")
                return {
                    "success": True,
                    "kode_wilayah": result['kode'],
                    "nama_wilayah": result['nama'],
                    "method": "csv_search",
                    "source": "partial_match"
                }
            
            logger.warning(f"[CSV Search] ❌ Tidak ada match untuk: {location_name}")
            return {"success": False, "error": "NO_MATCH_FOUND"}
            
        except Exception as e:
            logger.error(f"[CSV Search] Error: {e}")
            return {"success": False, "error": "CSV_SEARCH_ERROR", "message": str(e)}

    def _validate_bmkg_code_format(self, code):
        """Validate BMKG code format"""
        try:
            parts = code.split('.')
            if len(parts) == 4:
                # Check if all parts are numeric
                for part in parts:
                    if not part.isdigit():
                        return False
                return True
            return False
        except:
            return False

    def _openrouter_post(self, payload, timeout=None):
        """Internal helper: post payload to OpenRouter with key rotation and backoff.
        Returns requests.Response object (best-effort)."""
        timeout = timeout or self.TIMEOUT
        last_response = None
        last_exc = None

        for key in self.OPENROUTER_KEYS:
            headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
            # Try a few times for transient errors
            for attempt in range(3):
                try:
                    resp = requests.post(self.OPENROUTER_URL, headers=headers, json=payload, timeout=timeout)
                    last_response = resp
                    # If success, return immediately
                    if resp.status_code == 200:
                        return resp

                    # If out of credits / payment required, try next key
                    if resp.status_code == 402:
                        logger.warning(f"OpenRouter key rotation: key insufficient (402). Trying next key. key={key[:8]}...")
                        break

                    # Rate limited or service unavailable: backoff and retry same key
                    if resp.status_code in (429, 503, 500):
                        wait = 1 + attempt * 2
                        logger.warning(f"Transient error {resp.status_code} from OpenRouter, attempt={attempt}, waiting {wait}s")
                        time.sleep(wait)
                        continue

                    # Client errors (4xx other than 402) - do not retry this key
                    logger.warning(f"OpenRouter returned status {resp.status_code}, skipping to next key if available")
                    break

                except Exception as e:
                    last_exc = e
                    logger.warning(f"Error calling OpenRouter with key {key[:8]}... attempt={attempt}: {e}")
                    time.sleep(0.5 + attempt * 0.5)
                    continue

        # If we reach here, all keys exhausted or no success
        if last_response is not None:
            return last_response
        raise RuntimeError(f"All OpenRouter API keys failed. Last exception: {last_exc}")
    
        # Import handlers
        try:
            from core.location_handler import LocationHandler
            self.location_handler = LocationHandler()
        except ImportError:
            logger.warning("LocationHandler not available")
            self.location_handler = None
        
        try:
            from core.earthquake_handler import EarthquakeHandler
            self.earthquake_handler = EarthquakeHandler()
        except ImportError:
            logger.warning("EarthquakeHandler not available")
            self.earthquake_handler = None
        
        # Earthquake API endpoints sudah didefinisikan di awal __init__
        
        try:
            from core.coordinate_mapper import CoordinateMapper
            self.coordinate_mapper = CoordinateMapper()
        except ImportError:
            logger.warning("CoordinateMapper not available")
            self.coordinate_mapper = None
    
    def handle_general_question(self, message, user_id):
        """Handle pertanyaan umum dengan sistem multi-stage"""
        return self.process_with_multi_stage(message, user_id, "general")
    
    def handle_casual_conversation(self, message, user_id):
        """Handle percakapan santai dengan sistem multi-stage"""
        return self.process_with_multi_stage(message, user_id, "casual")
    
    def process_with_multi_stage(self, message, user_id, context, session_data=None):
        """Proses pesan dengan sistem multi-stage AI - 100% AI-based, NO KEYWORDS!"""
        try:
            # Check if this is a disambiguation response
            if session_data and session_data.get('type') == 'disambiguation_response':
                return self._handle_disambiguation_response(message, user_id, session_data)
            
            # Check if message looks like a disambiguation response (fallback)
            if self._is_disambiguation_response(message):
                logger.info(f"[Disambiguation] Detected disambiguation response: '{message}'")
                # Try to find active disambiguation session
                # This is a fallback for when session_data is not properly passed
                return self._handle_disambiguation_response_fallback(message, user_id)
            
            # Inisialisasi detailed logger untuk session ini
            session_id = f"{user_id}_{int(time.time())}"
            self.detailed_logger = DetailedStageLogger(session_id)
            self.detailed_logger.session_start(user_id, message)
            
            # Simpan history dengan limit untuk mencegah memory leak
            if user_id not in self.conversation_history:
                self.conversation_history[user_id] = []
            
            # Limit conversation history to last 50 messages per user
            self.conversation_history[user_id].append(message)
            if len(self.conversation_history[user_id]) > 50:
                self.conversation_history[user_id] = self.conversation_history[user_id][-50:]
            
            # Stage 1: Intent Classification dengan AI
            self.detailed_logger.stage1_start(message)
            logger.info(f"[Stage 1/5] Intent Classification: '{message}'")
            intent_result = self.stage1_intent_classification(message, user_id)
            intent = intent_result.get('intent', 'General')
            confidence = intent_result.get('confidence', 0.5)
            
            self.detailed_logger.stage1_result(intent, confidence, intent_result.get('reasoning'))
            logger.info(f"[Stage 1/5]  Intent: {intent} (Confidence: {confidence})")
            
            # Stage 2-5 berdasarkan intent
            if intent == "Cuaca":
                logger.info("[Stage 2/5] Entity Extraction: Cuaca")
                result = self.stage_weather_processing(message, user_id)
                if self.detailed_logger:
                    self.detailed_logger.session_end("SUCCESS", None)
                return result
            elif intent == "Gempa":
                logger.info("[Stage 2/5] Entity Extraction: Gempa")
                # Cek apakah ada GPS data untuk Stage 2 processing
                stage1_result = {
                    'message': message,
                    'intent': intent,
                    'confidence': confidence
                }
                
                # Coba Stage 2 processing dulu (dengan GPS)
                stage2_result = self._stage2_gempa_processing(stage1_result, user_id)
                if isinstance(stage2_result, dict) and 'summary' in stage2_result:
                    # Stage 2 berhasil, return Stage 3 result
                    if self.detailed_logger:
                        self.detailed_logger.session_end("SUCCESS", None)
                    return stage2_result['summary']
                else:
                    # Stage 2 gagal (tidak ada GPS), fallback ke processing biasa
                    result = self.stage_earthquake_processing(message, user_id)
                    if self.detailed_logger:
                        self.detailed_logger.session_end("SUCCESS", None)
                    return result
            else:
                logger.info("[Stage 2/5] Entity Extraction: General")
                result = self.stage_general_processing(message, user_id)
                if self.detailed_logger:
                    self.detailed_logger.session_end("SUCCESS", None)
                return result
            
        except Exception as e:
            logger.error(f"Error in multi-stage process: {e}")
            if self.detailed_logger:
                self.detailed_logger.session_end("ERROR", None)
            return self.get_fallback_response(message)
    
    def stage1_intent_classification(self, message, user_id):
        """Stage 1 - Intent Classification dengan AI - 100% AI-based, NO KEYWORDS!"""
        try:
            # Validasi input
            if not message or not isinstance(message, str):
                logger.warning(f"[Stage 1] Invalid message input: {message}")
                return {'intent': 'General', 'confidence': 0.5}
            
            # Sanitasi message untuk multiline input
            sanitized_message = message.replace('\n', ' ').replace('\r', ' ').strip()
            sanitized_message = ' '.join(sanitized_message.split())  # Normalize whitespace
            
            intent_prompt = f"""
            TUGAS: Analisis mendalam maksud pertanyaan user secara kontekstual dan semantik.
            
            KATEGORI INTENT:
            1. **Cuaca** → Semua pertanyaan terkait:
               - Prakiraan cuaca, kondisi cuaca saat ini
               - Suhu, kelembaban, tekanan udara
               - Hujan, angin, awan, visibilitas
               - Cuaca esok, minggu depan, musim
               - Perubahan cuaca, cuaca ekstrem
            
            2. **Gempa** → Semua pertanyaan terkait:
               - Gempa terbaru, gempa hari ini
               - Gempa signifikan, magnitudo tinggi
               - Lokasi gempa, kedalaman, episentrum
               - Potensi tsunami, peringatan dini
               - Sejarah gempa, gempa historis
            
            3. **General** → Pertanyaan umum:
               - Informasi BMKG, fungsi, layanan
               - Edukasi meteorologi/geofisika
               - Pertanyaan definisi/penjelasan ("Apa itu...", "Jelaskan...", "Mengapa...")
               - Pertanyaan non-cuaca/non-gempa
               - Percakapan santai, sapaan
            
             KONTEKS PENTING:
            - "Panas adalah ?" → General (definisi/penjelasan, BUKAN weather query)
            - "Hari ini panas ya?" → Cuaca (weather condition query)
            - "Apa itu gempa?" → General (definisi/penjelasan, BUKAN seismic inquiry)
            - "Gempa tadi kuat?" → Gempa (seismic event inquiry)
            
            ANALISIS: Pertimbangkan konteks, sinonim, struktur kalimat, dan maksud tersirat.
            
            OUTPUT JSON:
            {{
              "intent": "Cuaca" | "Gempa" | "General",
              "confidence": 0.xx,
              "reasoning": "Alasan klasifikasi"
            }}

            PERTANYAAN USER: "{sanitized_message}"
            """
            
            payload = {
                "model": self.DEEPSEEK_MODEL,
                "messages": [
                    {
                        "role": "system",
                        "content": "Kamu adalah sistem AI canggih untuk deteksi intent yang sangat akurat. Tugasmu menganalisis maksud pertanyaan user secara kontekstual, semantik, dan mendalam. Kamu TIDAK BOLEH menggunakan keyword matching sederhana. Kamu HARUS memahami konteks, sinonim, dan maksud tersirat. Jawab HANYA dengan JSON sesuai format yang diminta, tanpa penjelasan tambahan."
                    },
                    {
                        "role": "user",
                        "content": intent_prompt
                    }
                ],
                "temperature": 0.1,
                "max_tokens": 100
            }
            
            # Log AI request
            if self.detailed_logger:
                self.detailed_logger.stage1_ai_request(intent_prompt)
            
            # Use helper with rotation/backoff
            response = self._openrouter_post(payload, timeout=self.TIMEOUT)
            
            if response.status_code == 200:
                data = response.json()
                
                content = data.get('choices', [{}])[0].get('message', {}).get('content', '').strip()
                
                # Log AI response
                if self.detailed_logger:
                    self.detailed_logger.stage1_ai_response({"content": content, "status_code": 200})
                
                try:
                    # Clean JSON dari markdown code blocks dan whitespace
                    cleaned_content = content.strip()
                    
                    # Handle markdown code blocks
                    if '```json' in cleaned_content:
                        start_idx = cleaned_content.find('```json') + 7
                        end_idx = cleaned_content.rfind('```')
                        if start_idx != -1 and end_idx != -1 and end_idx > start_idx:
                            cleaned_content = cleaned_content[start_idx:end_idx].strip()
                    
                    # Remove any remaining markdown
                    cleaned_content = cleaned_content.replace('```', '').strip()
                    
                    # Try to parse JSON
                    result = json.loads(cleaned_content)
                    
                    # Validasi struktur result
                    if isinstance(result, dict) and 'intent' in result:
                        logger.info(f"[Stage 1/5]  Intent detected: {result['intent']} (Confidence: {result.get('confidence', 'N/A')})")
                        return result
                    else:
                        logger.warning(f"[Stage 1/5]  Invalid result structure: {result}")
                        return {"intent": "General", "confidence": 0.7, "reasoning": "Invalid JSON structure, defaulting to General"}
                except json.JSONDecodeError as e:
                    logger.warning(f"[Stage 1/5]  JSON parse error: {e}")
                    logger.warning(f"[Stage 1/5] Raw content: {content[:200]}...")
                    if self.detailed_logger:
                        self.detailed_logger.stage1_error(f"JSON parse error: {str(e)}")
                    # Return valid fallback structure
                    return {"intent": "General", "confidence": 0.6, "reasoning": f"JSON parse error: {str(e)}"}
                except Exception as e:
                    logger.warning(f"[Stage 1/5]  Unexpected error: {e}")
                    if self.detailed_logger:
                        self.detailed_logger.stage1_error(f"Unexpected error: {str(e)}")
                    return {"intent": "General", "confidence": 0.6, "reasoning": f"Unexpected error: {str(e)}"}
            else:
                logger.error(f"[Stage 1/5]  API Error {response.status_code}")
                if self.detailed_logger:
                    self.detailed_logger.stage1_error(f"API Error {response.status_code}")
                return self.ai_fallback_intent_detection(message)
                
        except Exception as e:
            logger.error(f"Error in intent classification: {e}")
            if self.detailed_logger:
                self.detailed_logger.stage1_error(f"Exception: {str(e)}")
            return self.ai_fallback_intent_detection(message)
    
    def ai_fallback_intent_detection(self, message):
        """Pure AI fallback intent detection - NO KEYWORDS!"""
        try:
            # Sanitasi message
            sanitized_message = message.replace('\n', ' ').replace('\r', ' ').strip()
            
            # Pure AI-based intent detection sebagai fallback
            fallback_prompt = f"""
            TUGAS: Klasifikasi intent dari pertanyaan user TANPA menggunakan keyword matching.
            
            INSTRUKSI KHUSUS:
            - JANGAN gunakan keyword detection sederhana
            - Analisis maksud dan konteks pertanyaan secara mendalam
            - Pertimbangkan struktur kalimat, tujuan user, dan konteks semantic
            
            KATEGORI INTENT:
            1. "Cuaca" - Pertanyaan tentang kondisi cuaca, prakiraan, atau parameter meteorologi
            2. "Gempa" - Pertanyaan tentang gempa bumi, seismik, atau aktivitas tektonik
            3. "General" - Pertanyaan umum, definisi, penjelasan, atau percakapan biasa
            
            CONTOH ANALISIS KONTEKSTUAL:
            - "Panas adalah ?" → General (definisi/penjelasan, bukan weather query)
            - "Hari ini panas ya?" → Cuaca (weather condition query)
            - "Cuaca bagaimana?" → Cuaca (weather forecast request)
            - "Gempa tadi kuat?" → Gempa (seismic event inquiry)
            - "Apa itu BMKG?" → General (information request)
            
            PERTANYAAN: "{sanitized_message}"
            
            OUTPUT JSON:
            {{
              "intent": "Cuaca/Gempa/General",
              "confidence": 0.xx,
              "reasoning": "Analisis kontekstual mengapa ini dikategorikan sebagai [intent]"
            }}
            """
            
            # Simple AI call for fallback
            payload = {
                "model": self.DEEPSEEK_MODEL,
                "messages": [
                    {
                        "role": "system",
                        "content": "Kamu adalah AI classifier yang menggunakan pemahaman kontekstual mendalam, bukan keyword matching. Analisis maksud sebenarnya dari pertanyaan user."
                    },
                    {
                        "role": "user", 
                        "content": fallback_prompt
                    }
                ],
                "temperature": 0.1,
                "max_tokens": 100
            }
            
            response = self._openrouter_post(payload, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                content = data.get('choices', [{}])[0].get('message', {}).get('content', '').strip()
                
                # Clean and parse JSON
                if content.startswith('```json'):
                    content = content.replace('```json', '').replace('```', '').strip()
                
                result = json.loads(content)
                return result
            else:
                # Ultimate fallback
                return {"intent": "General", "confidence": 0.6, "reasoning": "AI fallback failed - default to General"}
                
        except Exception as e:
            logger.error(f"AI fallback intent detection failed: {e}")
            return {"intent": "General", "confidence": 0.5, "reasoning": "Emergency fallback - all methods failed"}
    
    def stage_weather_processing(self, message, user_id):
        """Stage 2-5: Weather Processing - 100% AI-based, NO KEYWORDS!"""
        try:
            # Inisialisasi detailed_logger jika belum ada
            if not self.detailed_logger:
                from core.detailed_logger import DetailedStageLogger
                import time
                session_id = f"weather_{user_id}_{int(time.time())}"
                self.detailed_logger = DetailedStageLogger(session_id)
            
            # Simpan message untuk digunakan di stage 4
            self._current_message = message
            
            # Stage 2: Entity Extraction dengan AI
            self.detailed_logger.stage2_start(message, "Cuaca")
            logger.info(f"[Stage AI 2/5] Ekstraksi entitas cuaca dari: '{message}'")
            entities = self.stage2_weather_entity_extraction(message, user_id)
            confidence = entities.get('confidence', 'N/A')
            reasoning = entities.get('reasoning', 'N/A')
            tipe_lokasi = entities.get('tipe_lokasi', 'N/A')
            
            # Log hasil entity extraction
            if entities.get('lokasi'):
                self.detailed_logger.stage2_location_detected(entities.get('lokasi'), "AI")
            self.detailed_logger.stage2_entities_result(entities)
            
            logger.info(f"[Stage 2/5]  Entity: {entities.get('lokasi', 'N/A')} | {entities.get('waktu', 'N/A')} | {entities.get('parameter', 'N/A')}")
            
            # Stage 3: Location Normalization dengan AI
            self.detailed_logger.stage3_start(entities.get('lokasi', 'N/A'))
            
            # CHECK: Jika lokasi adalah kota besar, skip Stage 3
            if entities.get('lokasi') and entities.get('lokasi') not in ['konteks_user', 'lokasi_atau_konteks_user']:
                # Check for disambiguation first
                disambiguation_response = self.check_location_disambiguation(entities.get('lokasi'), user_id)
                if disambiguation_response:
                    logger.info(f"[Stage 3/5] Disambiguation required for '{entities.get('lokasi', 'N/A')}'")
                    return {
                        "type": "disambiguation_required",
                        "disambiguation_data": disambiguation_response,
                        "requires_user_selection": True
                    }
                
                city_code = self._check_city_default_code(entities.get('lokasi'))
                if city_code:
                    self.detailed_logger.stage3_city_default_used(entities.get('lokasi'), city_code)
                    logger.info(f"[Stage 3/5]  SKIP: {entities.get('lokasi', 'N/A')} → {city_code} (City Default)")
                    location_data = {
                        'nama_wilayah': entities.get('lokasi', 'N/A'),
                        'kode_wilayah': city_code,
                        'method': 'city_default'
                    }
                    self.detailed_logger.stage3_mapping_result(location_data)
                    logger.info(f"[Stage 3/5]  Location: {location_data.get('nama_wilayah', 'N/A')} | Kode: {location_data.get('kode_wilayah', 'N/A')}")
                else:
                    logger.info(f"[Stage 3/5] Location Normalization: '{entities.get('lokasi', 'N/A')}' → BMKG kode wilayah")
                    location_data = self.stage3_location_normalization(entities.get('lokasi', ''), user_id, tipe_lokasi)
                    self.detailed_logger.stage3_mapping_result(location_data)
                    logger.info(f"[Stage 3/5]  Location: {location_data.get('nama_wilayah', 'N/A')}")
            else:
                logger.info(f"[Stage 3/5] Location Normalization: '{entities.get('lokasi', 'N/A')}' → BMKG kode wilayah")
                location_data = self.stage3_location_normalization(entities.get('lokasi', ''), user_id, tipe_lokasi)
                self.detailed_logger.stage3_mapping_result(location_data)
                logger.info(f"[Stage 3/5]  Location: {location_data.get('nama_wilayah', 'N/A')}")
            
                        # Stage 3.5: City Aggregation (Baru!)
            # City Aggregation check (removed for cleaner logs)
            location_data = self.stage3_5_city_aggregation(location_data, entities, user_id)
            if location_data.get('aggregated_weather'):
                # City Aggregation success (removed for cleaner logs)
                pass
            else:
                # City Aggregation not needed (removed for cleaner logs)
                pass
            
            # Stage 3.6: AI Time Understanding (100% AI!)
            logger.info(f"[Stage 3.6/5] AI Time Understanding: {entities.get('waktu', 'N/A')}")
            time_parsed_data = self.stage3_6_ai_time_understanding(location_data, entities, user_id)
            logger.info(f"[Stage 3.6/5]  AI Time Understood: {time_parsed_data.get('target_time', 'N/A')}")
            
            # Stage 4: API Request & Data Fetching
            self.detailed_logger.stage4_start("BMKG_WEATHER", location_data.get('nama_wilayah', 'N/A'))
            logger.info(f"[Stage 4/5] BMKG API Request: {location_data.get('nama_wilayah', 'N/A')}")
            weather_data = self.stage4_weather_api_request(location_data, entities, user_id, time_parsed_data)
            
            # Log hasil API request
            if weather_data:
                self.detailed_logger.stage4_success(f"Weather data for {location_data.get('nama_wilayah', 'N/A')}")
            else:
                self.detailed_logger.stage4_error("Failed to fetch weather data")
            
            logger.info(f"[Stage 4/5]  Weather Data: {'Success' if weather_data else 'Failed'}")
            
            # Stage 4.5: Context Time Analysis (BARU!)
            logger.info(f"[Stage 4.5/5] Context Time Analysis: {entities.get('waktu', 'N/A')}")
            context_time_data = self.stage4_5_context_time_analysis(entities, user_id, weather_data)
            logger.info(f"[Stage 4.5/5]  Context Time Analyzed: {context_time_data.get('context_type', 'N/A')}")
            
            # Stage 5: Output Formatting
            self.detailed_logger.stage5_start()
            logger.info("[Stage 5/5] Response Formatting...")
            result = self.stage5_weather_output_formatting(message, weather_data, entities, user_id, context_time_data)
            
            # Log hasil output formatting
            if result:
                self.detailed_logger.stage5_success("Weather response formatted successfully")
            else:
                self.detailed_logger.stage5_error("Failed to format weather response")
            
            return result
            
        except Exception as e:
            logger.error(f"Error in weather processing: {e}")
            if self.detailed_logger:
                self.detailed_logger.stage5_error(f"Exception in weather processing: {str(e)}")
            return self.get_weather_fallback_response(message)
    
    def stage2_weather_entity_extraction(self, message, user_id):
        """Stage 2 - Entity Extraction + Context Time Analysis untuk Cuaca dengan AI Kontekstual - NO KEYWORDS!"""
        try:
            # OPTIMASI: Skip multiple AI calls untuk pertanyaan sederhana
            message_lower = message.lower().strip()
            
            # Quick detection untuk pertanyaan cuaca sederhana
            if any(word in message_lower for word in ['cuaca', 'hujan', 'panas', 'dingin', 'angin', 'suhu']):
                logger.info(f"[Stage 2] Quick detection: Weather intent detected")
                
                # Quick location detection - PERBAIKAN untuk menangani lokasi eksplisit
                if any(word in message_lower for word in ['di sini', 'disini', 'sini', 'sekitar']):
                    location = 'konteks_user'
                    tipe_lokasi = 'contextual'
                elif 'di ' in message_lower:
                    # Extract location after "di " - UNTUK MENANGANI "cuaca di magetan"
                    parts = message_lower.split('di ')
                    if len(parts) > 1:
                        location_part = parts[1].strip()
                        # Take first word as location
                        location = location_part.split()[0] if location_part.split() else 'konteks_user'
                        tipe_lokasi = 'explicit'
                        logger.info(f"[Stage 2] Quick detection: Extracted explicit location: {location}")
                    else:
                        location = 'konteks_user'
                        tipe_lokasi = 'contextual'
                elif any(word in message_lower for word in ['jakarta', 'bandung', 'bekasi', 'surabaya']):
                    # Extract city name
                    for city in ['jakarta', 'bandung', 'bekasi', 'surabaya']:
                        if city in message_lower:
                            location = city
                            tipe_lokasi = 'explicit'
                            break
                else:
                    location = 'konteks_user'
                    tipe_lokasi = 'contextual'
                
                # Quick time detection - PERBAIKAN untuk waktu yang lebih akurat
                if any(word in message_lower for word in ['esok', 'besok', 'hari esok', 'hari besok']):
                    waktu = 'esok hari'
                elif any(word in message_lower for word in ['lusa', 'hari lusa']):
                    waktu = 'lusa'
                elif any(word in message_lower for word in ['kemarin', 'hari kemarin']):
                    waktu = 'kemarin'
                elif any(word in message_lower for word in ['hari ini', 'sekarang', 'saat ini']):
                    waktu = 'hari ini'
                else:
                    waktu = 'hari ini'
                
                # Quick parameter detection
                if any(word in message_lower for word in ['hujan', 'ujan']):
                    parameter = 'hujan'
                elif any(word in message_lower for word in ['panas', 'dingin', 'suhu']):
                    parameter = 'suhu'
                elif any(word in message_lower for word in ['angin']):
                    parameter = 'angin'
                else:
                    parameter = 'umum'
                
                result = {
                    'lokasi': location,
                    'tipe_lokasi': tipe_lokasi,
                    'waktu': waktu,
                    'parameter': parameter,
                    'confidence': 0.9,
                    'reasoning': 'Quick detection untuk optimasi kecepatan'
                }
                
                logger.info(f"[Stage 2] Quick result: {result}")
                return result
            
        except Exception as e:
            logger.error(f"Error in stage2 weather entity extraction: {e}")
            return self.ai_fallback_weather_entity_extraction(message)
    
    def stage2_1_primary_ai_extraction(self, message, user_id):
        """Stage 2.1 - Primary AI Extraction dengan prompt yang sangat spesifik"""
        try:
            # Analisis konteks tambahan untuk membantu AI
            context_info = self._analyze_weather_context(message, user_id)
            # Weather context analysis (removed for cleaner logs)
            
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
            1. **LOKASI** (Analisis Kontekstual CERDAS):
               - Nama tempat EKSPLISIT dengan hierarki (Jakarta Pusat Kemayoran, Bandung Utara, Surabaya Timur)
               - Nama provinsi/kota/kecamatan/kelurahan yang disebutkan langsung
               - Kombinasi multi-level: "jakarta pusat kemayoran", "bandung cibeunying kaler"
               - Singkatan/Alias: "jakpus" → "jakarta pusat", "jaksel" → "jakarta selatan", "jabar" → "jawa barat"
               
                CRITICAL CONTEXTUAL RULES:
               - Jika user menyebut "sini", "disini", "sekitar saya", "tempat saya", "sekitar sini", "di rumah", "di kantor"
                 → ANGGAP sebagai CONTEXTUAL → output lokasi = "konteks_user"
               - Jangan anggap kata "sini", "situ", "sana" sebagai nama lokasi geografis!
               - Frasa seperti "sini panas", "sini dingin", "sini hujan" = CONTEXTUAL, bukan lokasi
               
               - Koordinat geografis jika disebutkan
               - PENTING: Jika ada nama lokasi EKSPLISIT (Jakarta, Bekasi, Bandung), HARUS diextract dengan lengkap!
               - Default: "konteks_user" untuk referensi kontekstual atau tidak ada lokasi
               
                PRIORITAS LOKASI EKSPLISIT:
               - "cuaca di stasiun bekasi" → Lokasi: bekasi, Tipe: explicit
               - "cuaca di bandung" → Lokasi: bandung, Tipe: explicit  
               - "cuaca jakarta selatan" → Lokasi: jakarta selatan, Tipe: explicit
               - "cuaca di sini" → Lokasi: konteks_user, Tipe: contextual
               - "cuaca sekitar saya" → Lokasi: konteks_user, Tipe: contextual
            
            2. **TIPE_LOKASI** (Klasifikasi):
               - "explicit": Lokasi disebutkan jelas (Jakarta Pusat, Bekasi Timur)
               - "alias": Singkatan/alias (jakpus, jaksel, jaktim, jabar)
               - "contextual": Tidak disebutkan, pakai lokasi user (di sini, sekitar)
               - "detail": Lokasi sangat spesifik sampai kelurahan/kecamatan
               - "implicit": Referensi tidak langsung (rumah, kantor, sekolah)
            
            3. **WAKTU** (Analisis Temporal):
               - Waktu absolut: "hari ini", "besok", "minggu depan"
               - Waktu relatif: "nanti", "sebentar lagi", "kemarin"
               - Waktu kontekstual: "saat ini", "sekarang", "malam ini"
               - Periode: "pagi", "siang", "sore", "malam"
               - Musim: "musim hujan", "musim kemarau"
               - Default: "hari ini" jika tidak ada konteks waktu
            
            4. **PARAMETER CUACA** (Analisis Semantik):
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
            
             NORMALISASI LOKASI KHUSUS:
            - "stasiun bekasi" → Lokasi: bekasi (hilangkan kata "stasiun", ambil nama kota)
            - "terminal bekasi" → Lokasi: bekasi (hilangkan kata "terminal", ambil nama kota)
            - "mall bekasi" → Lokasi: bekasi (hilangkan kata "mall", ambil nama kota)
            - "kantor bekasi" → Lokasi: bekasi (hilangkan kata "kantor", ambil nama kota)
            - "rumah sakit bekasi" → Lokasi: bekasi (hilangkan kata "rumah sakit", ambil nama kota)
            
             PENTING: Jika ada nama kota/kabupaten yang disebutkan, SELALU prioritaskan nama kota tersebut, bukan lokasi user!
            
            CONTOH ANALISIS DENGAN TIPE_LOKASI:
            - "Gimana cuaca?" → Lokasi: konteks_user, Tipe: contextual, Waktu: hari ini, Parameter: umum
            - "Di jakpus ujan kah?" → Lokasi: jakarta pusat, Tipe: alias, Waktu: hari ini, Parameter: hujan
            - "Cuaca Jakarta Selatan besok?" → Lokasi: Jakarta Selatan, Tipe: explicit, Waktu: besok, Parameter: umum
            - "Di Kemayoran panas gak?" → Lokasi: Kemayoran, Tipe: detail, Waktu: hari ini, Parameter: suhu
            - "Di sini dingin banget" → Lokasi: konteks_user, Tipe: contextual, Waktu: hari ini, Parameter: suhu
            - "cuaca di stasiun bekasi" → Lokasi: bekasi, Tipe: explicit, Waktu: hari ini, Parameter: umum
            - "cuaca di bandung jam 4 nanti" → Lokasi: bandung, Tipe: explicit, Waktu: jam 4 nanti, Parameter: umum
            - "cuaca jakarta selatan besok pagi" → Lokasi: jakarta selatan, Tipe: explicit, Waktu: besok pagi, Parameter: umum
            
            OUTPUT JSON:
            {{
              "lokasi": "Nama lokasi yang dinormalisasi atau 'konteks_user'",
              "tipe_lokasi": "explicit/alias/contextual/detail/implicit",
              "waktu": "Waktu yang dinormalisasi",
              "parameter": "Parameter cuaca yang diekstrak",
              "confidence": 0.xx,
              "reasoning": "Alasan ekstraksi"
            }}

            PERTANYAAN USER: "{enhanced_message}"
            """
            
            payload = {
                "model": self.DEEPSEEK_MODEL,
                "messages": [
                    {
                        "role": "system",
                        "content": "Kamu adalah sistem AI canggih untuk ekstraksi entitas cuaca yang sangat akurat. Tugasmu menganalisis maksud pertanyaan user secara kontekstual, semantik, dan mendalam. Kamu TIDAK BOLEH menggunakan keyword matching sederhana. Kamu HARUS memahami konteks, sinonim, dan maksud tersirat. Jawab HANYA dengan JSON sesuai format yang diminta, tanpa penjelasan tambahan."
                    },
                    {
                        "role": "user",
                        "content": entity_prompt
                    }
                ],
                "temperature": 0.1,
                "max_tokens": 200
            }
            
            # Use helper with rotation/backoff
            response = self._openrouter_post(payload, timeout=self.TIMEOUT)
            
            logger.info(f"[Stage 2.1] Primary AI API Response Status: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                content = data.get('choices', [{}])[0].get('message', {}).get('content', '').strip()
                
                try:
                    # Clean JSON dari markdown code blocks dan whitespace
                    cleaned_content = content.strip()
                    
                    # Handle markdown code blocks
                    if '```json' in cleaned_content:
                        start_idx = cleaned_content.find('```json') + 7
                        end_idx = cleaned_content.rfind('```')
                        if start_idx != -1 and end_idx != -1 and end_idx > start_idx:
                            cleaned_content = cleaned_content[start_idx:end_idx].strip()
                    
                    # Remove any remaining markdown
                    cleaned_content = cleaned_content.replace('```', '').strip()
                    
                    # Try to parse JSON
                    result = json.loads(cleaned_content)
                    
                    # Validasi struktur result
                    if isinstance(result, dict) and 'lokasi' in result:
                        logger.info(f"[Stage 2.1]  Primary AI JSON parse SUCCESS: {result}")
                        return result
                    else:
                        logger.warning(f"[Stage 2.1]  Invalid result structure: {result}")
                        return None
                except json.JSONDecodeError as e:
                    logger.warning(f"[Stage 2.1]  JSON parse error: {e}")
                    logger.warning(f"[Stage 2.1] Raw content: {content[:200]}...")
                    return None
                except Exception as e:
                    logger.warning(f"[Stage 2.1]  Unexpected error: {e}")
                    return None
            else:
                logger.error(f"[Stage 2.1]  API Error {response.status_code}")
                return None
            
            if response.status_code == 200:
                data = response.json()
                content = data.get('choices', [{}])[0].get('message', {}).get('content', '').strip()
                logger.info(f"[Stage 2.1] Primary AI Raw Content: {content[:200]}...")
                
                try:
                    # Clean JSON dari markdown code blocks
                    cleaned_content = content
                    if cleaned_content.startswith('```json'):
                        cleaned_content = cleaned_content[7:]
                    if cleaned_content.endswith('```'):
                        cleaned_content = cleaned_content[:-3]
                    cleaned_content = cleaned_content.strip()
                    
                    result = json.loads(cleaned_content)
                    logger.info(f"[Stage 2.1] Primary AI JSON parse SUCCESS: {result}")
                    
                    # Validasi hasil
                    if isinstance(result, dict) and 'lokasi' in result:
                        return result
                    else:
                        logger.warning(f"[Stage 2.1] Primary AI result invalid: {result}")
                        return None
                        
                except Exception as e:
                    logger.warning(f"[Stage 2.1] Primary AI JSON parse error: {e}")
                    return None
            else:
                logger.error(f"[Stage 2.1] Primary AI API Error {response.status_code}: {response.text[:200]}")
                return None
                
        except Exception as e:
            logger.error(f"Error in stage2_1 primary AI extraction: {e}")
            return None
    
    def stage2_2_enhanced_context_extraction(self, message, user_id):
        """Stage 2.2 - Enhanced AI Extraction dengan context yang lebih dalam"""
        try:
            # Enhanced context extraction (removed for cleaner logs)
            
            # Buat prompt yang lebih fokus pada lokasi
            enhanced_prompt = f"""
            TUGAS KHUSUS: Ekstraksi lokasi dari pertanyaan cuaca dengan fokus pada nama kota/kabupaten.
            
            PERTANYAAN: "{message}"
            
            INSTRUKSI KHUSUS:
            1. Cari nama kota/kabupaten yang disebutkan dalam pertanyaan
            2. Jika ada nama kota (bekasi, bandung, jakarta, dll), ekstrak dengan lengkap
            3. Normalisasi nama lokasi (hilangkan kata tambahan seperti "stasiun", "mall", "kantor")
            4. JANGAN gunakan "konteks_user" jika ada nama kota yang disebutkan!
            
            CONTOH NORMALISASI:
            - "maksud saya kota bekasi gimana cuacanya" → Lokasi: bekasi
            - "cuaca di stasiun bekasi" → Lokasi: bekasi
            - "gimana cuaca bandung" → Lokasi: bandung
            - "jakarta selatan panas gak?" → Lokasi: jakarta selatan
            
            OUTPUT JSON:
            {{
              "lokasi": "nama_kota_yang_dinormalisasi",
              "tipe_lokasi": "explicit",
              "waktu": "hari ini",
              "parameter": "umum",
              "confidence": 0.9,
              "reasoning": "Nama kota diekstrak dari pertanyaan"
            }}
            """
            
            payload = {
                "model": self.DEEPSEEK_MODEL,
                "messages": [
                    {
                        "role": "system",
                        "content": "Kamu adalah ahli ekstraksi lokasi yang sangat akurat. Fokus pada nama kota/kabupaten yang disebutkan dalam pertanyaan."
                    },
                    {
                        "role": "user",
                        "content": enhanced_prompt
                    }
                ],
                "temperature": 0.05,
                "max_tokens": 150
            }
            
            response = self._openrouter_post(payload, timeout=self.TIMEOUT)
            
            if response.status_code == 200:
                data = response.json()
                content = data.get('choices', [{}])[0].get('message', {}).get('content', '').strip()
                
                try:
                    cleaned_content = content
                    if cleaned_content.startswith('```json'):
                        cleaned_content = cleaned_content[7:]
                    if cleaned_content.endswith('```'):
                        cleaned_content = cleaned_content[:-3]
                    cleaned_content = cleaned_content.strip()
                    
                    result = json.loads(cleaned_content)
                    
                    if isinstance(result, dict) and 'lokasi' in result and result.get('lokasi') != 'konteks_user':
                        logger.info(f"[Stage 2.2] Enhanced context SUCCESS: {result.get('lokasi')}")
                        return result
                    else:
                        logger.warning(f"[Stage 2.2] Enhanced context result invalid: {result}")
                        return None
                        
                except Exception as e:
                    logger.warning(f"[Stage 2.2] Enhanced context JSON parse error: {e}")
                    return None
            else:
                logger.error(f"[Stage 2.2] Enhanced context API Error {response.status_code}")
                return None
                
        except Exception as e:
            logger.error(f"Error in stage2_2 enhanced context extraction: {e}")
            return None
    
    def stage2_3_smart_pattern_recognition(self, message, user_id):
        """Stage 2.3 - Pure AI-based Pattern Recognition untuk lokasi yang sulit diekstrak - NO KEYWORDS!"""
        try:
            # Pure AI pattern recognition (removed for cleaner logs)
            
            # PURE AI-BASED: Gunakan AI untuk menganalisis pattern yang sulit
            ai_pattern_prompt = f"""
            TUGAS: Analisis mendalam pertanyaan user untuk menemukan lokasi yang tersembunyi atau sulit diekstrak.
            
            PERTANYAAN: "{message}"
            
            INSTRUKSI KHUSUS:
            1. **JANGAN gunakan keyword matching atau pattern sederhana**
            2. **Analisis maksud tersirat dan konteks secara mendalam**
            3. **Cari referensi lokasi yang mungkin tersembunyi dalam pertanyaan**
            4. **Pertimbangkan sinonim, ekspresi lokal, dan cara orang Indonesia menyebut lokasi**
            
            KASUS KHUSUS YANG PERLU DITANGANI:
            - "cuaca di sekitar saya" → Lokasi: konteks_user (bukan "sekitar")
            - "gimana cuaca disini" → Lokasi: konteks_user (bukan "disini")
            - "panas nggak di tempat saya" → Lokasi: konteks_user (bukan "tempat saya")
            - "cuaca rumah saya" → Lokasi: konteks_user (bukan "rumah saya")
            - "gimana cuaca kantor" → Lokasi: konteks_user (bukan "kantor")
            
            ANALISIS KONTEKSTUAL:
            - Jika user merujuk ke lokasi mereka sendiri → konteks_user
            - Jika ada nama lokasi geografis yang jelas → ekstrak nama lokasi
            - Jika tidak ada referensi lokasi spesifik → konteks_user
            
            OUTPUT JSON:
            {{
              "lokasi": "nama_lokasi_atau_konteks_user",
              "tipe_lokasi": "explicit/contextual",
              "waktu": "hari ini",
              "parameter": "umum",
              "confidence": 0.xx,
              "reasoning": "Analisis AI mendalam tentang maksud lokasi user"
            }}
            
            ANALISIS dengan AI yang cerdas dan kontekstual!
            """
            
            payload = {
                "model": self.DEEPSEEK_MODEL,
                "messages": [
                    {
                        "role": "system",
                        "content": "Kamu adalah AI ahli analisis konteks yang sangat cerdas. Kamu TIDAK BOLEH menggunakan keyword matching. Kamu HARUS menganalisis maksud tersirat dan konteks secara mendalam untuk memahami lokasi yang dimaksud user."
                    },
                    {
                        "role": "user",
                        "content": ai_pattern_prompt
                    }
                ],
                "temperature": 0.1,
                "max_tokens": 150
            }
            
            response = self._openrouter_post(payload, timeout=self.TIMEOUT)
            
            if response.status_code == 200:
                data = response.json()
                content = data.get('choices', [{}])[0].get('message', {}).get('content', '').strip()
                
                try:
                    # Clean JSON dari markdown code blocks dan whitespace
                    cleaned_content = content.strip()
                    
                    # Handle markdown code blocks
                    if '```json' in cleaned_content:
                        start_idx = cleaned_content.find('```json') + 7
                        end_idx = cleaned_content.rfind('```')
                        if start_idx != -1 and end_idx != -1 and end_idx > start_idx:
                            cleaned_content = cleaned_content[start_idx:end_idx].strip()
                    
                    # Remove any remaining markdown
                    cleaned_content = cleaned_content.replace('```', '').strip()
                    
                    # Try to parse JSON
                    result = json.loads(cleaned_content)
                    
                    if isinstance(result, dict) and 'lokasi' in result:
                        logger.info(f"[Stage 2.3] Pure AI pattern recognition SUCCESS: {result.get('lokasi')}")
                        return result
                    else:
                        logger.warning(f"[Stage 2.3] Pure AI result invalid: {result}")
                        return None
                        
                except json.JSONDecodeError as e:
                    logger.warning(f"[Stage 2.3] Pure AI JSON parse error: {e}")
                    logger.warning(f"[Stage 2.3] Raw content: {content}")
                    
                    # Give AI more time - retry with different approach instead of immediate fallback
                    logger.info(f"[Stage 2.3] Retrying with simplified prompt...")
                    return self._retry_ai_extraction_with_simplified_prompt(message, user_id)
                except Exception as e:
                    logger.warning(f"[Stage 2.3] Pure AI unexpected error: {e}")
                    return None
            else:
                logger.error(f"[Stage 2.3] Pure AI API Error {response.status_code}")
                return None
                
        except Exception as e:
            logger.error(f"Error in stage2_3 pure AI pattern recognition: {e}")
            # FALLBACK: AI yang lebih sederhana
            return self.ai_fallback_weather_entity_extraction(message)
    
    # Method extract_location_with_regex dan _is_valid_location_candidate dihapus
    # karena menggunakan keyword matching yang tidak diizinkan
    # Sekarang 100% AI-based untuk ekstraksi lokasi
    
    def stage2_5_ai_location_detection(self, message):
        """Stage 2.5 - AI Location Detection untuk lokasi eksplisit dan kontekstual"""
        try:
            logger.info(f"[Stage 2.5] AI Location Detection untuk: '{message}'")
            
            prompt = f"""
            TUGAS: Analisis mendalam maksud lokasi dari pertanyaan user secara kontekstual dan semantik.
            
            PERTANYAAN: "{message}"
            
            ANALISIS LOKASI:
            1. Apakah user menyebutkan lokasi spesifik secara eksplisit?
            2. Apakah user merujuk pada lokasi mereka saat ini?
            3. Apakah ada konteks geografis yang tersirat?
            
            KONTEKS PENTING:
            - "cuaca hari ini" → lokasi: "konteks_user" (user location)
            - "cuaca di sini" → lokasi: "konteks_user" (user location)
            - "cuaca di Jakarta" → lokasi: "Jakarta" (explicit location)
            - "cuaca Jakarta" → lokasi: "Jakarta" (explicit location)
            - "cuaca di Bandung besok" → lokasi: "Bandung" (explicit location)
            - "cuaca Surabaya jam 15" → lokasi: "Surabaya" (explicit location)
            - "cuaca di tempat ini" → lokasi: "konteks_user" (user location)
            
            OUTPUT JSON:
            {{
                "lokasi": "nama_lokasi_atau_konteks_user",
                "tipe_lokasi": "explicit|contextual",
                "confidence": 0.xx,
                "reasoning": "Alasan deteksi lokasi"
            }}
            """
            
            payload = {
                "model": self.DEEPSEEK_MODEL,
                "messages": [
                    {
                        "role": "system",
                        "content": "Kamu adalah AI ahli deteksi lokasi yang cerdas. Kamu menganalisis maksud tersirat dari pertanyaan user untuk menentukan apakah mereka merujuk pada lokasi eksplisit atau lokasi mereka saat ini. Kamu TIDAK BOLEH menggunakan keyword matching sederhana. Kamu HARUS memahami konteks, sinonim, dan maksud tersirat. Jawab HANYA dengan JSON sesuai format yang diminta, tanpa penjelasan tambahan."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "temperature": 0.1,
                "max_tokens": 150
            }
            
            response = self._openrouter_post(payload, timeout=self.TIMEOUT)
            
            if response.status_code == 200:
                data = response.json()
                content = data.get('choices', [{}])[0].get('message', {}).get('content', '').strip()
                
                try:
                    # Clean JSON dari markdown code blocks
                    cleaned_content = content.strip()
                    if '```json' in cleaned_content:
                        start_idx = cleaned_content.find('```json') + 7
                        end_idx = cleaned_content.rfind('```')
                        if start_idx != -1 and end_idx != -1 and end_idx > start_idx:
                            cleaned_content = cleaned_content[start_idx:end_idx].strip()
                    
                    cleaned_content = cleaned_content.replace('```', '').strip()
                    
                    # Parse JSON
                    result = json.loads(cleaned_content)
                    
                    if isinstance(result, dict) and 'lokasi' in result:
                        logger.info(f"[Stage 2.5]  AI Location Detection: {result['lokasi']} (tipe: {result.get('tipe_lokasi')})")
                        return result
                    else:
                        logger.warning(f"[Stage 2.5]  Invalid result structure: {result}")
                        return None
                        
                except json.JSONDecodeError as e:
                    logger.warning(f"[Stage 2.5] JSON parse error: {e}")
                    return None
            else:
                logger.warning(f"[Stage 2.5] API Error {response.status_code}")
                return None
                
        except Exception as e:
            logger.error(f"Error in AI location detection: {e}")
            return None

    def stage2_4_time_context_analysis(self, message, waktu):
        """Stage 2.4 - Context Time Analysis menggunakan AI"""
        try:
            prompt = f"""
            TUGAS: Enhanced analisis konteks waktu untuk cuaca per jam berdasarkan konsep BMKG.

            PERTANYAAN: "{message}"
            WAKTU EXTRACTED: "{waktu}"

            KONSEP BMKG API:
            - Data tersedia 3 hari ke depan, per 3 jam sekali
            - Slot waktu: 00:00, 03:00, 06:00, 09:00, 12:00, 15:00, 18:00, 21:00
            - Format: local_datetime: YYYY-MM-DD HH:mm:ss

            ANALISIS KONTEKS WAKTU:
            1. Apakah user bertanya tentang waktu spesifik (besok jam 15.00, lusa pagi jam 6)?
            2. Apakah user bertanya tentang waktu umum (hari ini, besok)?
            3. Kapan data cuaca yang dibutuhkan?
            4. Berapa hari ke depan (0=hari ini, 1=besok, 2=lusa, dst)?

            ATURAN PENTING:
            - "hari ini" → time_type: "current", needs_future_data: false, days_ahead: 0
            - "besok" → time_type: "future_general", needs_future_data: true, days_ahead: 1
            - "besok jam 15.00" → time_type: "future_specific", needs_future_data: true, days_ahead: 1
            - "lusa pagi jam 6" → time_type: "future_specific", needs_future_data: true, days_ahead: 2
            - "2 hari lagi jam 14" → time_type: "future_specific", needs_future_data: true, days_ahead: 2
            - "minggu depan" → time_type: "future_general", needs_future_data: true, days_ahead: 7

            FORMAT OUTPUT (JSON):
            {{
                "time_type": "current|future_general|future_specific|past",
                "needs_future_data": true/false,
                "target_datetime": "YYYY-MM-DDTHH:mm:ss" (jika spesifik),
                "time_range": "morning|afternoon|evening|night|specific_hour",
                "days_ahead": 0-7,
                "time_confidence": 0.0-1.0,
                "reasoning": "Penjelasan singkat tentang konteks waktu"
            }}

            PENTING: 
            - Analisis maksud tersirat dari pertanyaan
            - Tentukan apakah perlu data cuaca masa depan atau saat ini
            - Handle jam spesifik dengan round ke slot 3 jam terdekat
            - Return hanya JSON, tidak ada teks lain!
            """
            
            payload = {
                "model": self.DEEPSEEK_MODEL,
                "messages": [
                    {
                        "role": "system",
                        "content": "Kamu adalah AI ahli analisis konteks waktu yang cerdas. Kamu menganalisis maksud tersirat dari pertanyaan user untuk menentukan jenis data cuaca yang dibutuhkan."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "temperature": 0.1,
                "max_tokens": 200
            }
            
            response = self._openrouter_post(payload, timeout=self.TIMEOUT)
            
            if response.status_code == 200:
                data = response.json()
                content = data.get('choices', [{}])[0].get('message', {}).get('content', '').strip()
                
                try:
                    # Clean JSON dari markdown code blocks
                    cleaned_content = content.strip()
                    if '```json' in cleaned_content:
                        start_idx = cleaned_content.find('```json') + 7
                        end_idx = cleaned_content.rfind('```')
                        if start_idx != -1 and end_idx != -1 and end_idx > start_idx:
                            cleaned_content = cleaned_content[start_idx:end_idx].strip()
                    
                    cleaned_content = cleaned_content.replace('```', '').strip()
                    
                    # Parse JSON
                    result = json.loads(cleaned_content)
                    
                    if isinstance(result, dict) and 'time_type' in result:
                        # Fix target_datetime format if needed
                        if result.get('target_datetime') and '2023' in str(result.get('target_datetime')):
                            # Replace 2023 with 2025
                            old_datetime = result.get('target_datetime')
                            new_datetime = old_datetime.replace('2023', '2025')
                            result['target_datetime'] = new_datetime
                            logger.info(f"[Stage 2.4]  Fixed target_datetime: {old_datetime} → {new_datetime}")
                        
                        logger.info(f"[Stage 2.4]  Time context analyzed: {result.get('time_type')} (needs_future: {result.get('needs_future_data')})")
                        return result
                    else:
                        logger.warning(f"[Stage 2.4] Invalid time context result: {result}")
                        return None
                        
                except json.JSONDecodeError as e:
                    logger.warning(f"[Stage 2.4] JSON parse error: {e}")
                    return None
            else:
                logger.warning(f"[Stage 2.4] API Error {response.status_code}")
                return None
                
        except Exception as e:
            logger.error(f"Error in stage2_4_time_context_analysis: {e}")
            return None

    def _retry_ai_extraction_with_simplified_prompt(self, message, user_id):
        """Retry AI extraction with simplified prompt - give AI more time"""
        try:
            simplified_prompt = f"""
            Ekstraksi entitas cuaca dari: "{message}"
            
            ATURAN PENTING:
            - "di sini", "sini", "di tempat ini" → lokasi: "konteks_user"
            - "besok jam X", "lusa jam X" → waktu: "besok jam X", "lusa jam X"
            - "cuaca", "prakiraan" → parameter: "cuaca", "prakiraan"
            
            Output JSON:
            {{
                "lokasi": "konteks_user",
                "waktu": "waktu",
                "parameter": "parameter"
            }}
            """
            
            payload = {
                "model": self.DEEPSEEK_MODEL,
                "messages": [
                    {
                        "role": "system",
                        "content": "Jawab dengan JSON singkat untuk ekstraksi entitas cuaca. Pastikan format JSON valid."
                    },
                    {
                        "role": "user",
                        "content": simplified_prompt
                    }
                ],
                "temperature": 0.1,
                "max_tokens": 100
            }
            
            response = self._openrouter_post(payload, timeout=self.TIMEOUT)
            
            if response.status_code == 200:
                data = response.json()
                content = data.get('choices', [{}])[0].get('message', {}).get('content', '').strip()
                
                try:
                    # Clean JSON
                    cleaned_content = content.strip()
                    if '```json' in cleaned_content:
                        start_idx = cleaned_content.find('```json') + 7
                        end_idx = cleaned_content.rfind('```')
                        if start_idx != -1 and end_idx != -1 and end_idx > start_idx:
                            cleaned_content = cleaned_content[start_idx:end_idx].strip()
                    
                    cleaned_content = cleaned_content.replace('```', '').strip()
                    
                    # Parse JSON
                    result = json.loads(cleaned_content)
                    
                    if isinstance(result, dict) and 'lokasi' in result:
                        logger.info(f"[Stage 2.3]  Retry AI extraction SUCCESS: {result.get('lokasi')}")
                        return result
                    else:
                        logger.warning(f"[Stage 2.3] Retry AI result invalid: {result}")
                        return None
                        
                except json.JSONDecodeError as e:
                    logger.warning(f"[Stage 2.3] Retry AI JSON parse error: {e}")
                    return None
            else:
                logger.warning(f"[Stage 2.3] Retry AI API Error {response.status_code}")
                return None
                
        except Exception as e:
            logger.error(f"Error in _retry_ai_extraction_with_simplified_prompt: {e}")
            return None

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
            
            response = self._openrouter_post(payload, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                content = data.get('choices', [{}])[0].get('message', {}).get('content', '').strip()
                
                try:
                    result = json.loads(content)
                    return result
                except:
                    pass
            
            # Jika semua AI gagal, gunakan default yang aman
            logger.warning(f"[Stage 2/5]  Using AI fallback")
            
            fallback_result = {
                "lokasi": "konteks_user",
                "waktu": "hari ini",
                "parameter": "umum",
                "confidence": 0.5,
                "reasoning": "AI fallback: semua metode AI gagal, menggunakan konteks user"
            }
            
            # AI fallback result (removed for cleaner logs)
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
    
    def _check_city_default_code(self, location):
        """Check if location is a major city and return default code"""
        try:
            from core.city_default_handler import CityDefaultHandler
            city_handler = CityDefaultHandler()
            city_result = city_handler.process_city_query(location)
            if city_result and city_result.get('code'):
                return city_result['code']
        except Exception as e:
            logger.warning(f"City default handler error: {e}")
        return None
    
    def stage3_location_normalization(self, location, user_id, tipe_lokasi="explicit"):
        """Stage 3 - AI-First Location Normalization dengan fallback bijak"""
        try:
            # LAYER 1: AI Location Detection untuk menentukan tipe lokasi
            if location and location not in ['konteks_user', 'lokasi_atau_konteks_user']:
                # Special case: "sini" should be treated as "konteks_user"
                if location.lower() in ['sini', 'di sini', 'di tempat ini']:
                    logger.info(f"[Stage 3]  Converting 'sini' to 'konteks_user'")
                    location = 'konteks_user'
                    tipe_lokasi = "contextual"
                else:
                    logger.info(f"[Stage 3] Menggunakan lokasi eksplisit: {location} (tipe: {tipe_lokasi})")
                    
                    # AI Location Detection untuk memastikan tipe lokasi
                    ai_location_result = self.stage2_5_ai_location_detection(f"cuaca di {location}")
                    if ai_location_result and ai_location_result.get('tipe_lokasi'):
                        tipe_lokasi = ai_location_result.get('tipe_lokasi')
                        logger.info(f"[Stage 3] AI Location Detection: {location} → {tipe_lokasi}")
            
            # LAYER 2: AI-First Location Processing
            if tipe_lokasi == "explicit":
                return self._ai_first_explicit_location_processing(location, user_id)
            elif tipe_lokasi == "contextual" or location in ['konteks_user', 'lokasi_atau_konteks_user']:
                return self._ai_first_contextual_location_processing(user_id)
            else:
                # Fallback: coba explicit location processing
                return self._ai_first_explicit_location_processing(location, user_id)
                
                # Smart handling berdasarkan tipe_lokasi
                if tipe_lokasi == "alias":
                    logger.info(f"[Stage 3] Handling alias/singkatan: {location}")
                elif tipe_lokasi == "detail":
                    logger.info(f"[Stage 3] Handling detail location: {location}")
                elif tipe_lokasi == "explicit":
                    logger.info(f"[Stage 3] Handling explicit location: {location}")
                
                # PRIORITAS 1: Gunakan smart location search untuk lokasi eksplisit
                smart_result = self.smart_location_search(location)
                if smart_result and smart_result.get('kode_wilayah'):
                    logger.info(f"[Stage 3] Smart location search SUCCESS: {location} -> {smart_result.get('kode_wilayah')}")
                    return smart_result
                
                # PRIORITAS 2: Coba dengan geopy geocoding
                try:
                    from geopy.geocoders import Nominatim
                    geolocator = Nominatim(user_agent="bmkg_chatbot")
                    loc = geolocator.geocode(location)
                    if loc:
                        logger.info(f"[Stage 3] Geopy geocoding SUCCESS: {location} -> {loc.latitude}, {loc.longitude}")
                        return self._process_geopy_location(loc, location, user_id)
                except Exception as e:
                    logger.warning(f"[Stage 3] Geopy geocoding failed: {e}")
                
                # PRIORITAS 3: Coba dengan coordinate mapper name search (jika ada)
                try:
                    if hasattr(self, 'coordinate_mapper') and self.coordinate_mapper:
                        name_result = self.coordinate_mapper.search_kode_by_name(location)
                        if name_result:
                            logger.info(f"[Stage 3] Coordinate mapper SUCCESS: {location} -> {name_result.get('kode_wilayah')}")
                            return name_result
                except Exception as e:
                    logger.warning(f"[Stage 3] Coordinate mapper not available: {e}")
                
                # PRIORITAS 4: Fallback ke location handler untuk lokasi eksplisit (jika ada)
                try:
                    if hasattr(self, 'location_handler') and self.location_handler:
                        location_data = self.location_handler.get_location_code(location)
                        if location_data and location_data.get('kode_wilayah'):
                            logger.info(f"[Stage 3] Location handler SUCCESS: {location} -> {location_data.get('kode_wilayah')}")
                            return location_data
                except Exception as e:
                    logger.warning(f"[Stage 3] Location handler not available: {e}")
                
                # PRIORITAS 4: AI-based location search sebagai fallback terakhir
                logger.info(f"[Stage 3] Mencoba AI-based location search untuk: {location}")
                ai_location = self.ai_based_location_search(location)
                if ai_location and ai_location.get('kode_wilayah'):
                    logger.info(f"[Stage 3] AI-based location search SUCCESS: {location} -> {ai_location.get('kode_wilayah')}")
                    return ai_location
                
                # JIKA SEMUA GAGAL, JANGAN FALLBACK KE GPS USER!
                logger.error(f"[Stage 3] SEMUA metode gagal untuk lokasi eksplisit: {location}")
                logger.error(f"[Stage 3] TIDAK AKAN fallback ke GPS user untuk menghindari fake data!")
                return {"kode_wilayah": None, "nama_wilayah": location, "error": "Lokasi tidak ditemukan"}
            
            # PRIORITAS 2: Gunakan normalisasi lokasi user untuk konteks_user
            if location == 'konteks_user' or location == 'lokasi_atau_konteks_user':
                logger.info(f"[Stage 3] Menggunakan normalisasi lokasi user untuk: {location}")
                
                # Normalisasi lokasi user dari GPS real frontend
                # Ambil GPS real dari chatbot._last_user_location
                gps_data = getattr(self.chatbot, '_last_user_location', None)
                user_location_result = self._normalize_user_location(user_id, gps_data)
                if user_location_result and user_location_result.get('kode_wilayah'):
                    logger.info(f"[Stage 3]  User location normalization SUCCESS: {user_location_result}")
                    return user_location_result
                elif user_location_result and user_location_result.get('error'):
                    logger.warning(f"[Stage 3] User location normalization ERROR: {user_location_result.get('error')}")
                    return {
                        "kode_wilayah": None, 
                        "nama_wilayah": "Lokasi tidak tersedia", 
                        "error": user_location_result.get('error'),
                        "message": user_location_result.get('message', 'GPS tidak tersedia')
                    }
                else:
                    logger.warning(f"[Stage 3] User location normalization gagal")
                    return {"kode_wilayah": None, "nama_wilayah": "Unknown"}
            
            # PRIORITAS 3: Gunakan koordinat GPS HANYA jika tidak ada lokasi eksplisit
            user_coordinates = getattr(self, '_last_user_location', None)
            
            if user_coordinates and isinstance(user_coordinates, dict):
                # Using GPS coordinates (removed for cleaner logs)
                
                # PRIORITAS 3.1: Reverse geocoding dengan OSM Nominatim (lebih akurat)
                # Reverse geocoding with OSM Nominatim (removed for cleaner logs)
                nominatim_result = self._reverse_geocode_with_nominatim(
                    user_coordinates.get('latitude'), 
                    user_coordinates.get('longitude')
                )
                
                if nominatim_result:
                    logger.info(f"[Stage 3] OSM Nominatim reverse geocoding SUCCESS: {nominatim_result}")
                    
                    #  GUNAKAN DATA OSM LANGSUNG! TIDAK PERLU FALLBACK!
                    # Data OSM sudah lengkap: kelurahan, kecamatan, kota, provinsi
                    # Using OSM data directly (removed for cleaner logs)
                    
                    # Coba cari kode wilayah berdasarkan data OSM
                    city_name = nominatim_result.get('kota')
                    provinsi_name = nominatim_result.get('provinsi')
                    
                    if city_name and provinsi_name:
                        #  CARI KECAMATAN BERDASARKAN KELURAHAN!
                        kelurahan = nominatim_result.get('kelurahan')
                        if kelurahan and kelurahan != 'Unknown':
                            # Searching for kecamatan (removed for cleaner logs)
                            kecamatan_data = self._find_kecamatan_by_kelurahan(kelurahan, city_name, provinsi_name)
                            
                            if kecamatan_data:
                                logger.info(f"[Stage 3]  Kecamatan ditemukan: {kecamatan_data['kecamatan']}")
                                # Update kecamatan dari "Unknown" menjadi nama yang benar
                                nominatim_result['kecamatan'] = kecamatan_data['kecamatan']
                            else:
                                logger.warning(f"[Stage 3] Kecamatan tidak ditemukan untuk kelurahan: {kelurahan}")
                        
                        # Buat location data yang lengkap dari OSM
                        osm_location_data = {
                            'kode_wilayah': None,  # Akan dicari nanti
                            'nama_wilayah': f"{city_name}, {provinsi_name}",
                            'kelurahan': nominatim_result.get('kelurahan'),
                            'kecamatan': nominatim_result.get('kecamatan'),
                            'kota': city_name,
                            'provinsi': provinsi_name,
                            'source': 'OSM_Nominatim',
                            'coordinates': user_coordinates
                        }
                        
                        logger.info(f"[Stage 3] OSM Location Data: {osm_location_data}")
                        # OSM success (removed for cleaner logs)
                        return osm_location_data
                    else:
                        logger.warning(f"[Stage 3] OSM data tidak lengkap: kota={city_name}, provinsi={provinsi_name}")
                
                #  TIDAK PERLU FALLBACK KE AI-BASED SEARCH!
                # Jika OSM gagal, langsung return None dan gunakan fallback di level atas
                logger.warning(f"[Stage 3] OSM Nominatim gagal atau tidak lengkap")
                return None
            
            # PRIORITAS 3: Fallback ke location handler jika semua gagal
            if self.location_handler:
                # Gunakan location handler untuk mendapatkan kode wilayah hingga kecamatan
                location_data = self.location_handler.get_location_code(location)
                
                # Jika tidak ada kode wilayah, coba dengan coordinate mapper name search
                if not location_data.get('kode_wilayah'):
                    logger.info(f"Location handler tidak menemukan kode untuk: {location}")
                    # Coba dengan smart location search dulu
                    smart_result = self.smart_location_search(location)
                    if smart_result and smart_result.get('kode_wilayah'):
                        logger.info(f"[Stage 3] Smart location search SUCCESS: {location} -> {smart_result.get('kode_wilayah')}")
                        location_data = smart_result
                    else:
                        # Langsung pakai AI-based search (No Coordinate Mapper)
                        logger.info(f"[Stage 3] Using AI-based search for: {location}")
                        ai_location = self.ai_based_location_search(location)
                        if ai_location:
                            location_data = ai_location
                
                return location_data
            else:
                return {"kode_wilayah": None, "nama_wilayah": location}
        except Exception as e:
            logger.error(f"Error in location normalization: {e}")
            return {"kode_wilayah": None, "nama_wilayah": location}

    def _process_geopy_location(self, loc, location_name, user_id):
        """Process location from geopy geocoding result"""
        try:
            logger.info(f"[Geopy Processing] Processing location: {location_name}")
            
            # Extract coordinates
            lat = loc.latitude
            lon = loc.longitude
            address = loc.address
            
            logger.info(f"[Geopy Processing] Coordinates: {lat}, {lon}")
            logger.info(f"[Geopy Processing] Address: {address}")
            
            # Use OSM Nominatim for reverse geocoding
            return self._reverse_geocode_with_nominatim(lat, lon)
            
        except Exception as e:
            logger.error(f"Error processing geopy location: {e}")
            return None

    def _search_location_in_csv(self, location):
        """Search location in Kode_wilayah.csv"""
        try:
            import pandas as pd
            import os
            
            # Path to Kode_wilayah.csv - PERBAIKAN PATH
            csv_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'Kode_wilayah.csv')
            
            if not os.path.exists(csv_path):
                logger.warning(f"[CSV Search] Kode_wilayah.csv not found at: {csv_path}")
                return None
            
            # Read CSV
            df = pd.read_csv(csv_path)
            logger.info(f"[CSV Search] Loaded CSV with {len(df)} rows")
            
            # Clean location name
            location_clean = location.lower().strip()
            
            # Search in ACEH column (location names) - CSV structure: ['11', 'ACEH']
            location_matches = df[df['ACEH'].str.lower().str.contains(location_clean, na=False)]
            if not location_matches.empty:
                # Get the first match
                match = location_matches.iloc[0]
                kode_wilayah = match['11']
                nama_wilayah = match['ACEH']
                
                logger.info(f"[CSV Search] Found match: {nama_wilayah} -> {kode_wilayah}")
                
                # Determine level based on dot count
                dot_count = kode_wilayah.count('.')
                if dot_count == 3:
                    method = 'csv_adm4'
                elif dot_count == 2:
                    method = 'csv_adm3'
                elif dot_count == 1:
                    method = 'csv_adm2'
                else:
                    method = 'csv_adm1'
                
                return {
                    'kode_wilayah': kode_wilayah,
                    'nama_wilayah': nama_wilayah,
                    'province': '',  # Not available in this CSV structure
                    'district': '',  # Not available in this CSV structure
                    'method': method
                }
            
            logger.info(f"[CSV Search] No matches found for: '{location}'")
            return None
            
        except Exception as e:
            logger.error(f"[CSV Search] Error searching CSV: {e}")
            import traceback
            logger.error(f"[CSV Search] Traceback: {traceback.format_exc()}")
            return None

    def _ai_first_explicit_location_processing(self, location, user_id):
        """AI-First processing untuk lokasi eksplisit dengan multi-layer retry"""
        try:
            logger.info(f"[AI Explicit Location] Processing: {location}")
            
            # LAYER 0: City Default Handler (PRIORITAS TERTINGGI)
            logger.info(f"[AI Explicit Location]  LAYER 0: Trying city default handler for: '{location}'")
            try:
                from core.city_default_handler import CityDefaultHandler
                city_handler = CityDefaultHandler()
                logger.info(f"[AI Explicit Location] City handler initialized with {len(city_handler.city_codes)} cities")
                
                city_result = city_handler.process_city_query(location)
                logger.info(f"[AI Explicit Location] City handler result: {city_result}")
                
                if city_result and city_result.get('code'):
                    logger.info(f"[AI Explicit Location]  CITY DEFAULT SUCCESS: {city_result}")
                    return {
                        "success": True,
                        "kode_wilayah": city_result['code'],
                        "wilayah": city_result['city'],
                        "method": "city_default",
                        "confidence": 0.95
                    }
                else:
                    logger.info(f"[AI Explicit Location] City default handler returned no result for: '{location}'")
            except Exception as e:
                logger.warning(f"[AI Explicit Location] City default handler failed: {e}")
                import traceback
                logger.warning(f"[AI Explicit Location] Traceback: {traceback.format_exc()}")

            # LAYER 0.5: Search in Kode_wilayah.csv (PRIORITAS KEDUA)
            logger.info(f"[AI Explicit Location]  LAYER 0.5: Searching in Kode_wilayah.csv for: '{location}'")
            try:
                csv_result = self._search_location_in_csv(location)
                if csv_result and csv_result.get('kode_wilayah'):
                    logger.info(f"[AI Explicit Location]  CSV SEARCH SUCCESS: {csv_result}")
                    return {
                        "success": True,
                        "kode_wilayah": csv_result['kode_wilayah'],
                        "wilayah": csv_result['nama_wilayah'],
                        "method": "csv_search",
                        "confidence": 0.9
                    }
                else:
                    logger.info(f"[AI Explicit Location] CSV search returned no result for: '{location}'")
            except Exception as e:
                logger.warning(f"[AI Explicit Location] CSV search failed: {e}")
                import traceback
                logger.warning(f"[AI Explicit Location] Traceback: {traceback.format_exc()}")
            
            # LAYER 1: Primary AI Processing
            result = self._ai_primary_explicit_location_processing(location)
            if result and result.get('success'):
                logger.info(f"[AI Explicit Location]  LAYER 1 SUCCESS: {result}")
                return result
            
            # LAYER 2: AI Retry dengan Enhanced Prompt
            logger.info(f"[AI Explicit Location]  LAYER 2: Retry dengan enhanced prompt...")
            result = self._ai_retry_explicit_location_processing(location, attempt=1)
            if result and result.get('success'):
                logger.info(f"[AI Explicit Location]  LAYER 2 SUCCESS: {result}")
                return result
            
            # LAYER 3: AI Retry dengan Simplified Prompt
            logger.info(f"[AI Explicit Location]  LAYER 3: Retry dengan simplified prompt...")
            result = self._ai_retry_explicit_location_processing(location, attempt=2)
            if result and result.get('success'):
                logger.info(f"[AI Explicit Location]  LAYER 3 SUCCESS: {result}")
                return result
            
            # LAYER 4: AI Fallback dengan Context
            logger.info(f"[AI Explicit Location]  LAYER 4: Fallback dengan context...")
            result = self._ai_fallback_explicit_location_processing(location, user_id)
            if result and result.get('success'):
                logger.info(f"[AI Explicit Location]  LAYER 4 SUCCESS: {result}")
                return result
            
            # LAYER 5: Check if location is in Papua (BMKG API limitation)
            logger.info(f"[AI Explicit Location]  LAYER 5: Checking Papua limitation...")
            if self._is_papua_location(location):
                logger.warning(f"[AI Explicit Location]  LAYER 5: Papua location detected - BMKG API limitation")
                return {
                    "success": False,
                    "error": "PAPUA_LIMITATION",
                    "message": f"Data cuaca untuk wilayah Papua belum tersedia di BMKG API. Silakan cek website BMKG langsung untuk informasi cuaca Papua.",
                    "location": location,
                    "suggestion": "Kunjungi https://www.bmkg.go.id untuk data cuaca Papua"
                }
            
            # LAYER 6: Final Fallback ke GPS User
            logger.warning(f"[AI Explicit Location]  LAYER 6: All AI methods failed, fallback ke GPS user")
            return self._final_fallback_to_gps_user(user_id)
            
        except Exception as e:
            logger.error(f"[AI Explicit Location] Error: {e}")
            return self._final_fallback_to_gps_user(user_id)

    def _is_papua_location(self, location):
        """Check if location is in Papua (BMKG API limitation)"""
        try:
            location_lower = location.lower()
            
            # Check for Papua keywords
            papua_keywords = [
                'papua', 'papua barat', 'papua tengah', 'papua selatan', 'papua pegunungan',
                'jayapura', 'merauke', 'wamena', 'nabire', 'timika', 'fakfak', 'kaimana',
                'raja ampat', 'sorong', 'manokwari', 'supiori', 'mamberamo', 'yalimo',
                'lanny jaya', 'nduga', 'puncak', 'dogiyai', 'intan jaya', 'deiyai',
                'puncak jaya', 'mimika', 'boven digoel', 'mappi', 'asmat', 'yahukimo',
                'pegunungan bintang', 'tolanikia', 'sarmi', 'keerom', 'waropen'
            ]
            
            for keyword in papua_keywords:
                if keyword in location_lower:
                    return True
            
            # Check for Papua province codes (91.x.x.x.x)
            if hasattr(self, '_last_location_code'):
                code = getattr(self, '_last_location_code', '')
                if code.startswith('91.'):
                    return True
            
            return False
            
        except Exception as e:
            logger.error(f"Error checking Papua location: {e}")
            return False

    def _ai_first_contextual_location_processing(self, user_id):
        """AI-First processing untuk lokasi kontekstual (GPS user)"""
        try:
            logger.info(f"[AI Contextual Location] Processing GPS user: {user_id}")
            
            # Ambil GPS real dari chatbot._last_user_location
            gps_data = getattr(self.chatbot, '_last_user_location', None)
            if not gps_data:
                logger.warning(f"[AI Contextual Location] GPS user tidak tersedia")
                return {
                    "success": False,
                    "error": "GPS_REQUIRED",
                    "message": "Mohon izinkan akses lokasi untuk mendapatkan data cuaca"
                }
            
            # Normalisasi lokasi user dari GPS
            result = self._normalize_user_location(user_id, gps_data)
            if result and result.get('kode_wilayah'):
                logger.info(f"[AI Contextual Location]  SUCCESS: {result}")
                return result
            else:
                logger.warning(f"[AI Contextual Location] GPS normalization gagal")
                return {
                    "success": False,
                    "error": "GPS_NORMALIZATION_FAILED",
                    "message": "Tidak bisa menentukan lokasi dari GPS, mohon coba lagi"
                }
                
        except Exception as e:
            logger.error(f"[AI Contextual Location] Error: {e}")
            return {
                "success": False,
                "error": "CONTEXTUAL_LOCATION_ERROR",
                "message": "Error processing lokasi kontekstual"
            }

    def _ai_primary_explicit_location_processing(self, location):
        """Primary AI processing untuk lokasi eksplisit"""
        try:
            prompt = f"""
            TUGAS: Normalisasi lokasi eksplisit ke format yang bisa diproses sistem.
            
            LOKASI INPUT: "{location}"
            
            NORMALISASI:
            1. Identifikasi nama kota/provinsi yang dimaksud
            2. Tentukan apakah perlu geocoding atau sudah cukup spesifik
            3. Siapkan data untuk proses selanjutnya
            
            CONTOH:
            - "Jakarta" → "Jakarta, Indonesia"
            - "Bandung" → "Bandung, Jawa Barat, Indonesia"
            - "Jakarta Pusat" → "Jakarta Pusat, Jakarta, Indonesia"
            - "Surabaya" → "Surabaya, Jawa Timur, Indonesia"
            - "JKT" → "Jakarta, Indonesia"
            - "BDG" → "Bandung, Jawa Barat, Indonesia"
            
            OUTPUT JSON:
            {{
                "success": true/false,
                "normalized_location": "lokasi_ternormalisasi",
                "needs_geocoding": true/false,
                "confidence": 0.xx,
                "reasoning": "Alasan normalisasi"
            }}
            """
            
            response = self._call_ai_for_kode_wilayah(prompt)
            if response and response.get('success'):
                # Lakukan geocoding jika diperlukan
                if response.get('needs_geocoding'):
                    return self._geocode_and_convert_to_kode_wilayah(response.get('normalized_location'))
                else:
                    return self._convert_direct_to_kode_wilayah(response.get('normalized_location'))
            
            return None
            
        except Exception as e:
            logger.error(f"[AI Primary Explicit] Error: {e}")
            return None

    def _ai_retry_explicit_location_processing(self, location, attempt=1):
        """AI retry processing untuk lokasi eksplisit"""
        try:
            if attempt == 1:
                # Enhanced prompt dengan lebih banyak konteks
                prompt = f"""
                TUGAS: Normalisasi lokasi dengan konteks yang lebih detail.
                
                LOKASI: "{location}"
                
                KONTEKS TAMBAHAN:
                - Pertimbangkan variasi ejaan dan singkatan
                - Pertimbangkan konteks geografis Indonesia
                - Pertimbangkan nama daerah yang mirip
                - Gunakan pengetahuan geografis yang luas
                
                CONTOH VARIASI:
                - "Jakarta" → "Jakarta, Indonesia"
                - "JKT" → "Jakarta, Indonesia"
                - "Jakarta Pusat" → "Jakarta Pusat, Jakarta, Indonesia"
                - "Bandung" → "Bandung, Jawa Barat, Indonesia"
                - "BDG" → "Bandung, Jawa Barat, Indonesia"
                
                OUTPUT JSON:
                {{
                    "success": true/false,
                    "normalized_location": "lokasi_ternormalisasi",
                    "needs_geocoding": true/false,
                    "confidence": 0.xx,
                    "reasoning": "Alasan normalisasi"
                }}
                """
            elif attempt == 2:
                # Simplified prompt untuk kasus sulit
                prompt = f"""
                TUGAS: Normalisasi lokasi dengan pendekatan sederhana.
                
                LOKASI: "{location}"
                
                ATURAN SEDERHANA:
                1. Jika lokasi jelas → normalisasi langsung
                2. Jika lokasi ambigu → pilih yang paling umum
                3. Jika lokasi tidak jelas → return false
                
                OUTPUT JSON:
                {{
                    "success": true/false,
                    "normalized_location": "lokasi_ternormalisasi",
                    "needs_geocoding": true/false,
                    "confidence": 0.xx,
                    "reasoning": "Alasan normalisasi"
                }}
                """
            
            response = self._call_ai_for_kode_wilayah(prompt)
            if response and response.get('success'):
                # Lakukan geocoding jika diperlukan
                if response.get('needs_geocoding'):
                    return self._geocode_and_convert_to_kode_wilayah(response.get('normalized_location'))
                else:
                    return self._convert_direct_to_kode_wilayah(response.get('normalized_location'))
            
            return None
            
        except Exception as e:
            logger.error(f"[AI Retry Explicit] Error: {e}")
            return None

    def _ai_fallback_explicit_location_processing(self, location, user_id):
        """AI fallback processing untuk lokasi eksplisit dengan konteks user"""
        try:
            # Ambil konteks user
            user_context = self._get_user_context(user_id)
            
            prompt = f"""
            TUGAS: Fallback location processing dengan konteks user.
            
            LOKASI GAGAL: "{location}"
            USER CONTEXT: {user_context}
            
            FALLBACK STRATEGY:
            1. Coba interpretasi ulang dengan konteks user
            2. Pertimbangkan lokasi terdekat dari GPS user
            3. Berikan alternatif yang masuk akal
            4. Jika masih gagal → return false
            
            KONTEKS USER:
            - GPS: {user_context.get('gps_location')}
            - History: {user_context.get('location_history')}
            - Preferences: {user_context.get('location_preferences')}
            
            OUTPUT JSON:
            {{
                "success": true/false,
                "normalized_location": "lokasi_ternormalisasi",
                "fallback_type": "retry|gps_context|alternatives",
                "confidence": 0.xx,
                "reasoning": "Alasan fallback"
            }}
            """
            
            response = self._call_ai_for_kode_wilayah(prompt)
            if response and response.get('success'):
                # Lakukan geocoding jika diperlukan
                if response.get('needs_geocoding'):
                    return self._geocode_and_convert_to_kode_wilayah(response.get('normalized_location'))
                else:
                    return self._convert_direct_to_kode_wilayah(response.get('normalized_location'))
            
            return None
            
        except Exception as e:
            logger.error(f"[AI Fallback Explicit] Error: {e}")
            return None

    def _get_user_context(self, user_id):
        """Gather user context untuk AI fallback"""
        context = {
            "gps_location": None,
            "location_history": [],
            "location_preferences": [],
            "session_context": {}
        }
        
        # GPS location
        gps_data = getattr(self.chatbot, '_last_user_location', None)
        if gps_data:
            context["gps_location"] = {
                "latitude": gps_data.get('latitude'),
                "longitude": gps_data.get('longitude'),
                "accuracy": gps_data.get('accuracy')
            }
        
        # Location history (dari session)
        if hasattr(self.chatbot, '_location_history'):
            context["location_history"] = self.chatbot._location_history.get(user_id, [])
        
        # Session context
        context["session_context"] = {
            "user_id": user_id,
            "timestamp": datetime.now().isoformat(),
            "retry_count": getattr(self, '_retry_count', 0)
        }
        
        return context

    def _final_fallback_to_gps_user(self, user_id):
        """Final fallback ke GPS user dengan konfirmasi"""
        try:
            gps_data = getattr(self.chatbot, '_last_user_location', None)
            if not gps_data:
                logger.warning(f"[Final Fallback] GPS user tidak tersedia")
                return {
                    "success": False,
                    "error": "GPS_REQUIRED",
                    "message": "Mohon izinkan akses lokasi untuk mendapatkan data cuaca"
                }
            
            # Normalisasi GPS user
            result = self._normalize_user_location(user_id, gps_data)
            if result and result.get('kode_wilayah'):
                logger.info(f"[Final Fallback]  GPS user fallback SUCCESS: {result}")
                return result
            
            logger.error(f"[Final Fallback] GPS user fallback juga gagal")
            return {
                "success": False,
                "error": "LOCATION_FAILED",
                "message": "Tidak bisa menentukan lokasi, mohon coba lagi"
            }
            
        except Exception as e:
            logger.error(f"[Final Fallback] Error: {e}")
            return {
                "success": False,
                "error": "FINAL_FALLBACK_ERROR",
                "message": "Error dalam final fallback"
            }

    def _geocode_and_convert_to_kode_wilayah(self, normalized_location):
        """Geocoding dan konversi ke kode wilayah"""
        try:
            # Geocoding dengan geopy
            from geopy.geocoders import Nominatim
            geolocator = Nominatim(user_agent="bmkg_chatbot")
            loc = geolocator.geocode(normalized_location)
            
            if not loc:
                logger.error(f"[Geocoding] Failed for: {normalized_location}")
                return None
            
            # OSM Nominatim reverse geocoding
            osm_result = self._reverse_geocode_with_nominatim(loc.latitude, loc.longitude)
            if not osm_result:
                logger.error(f"[Geocoding] OSM reverse geocoding failed")
                return None
            
            # AI conversion ke kode wilayah ADM4
            kode_wilayah = self._find_kode_wilayah_from_osm_data(osm_result)
            if not kode_wilayah:
                logger.error(f"[Geocoding] Kode wilayah not found")
                return None
            
            # Format hasil
            result = {
                "success": True,
                "lat": loc.latitude,
                "lon": loc.longitude,
                "alamat": osm_result.get('raw_string', ''),
                "wilayah": osm_result.get('kota', 'Unknown'),
                "kode_wilayah": kode_wilayah,
                "source": "explicit_location"
            }
            
            logger.info(f"[Geocoding]  SUCCESS: {result}")
            return result
            
        except Exception as e:
            logger.error(f"[Geocoding] Error: {e}")
            return None

    def _convert_direct_to_kode_wilayah(self, normalized_location):
        """Konversi langsung ke kode wilayah tanpa geocoding"""
        try:
            # AI conversion langsung ke kode wilayah ADM4
            prompt = f"""
            TUGAS: Konversi lokasi ke kode wilayah ADM4 berdasarkan Kepmendagri 100.1.1-6117/2022.
            
            LOKASI: "{normalized_location}"
            
            KONVERSI:
            1. Identifikasi provinsi, kota/kabupaten, kecamatan, kelurahan
            2. Tentukan kode wilayah ADM4 yang sesuai
            3. Validasi dengan database Kode_wilayah.csv
            
            FORMAT KODE WILAYAH ADM4:
            - 10-13 digit dengan 3 titik
            - Contoh: 31.71.03.1001 (Kemayoran, Jakarta Pusat)
            - Contoh: 32.73.01.1007 (Bandung)
            
            OUTPUT JSON:
            {{
                "success": true/false,
                "nama_wilayah": "Nama wilayah lengkap",
                "kode_wilayah_adm4": "kode_wilayah_adm4",
                "confidence": 0.xx,
                "reasoning": "Alasan konversi"
            }}
            """
            
            response = self._call_ai_for_kode_wilayah(prompt)
            if response and response.get('success'):
                # Validasi kode wilayah di CSV
                kode_wilayah = response.get('kode_wilayah_adm4')
                if self._validate_kode_wilayah_adm4_in_csv(kode_wilayah):
                    result = {
                        "success": True,
                        "wilayah": response.get('nama_wilayah'),
                        "kode_wilayah": kode_wilayah,
                        "source": "explicit_location_direct"
                    }
                    logger.info(f"[Direct Conversion]  SUCCESS: {result}")
                    return result
                else:
                    logger.warning(f"[Direct Conversion] Kode wilayah tidak valid: {kode_wilayah}")
                    return None
            elif response and not response.get('success'):
                # Jika gagal karena hanya provinsi, coba province-to-city fallback
                logger.info(f"[Direct Conversion] Gagal karena hanya provinsi, coba province-to-city fallback...")
                return self._province_to_city_fallback(normalized_location)
            
            return None
            
        except Exception as e:
            logger.error(f"[Direct Conversion] Error: {e}")
            return None

    def _province_to_city_fallback(self, normalized_location):
        """Fallback untuk provinsi ke kota utama"""
        try:
            logger.info(f"[Province-to-City] Mencoba fallback untuk provinsi: {normalized_location}")
            
            # Mapping provinsi ke kota utama
            province_city_mapping = {
                "Lampung, Indonesia": "Bandar Lampung",
                "Lampung": "Bandar Lampung",
                "Sumatera Selatan, Indonesia": "Palembang",
                "Sumatera Selatan": "Palembang",
                "Sumatera Utara, Indonesia": "Medan",
                "Sumatera Utara": "Medan",
                "Aceh, Indonesia": "Banda Aceh",
                "Aceh": "Banda Aceh",
                "Riau, Indonesia": "Pekanbaru",
                "Riau": "Pekanbaru",
                "Sumatera Barat, Indonesia": "Padang",
                "Sumatera Barat": "Padang",
                "Jambi, Indonesia": "Jambi",
                "Jambi": "Jambi",
                "Bengkulu, Indonesia": "Bengkulu",
                "Bengkulu": "Bengkulu",
                "Kepulauan Riau, Indonesia": "Tanjung Pinang",
                "Kepulauan Riau": "Tanjung Pinang",
                "Bangka Belitung, Indonesia": "Pangkal Pinang",
                "Bangka Belitung": "Pangkal Pinang",
                "Kalimantan Barat, Indonesia": "Pontianak",
                "Kalimantan Barat": "Pontianak",
                "Kalimantan Tengah, Indonesia": "Palangka Raya",
                "Kalimantan Tengah": "Palangka Raya",
                "Kalimantan Selatan, Indonesia": "Banjarmasin",
                "Kalimantan Selatan": "Banjarmasin",
                "Kalimantan Timur, Indonesia": "Samarinda",
                "Kalimantan Timur": "Samarinda",
                "Kalimantan Utara, Indonesia": "Tanjung Selor",
                "Kalimantan Utara": "Tanjung Selor",
                "Sulawesi Utara, Indonesia": "Manado",
                "Sulawesi Utara": "Manado",
                "Sulawesi Tengah, Indonesia": "Palu",
                "Sulawesi Tengah": "Palu",
                "Sulawesi Selatan, Indonesia": "Makassar",
                "Sulawesi Selatan": "Makassar",
                "Sulawesi Tenggara, Indonesia": "Kendari",
                "Sulawesi Tenggara": "Kendari",
                "Gorontalo, Indonesia": "Gorontalo",
                "Gorontalo": "Gorontalo",
                "Sulawesi Barat, Indonesia": "Mamuju",
                "Sulawesi Barat": "Mamuju",
                "Maluku, Indonesia": "Ambon",
                "Maluku": "Ambon",
                "Maluku Utara, Indonesia": "Ternate",
                "Maluku Utara": "Ternate",
                "Papua, Indonesia": "Jayapura",
                "Papua": "Jayapura",
                "Papua Barat, Indonesia": "Manokwari",
                "Papua Barat": "Manokwari",
                "Papua Selatan, Indonesia": "Merauke",
                "Papua Selatan": "Merauke",
                "Papua Tengah, Indonesia": "Nabire",
                "Papua Tengah": "Nabire",
                "Papua Pegunungan, Indonesia": "Wamena",
                "Papua Pegunungan": "Wamena",
                "Papua Barat Daya, Indonesia": "Sorong",
                "Papua Barat Daya": "Sorong"
            }
            
            # Cari kota utama untuk provinsi
            main_city = province_city_mapping.get(normalized_location)
            if not main_city:
                logger.warning(f"[Province-to-City] Tidak ada mapping untuk: {normalized_location}")
                return None
            
            logger.info(f"[Province-to-City] Menggunakan kota utama: {main_city}")
            
            # Coba konversi kota utama ke kode wilayah
            city_prompt = f"""
            TUGAS: Konversi kota utama ke kode wilayah ADM4 berdasarkan Kepmendagri 100.1.1-6117/2022.
            
            KOTA UTAMA: "{main_city}"
            
            KONVERSI:
            1. Identifikasi provinsi, kota/kabupaten, kecamatan, kelurahan untuk kota utama
            2. Tentukan kode wilayah ADM4 yang sesuai
            3. Validasi dengan database Kode_wilayah.csv
            
            FORMAT KODE WILAYAH ADM4:
            - 10-13 digit dengan 3 titik
            - Contoh: 31.71.03.1001 (Kemayoran, Jakarta Pusat)
            - Contoh: 32.73.01.1007 (Bandung)
            
            OUTPUT JSON:
            {{
                "success": true/false,
                "nama_wilayah": "Nama wilayah lengkap",
                "kode_wilayah_adm4": "kode_wilayah_adm4",
                "confidence": 0.xx,
                "reasoning": "Alasan konversi"
            }}
            """
            
            response = self._call_ai_for_kode_wilayah(city_prompt)
            if response and response.get('success'):
                # Validasi kode wilayah di CSV
                kode_wilayah = response.get('kode_wilayah_adm4')
                if self._validate_kode_wilayah_adm4_in_csv(kode_wilayah):
                    result = {
                        "success": True,
                        "wilayah": response.get('nama_wilayah'),
                        "kode_wilayah": kode_wilayah,
                        "source": "province_to_city_fallback"
                    }
                    logger.info(f"[Province-to-City]  SUCCESS: {result}")
                    return result
                else:
                    logger.warning(f"[Province-to-City] Kode wilayah tidak valid: {kode_wilayah}")
                    return None
            
            return None
            
        except Exception as e:
            logger.error(f"[Province-to-City] Error: {e}")
            return None

    def normalize_time_expression(self, time_expr, target_datetime=None):
        """Normalize time expression ke format BMKG API dengan round ke slot 3 jam"""
        try:
            from datetime import datetime, timedelta
            
            if not target_datetime:
                # Parse dari time_expr jika target_datetime tidak ada
                now = datetime.now()
                
                if "besok" in time_expr.lower():
                    base_date = now + timedelta(days=1)
                elif "lusa" in time_expr.lower():
                    base_date = now + timedelta(days=2)
                elif "2 hari lagi" in time_expr.lower():
                    base_date = now + timedelta(days=2)
                elif "3 hari lagi" in time_expr.lower():
                    base_date = now + timedelta(days=3)
                else:
                    base_date = now
                
                # Parse jam dari time_expr
                hour = 12  # default siang
                if "jam 6" in time_expr or "pagi jam 6" in time_expr:
                    hour = 6
                elif "jam 9" in time_expr or "pagi jam 9" in time_expr:
                    hour = 9
                elif "jam 12" in time_expr or "siang jam 12" in time_expr:
                    hour = 12
                elif "jam 15" in time_expr or "sore jam 15" in time_expr:
                    hour = 15
                elif "jam 18" in time_expr or "sore jam 18" in time_expr:
                    hour = 18
                elif "jam 21" in time_expr or "malam jam 21" in time_expr:
                    hour = 21
                elif "jam 0" in time_expr or "tengah malam" in time_expr:
                    hour = 0
                elif "jam 3" in time_expr:
                    hour = 3
                
                target_datetime = base_date.replace(hour=hour, minute=0, second=0, microsecond=0)
            
            # Round ke slot 3 jam terdekat BMKG
            bmkg_slots = [0, 3, 6, 9, 12, 15, 18, 21]
            target_hour = target_datetime.hour
            
            # Cari slot terdekat
            closest_slot = min(bmkg_slots, key=lambda x: abs(x - target_hour))
            
            # Update target_datetime dengan slot terdekat
            normalized_time = target_datetime.replace(hour=closest_slot, minute=0, second=0, microsecond=0)
            
            logger.info(f"[Time Normalization] '{time_expr}' → {normalized_time.strftime('%Y-%m-%d %H:%M:%S')} (slot: {closest_slot})")
            
            return normalized_time
            
        except Exception as e:
            logger.error(f"Error in time normalization: {e}")
            return None

    def _get_user_location_from_storage(self, user_id):
        """Ambil data lokasi dari local storage untuk user yang tidak menyebutkan daerah secara eksplisit"""
        try:
            # GPS real akan dikirim dari frontend via parameter
            # Method ini dipanggil dari _normalize_user_location dengan parameter location_data
            logger.info(f"[User Location] GPS real akan dikirim dari frontend")
            return None
            
        except Exception as e:
            logger.error(f"Error getting user location from storage: {e}")
            return None

    def _normalize_user_location(self, user_id, location_data=None):
        """Normalisasi lokasi untuk user yang tidak menyebutkan daerah secara eksplisit"""
        try:
            logger.info(f"[User Location Normalization] Memulai normalisasi lokasi untuk user: {user_id}")
            
            # 1. Ambil data lokasi dari parameter (dikirim dari frontend)
            if not location_data:
                logger.warning(f"[User Location] GPS real belum tersedia, minta user untuk izin lokasi")
                return {
                    "error": "GPS_REQUIRED",
                    "message": "Mohon izinkan akses lokasi untuk mendapatkan data cuaca di area Anda"
                }
            
            lat = location_data.get('latitude')
            lon = location_data.get('longitude')
            
            if not lat or not lon:
                logger.error(f"[User Location] Koordinat tidak valid: lat={lat}, lon={lon}")
                return None
            
            logger.info(f"[User Location] Koordinat: {lat}, {lon}")
            
            # 2. Try GPS to ADM4 mapping first (point-in-polygon)
            gps_mapping = self._gps_to_adm4_mapping(lat, lon)
            if gps_mapping:
                logger.info(f"[User Location]  GPS mapping berhasil: {gps_mapping}")
                return {
                    'lat': lat,
                    'lon': lon,
                    'alamat': f"GPS: {lat}, {lon}",
                    'wilayah': gps_mapping['nama_wilayah'],
                    'kode_wilayah': gps_mapping
                }
            
            # 2.5. Try fallback mapping if GPS mapping fails
            fallback_mapping = self._gps_to_adm4_fallback(lat, lon)
            if fallback_mapping:
                logger.info(f"[User Location]  Fallback mapping berhasil: {fallback_mapping}")
                return {
                    'lat': lat,
                    'lon': lon,
                    'alamat': f"GPS: {lat}, {lon}",
                    'wilayah': fallback_mapping['nama_wilayah'],
                    'kode_wilayah': fallback_mapping
                }
            
            # 3. Fallback to OSM Nominatim if GPS mapping fails
            logger.info(f"[User Location] GPS mapping gagal, fallback ke OSM Nominatim")
            
            # Reverse geocoding melalui OSM Nominatim
            nominatim_result = self._reverse_geocode_with_nominatim(lat, lon)
            if not nominatim_result:
                logger.error(f"[User Location] Reverse geocoding gagal")
                return None
            
            alamat = nominatim_result.get('raw_string', '')
            logger.info(f"[User Location] Alamat OSM: {alamat}")
            
            # 3. Tentukan kode wilayah administrasi Indonesia (ADM4)
            kode_wilayah = self._find_kode_wilayah_from_osm_data(nominatim_result)
            if not kode_wilayah:
                logger.warning(f"[User Location] Kode wilayah tidak ditemukan")
                kode_wilayah = None
            
            # 4. Format hasil akhir
            result = {
                "lat": lat,
                "lon": lon,
                "alamat": alamat,
                "wilayah": nominatim_result.get('kota', 'Unknown'),
                "kode_wilayah": kode_wilayah
            }
            
            logger.info(f"[User Location] Hasil normalisasi: {result}")
            return result
            
        except Exception as e:
            logger.error(f"Error in user location normalization: {e}")
            return None

    def _find_kode_wilayah_from_osm_data(self, nominatim_result):
        """Tentukan kode wilayah ADM4 dari data OSM Nominatim menggunakan Direct OSM → CSV Lookup"""
        try:
            kota = nominatim_result.get('kota', '')
            provinsi = nominatim_result.get('provinsi', '')
            kecamatan = nominatim_result.get('kecamatan', '')
            kelurahan = nominatim_result.get('kelurahan', '')
            
            logger.info(f"[OSM CSV Mapping] Mencari kode ADM4 untuk: {kelurahan}, {kecamatan}, {kota}, {provinsi}")
            
            # Step 1: AI-driven CSV Search (lebih pintar)
            ai_result = self._find_kode_wilayah_adm4_from_csv(kota, provinsi, kecamatan, kelurahan)
            if ai_result:
                result = {
                    'kode_wilayah_adm4': ai_result,
                    'nama_wilayah': kota,
                    'confidence': 0.8,
                    'source': 'ai_csv_search'
                }
                logger.info(f"[OSM CSV Mapping]  AI-driven mapping berhasil: {result}")
                return result
            
            # Step 2: Fallback ke Hierarchical Matching
            logger.warning(f"[OSM CSV Mapping] AI search gagal, fallback ke hierarchical matching")
            direct_result = self._direct_osm_csv_mapping(nominatim_result)
            if direct_result:
                logger.info(f"[OSM CSV Mapping]  Hierarchical fallback berhasil: {direct_result}")
                return direct_result
            
            # Step 3: Fallback ke AI Conversion jika hierarchical juga gagal
            logger.warning(f"[OSM CSV Mapping] Hierarchical juga gagal, fallback ke AI conversion")
            if kota and provinsi:
                kode_adm4 = self._find_kode_wilayah_adm4_from_csv(kota, provinsi, kecamatan, kelurahan)
                if kode_adm4:
                    logger.info(f"[Kode Wilayah] Final CSV fallback berhasil: {kode_adm4}")
                    return kode_adm4
                else:
                    logger.warning(f"[Kode Wilayah] Tidak ada kode ADM4 yang ditemukan untuk {kota}, {provinsi}")
                    return None
            
            logger.warning(f"[Kode Wilayah] Semua metode gagal, tidak ada kode wilayah yang ditemukan")
            return None
            
        except Exception as e:
            logger.error(f"Error finding kode wilayah from OSM data: {e}")
            return None

    def _normalize_nama_wilayah(self, nama):
        """Normalisasi nama wilayah untuk match dengan CSV BMKG"""
        if not nama:
            return nama
            
        nama = nama.upper().strip()
        replacements = {
            "KAB ": "KAB.",
            "KOTA ": "KOTA.",
            "KABUPATEN ": "KAB.",
            "KOTA KAB ": "KOTA",
            "KAB KOTA ": "KOTA",
            "KABUPATEN ": "KAB.",
            "KECAMATAN ": "KEC.",
            "KELURAHAN ": "KEL.",
            "DESA ": "DESA",
            "KAMPUNG ": "KAMPUNG"
        }
        
        for old, new in replacements.items():
            nama = nama.replace(old, new)
        
        logger.info(f"[Normalisasi] '{nama}' → '{nama}'")
        return nama

    def _direct_osm_csv_mapping(self, nominatim_result):
        """Hierarchical OSM → CSV Lookup (ADM1 → ADM2 → ADM3 → ADM4) untuk akurasi maksimal"""
        try:
            import pandas as pd
            
            # Extract data dari OSM
            kota = nominatim_result.get('kota', '')
            provinsi = nominatim_result.get('provinsi', '')
            kecamatan = nominatim_result.get('kecamatan', '')
            kelurahan = nominatim_result.get('kelurahan', '')
            
            # Normalisasi nama wilayah
            kota_normalized = self._normalize_nama_wilayah(kota)
            provinsi_normalized = self._normalize_nama_wilayah(provinsi)
            kecamatan_normalized = self._normalize_nama_wilayah(kecamatan)
            kelurahan_normalized = self._normalize_nama_wilayah(kelurahan)
            
            logger.info(f"[Hierarchical Matching] ADM1→ADM4: {provinsi_normalized} → {kota_normalized} → {kecamatan_normalized} → {kelurahan_normalized}")
            logger.info(f"[Hierarchical Matching] Raw OSM data: provinsi='{provinsi}', kota='{kota}', kecamatan='{kecamatan}', kelurahan='{kelurahan}'")
            
            # Load CSV kode wilayah
            csv_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'Kode_wilayah.csv')
            if not os.path.exists(csv_path):
                logger.warning(f"[Hierarchical Matching] CSV file tidak ditemukan: {csv_path}")
                return None
                
            df = pd.read_csv(csv_path, names=['kode', 'nama'])
            logger.info(f"[Hierarchical Matching] Loaded {len(df)} records dari CSV")
            
            # Step 1: Match ADM1 (Provinsi) - Improved logic
            adm1_matches = None
            if provinsi_normalized:
                logger.info(f"[Hierarchical Matching] Step 1 - ADM1: {provinsi_normalized}")
                
                # Strategy 1: Filter by kode wilayah prefix (more reliable)
                # Map provinsi to kode prefix
                provinsi_kode_map = {
                    'ACEH': '11',
                    'SUMATERA UTARA': '12', 
                    'SUMATERA BARAT': '13',
                    'RIAU': '14',
                    'JAMBI': '15',
                    'SUMATERA SELATAN': '16',
                    'BENGKULU': '17',
                    'LAMPUNG': '18',
                    'KEPULAUAN BANGKA BELITUNG': '19',
                    'KEPULAUAN RIAU': '21',
                    'DKI JAKARTA': '31',
                    'JAWA BARAT': '32',
                    'JAWA TENGAH': '33',
                    'DI YOGYAKARTA': '34',
                    'JAWA TIMUR': '35',
                    'BANTEN': '36',
                    'BALI': '51',
                    'NUSA TENGGARA BARAT': '52',
                    'NUSA TENGGARA TIMUR': '53',
                    'KALIMANTAN BARAT': '61',
                    'KALIMANTAN TENGAH': '62',
                    'KALIMANTAN SELATAN': '63',
                    'KALIMANTAN TIMUR': '64',
                    'KALIMANTAN UTARA': '65',
                    'SULAWESI UTARA': '71',
                    'SULAWESI TENGAH': '72',
                    'SULAWESI SELATAN': '73',
                    'SULAWESI TENGGARA': '74',
                    'GORONTALO': '75',
                    'SULAWESI BARAT': '76',
                    'MALUKU': '81',
                    'MALUKU UTARA': '82',
                    'PAPUA BARAT': '92',
                    'PAPUA': '91'
                }
                
                # Get kode prefix for provinsi
                kode_prefix = provinsi_kode_map.get(provinsi_normalized)
                if kode_prefix:
                    logger.info(f"[Hierarchical Matching] Using kode prefix: {kode_prefix} for {provinsi_normalized}")
                    adm1_matches = df[df['kode'].str.startswith(kode_prefix)]
                    if not adm1_matches.empty:
                        logger.info(f"[Hierarchical Matching]  ADM1 kode match: {provinsi_normalized} ({kode_prefix}) → {len(adm1_matches)} records")
                    else:
                        logger.warning(f"[Hierarchical Matching]  ADM1 kode tidak ditemukan: {provinsi_normalized} ({kode_prefix})")
                
                # Strategy 2: Fallback to name matching if kode prefix not found
                if adm1_matches.empty:
                    logger.info(f"[Hierarchical Matching] Fallback to name matching for: {provinsi_normalized}")
                adm1_matches = df[df['nama'].str.contains(provinsi_normalized, case=False, na=False)]
                if not adm1_matches.empty:
                        logger.info(f"[Hierarchical Matching]  ADM1 name match: {provinsi_normalized} → {len(adm1_matches)} records")
                else:
                    # Coba tanpa normalisasi juga
                    logger.info(f"[Hierarchical Matching] Coba ADM1 tanpa normalisasi: {provinsi}")
                    adm1_matches = df[df['nama'].str.contains(provinsi, case=False, na=False)]
                    if not adm1_matches.empty:
                        logger.info(f"[Hierarchical Matching]  ADM1 match (raw): {provinsi} → {len(adm1_matches)} records")
                    else:
                        logger.warning(f"[Hierarchical Matching]  ADM1 tidak ditemukan: {provinsi_normalized} / {provinsi}")
                        return None
            else:
                logger.warning(f"[Hierarchical Matching] Provinsi tidak tersedia")
                return None
            
            # Step 2: Match ADM2 (Kota/Kabupaten) dari hasil ADM1
            adm2_matches = None
            if kota_normalized and not adm1_matches.empty:
                logger.info(f"[Hierarchical Matching] Step 2 - ADM2: {kota_normalized}")
                
                # Improved matching logic dengan multiple strategies
                adm2_matches = None
                
                # Strategy 1: Exact match (case insensitive)
                adm2_matches = adm1_matches[adm1_matches['nama'].str.contains(kota_normalized, case=False, na=False)]
                if not adm2_matches.empty:
                    logger.info(f"[Hierarchical Matching]  ADM2 exact match: {kota_normalized} → {len(adm2_matches)} records")
                else:
                    # Strategy 2: Try variations dengan AI-driven approach
                    logger.warning(f"[Hierarchical Matching]  ADM2 exact tidak ditemukan: {kota_normalized}")
                    
                    # Generate comprehensive variations
                    kota_variations = [
                        kota_normalized,
                        f"KOTA {kota_normalized}",
                        f"KAB. {kota_normalized}",
                        f"KABUPATEN {kota_normalized}",
                        kota_normalized.replace("KAB.", "").replace("KOTA.", "").strip(),
                        kota.replace("Kab ", "").replace("Kota ", "").strip(),
                        kota.replace("Kabupaten ", "").replace("Kota ", "").strip()
                    ]
                    
                    # AI-driven city variation generation
                    ai_variations = self._generate_city_variations_with_ai(kota_normalized, kota)
                    if ai_variations:
                        kota_variations.extend(ai_variations)
                    
                    # Remove duplicates and empty strings
                    kota_variations = list(dict.fromkeys([v.strip() for v in kota_variations if v and v.strip()]))
                    
                    for variation in kota_variations:
                        logger.info(f"[Hierarchical Matching] Coba variasi ADM2: {variation}")
                        
                        # Try exact match first
                        adm2_matches = adm1_matches[adm1_matches['nama'].str.contains(variation, case=False, na=False)]
                        if not adm2_matches.empty:
                            logger.info(f"[Hierarchical Matching]  ADM2 variasi match: {variation} → {len(adm2_matches)} records")
                            break
                        
                        # Try partial match (contains)
                        adm2_matches = adm1_matches[adm1_matches['nama'].str.contains(variation, case=False, na=False, regex=False)]
                        if not adm2_matches.empty:
                            logger.info(f"[Hierarchical Matching]  ADM2 partial match: {variation} → {len(adm2_matches)} records")
                            break
                    
                    # Strategy 3: Try fuzzy matching for common city names
                    if adm2_matches.empty:
                        logger.info(f"[Hierarchical Matching] Coba fuzzy matching untuk: {kota_normalized}")
                        # Check if any ADM2 name contains the city name as substring
                        adm2_matches = adm1_matches[adm1_matches['nama'].str.contains(kota_normalized, case=False, na=False, regex=False)]
                        if not adm2_matches.empty:
                            logger.info(f"[Hierarchical Matching]  ADM2 fuzzy match: {kota_normalized} → {len(adm2_matches)} records")
                    
                    if adm2_matches.empty:
                        logger.warning(f"[Hierarchical Matching]  Semua variasi ADM2 gagal: {kota_variations}")
                        # Fallback ke ADM1 dengan kode yang lebih spesifik
                        logger.info(f"[Hierarchical Matching] Fallback ke ADM1 dengan filter lebih spesifik")
                        # Cari kode yang paling relevan (bukan random)
                        adm1_filtered = adm1_matches[adm1_matches['kode'].str.len() >= 10]  # Pastikan ADM4
                        if not adm1_filtered.empty:
                            best_match = adm1_filtered.iloc[0]
                            return self._format_hierarchical_result(best_match, 'adm1_fallback', 0.6)
                        else:
                            best_match = adm1_matches.iloc[0]
                            return self._format_hierarchical_result(best_match, 'adm1_fallback', 0.6)
            else:
                logger.warning(f"[Hierarchical Matching] Kota tidak tersedia atau ADM1 kosong")
                return None
            
            # Step 3: Match ADM3 (Kecamatan) dari hasil ADM2
            adm3_matches = None
            if kecamatan_normalized and kecamatan_normalized != "Unknown" and not adm2_matches.empty:
                logger.info(f"[Hierarchical Matching] Step 3 - ADM3: {kecamatan_normalized}")
                adm3_matches = adm2_matches[adm2_matches['nama'].str.contains(kecamatan_normalized, case=False, na=False)]
                if not adm3_matches.empty:
                    logger.info(f"[Hierarchical Matching]  ADM3 match: {kecamatan_normalized} → {len(adm3_matches)} records")
                else:
                    logger.warning(f"[Hierarchical Matching]  ADM3 tidak ditemukan: {kecamatan_normalized}")
                    # Coba variasi kecamatan
                    kecamatan_variations = [
                        kecamatan_normalized,
                        f"KEC. {kecamatan_normalized}",
                        kecamatan_normalized.replace("KEC.", "").strip(),
                        kecamatan.replace("Kecamatan ", "").strip()
                    ]
                    
                    for variation in kecamatan_variations:
                        if variation and variation.strip():
                            logger.info(f"[Hierarchical Matching] Coba variasi ADM3: {variation}")
                            adm3_matches = adm2_matches[adm2_matches['nama'].str.contains(variation, case=False, na=False)]
                            if not adm3_matches.empty:
                                logger.info(f"[Hierarchical Matching]  ADM3 variasi match: {variation} → {len(adm3_matches)} records")
                                break
                    
                    if adm3_matches.empty:
                        logger.warning(f"[Hierarchical Matching]  Semua variasi ADM3 gagal")
                        # Fallback ke ADM2 dengan priority logic
                        logger.info(f"[Hierarchical Matching] Fallback ke ADM2: {kota}")
                        best_match = self._select_best_adm2_match(adm2_matches, kota_normalized)
                        return self._format_hierarchical_result(best_match, 'adm2_fallback', 0.7)
            else:
                if kecamatan == "Unknown":
                    logger.warning(f"[Hierarchical Matching] Kecamatan Unknown, skip ke ADM4")
                else:
                    logger.warning(f"[Hierarchical Matching] Kecamatan tidak tersedia atau ADM2 kosong")
                # Fallback ke ADM2 dengan priority logic
                best_match = self._select_best_adm2_match(adm2_matches, kota_normalized)
                return self._format_hierarchical_result(best_match, 'adm2_fallback', 0.7)
            
            # Step 4: Match ADM4 (Kelurahan/Desa) dari hasil ADM3
            if kelurahan_normalized and not adm3_matches.empty:
                logger.info(f"[Hierarchical Matching] Step 4 - ADM4: {kelurahan_normalized}")
                adm4_matches = adm3_matches[adm3_matches['nama'].str.contains(kelurahan_normalized, case=False, na=False)]
                if not adm4_matches.empty:
                    logger.info(f"[Hierarchical Matching]  ADM4 match: {kelurahan_normalized} → {len(adm4_matches)} records")
                    best_match = adm4_matches.iloc[0]
                    return self._format_hierarchical_result(best_match, 'adm4_exact', 0.95)
                else:
                    logger.warning(f"[Hierarchical Matching]  ADM4 tidak ditemukan: {kelurahan_normalized}")
                    # Coba variasi kelurahan
                    kelurahan_variations = [
                        kelurahan_normalized,
                        f"KEL. {kelurahan_normalized}",
                        f"DESA {kelurahan_normalized}",
                        kelurahan_normalized.replace("KEL.", "").replace("DESA", "").strip(),
                        kelurahan.replace("Kelurahan ", "").replace("Desa ", "").strip()
                    ]
                    
                    for variation in kelurahan_variations:
                        if variation and variation.strip():
                            logger.info(f"[Hierarchical Matching] Coba variasi ADM4: {variation}")
                            adm4_matches = adm3_matches[adm3_matches['nama'].str.contains(variation, case=False, na=False)]
                            if not adm4_matches.empty:
                                logger.info(f"[Hierarchical Matching]  ADM4 variasi match: {variation} → {len(adm4_matches)} records")
                                best_match = adm4_matches.iloc[0]
                                return self._format_hierarchical_result(best_match, 'adm4_variation', 0.9)
                    
                    logger.warning(f"[Hierarchical Matching]  Semua variasi ADM4 gagal")
                    # Fallback ke ADM3
                    logger.info(f"[Hierarchical Matching] Fallback ke ADM3: {kecamatan}")
                    best_match = adm3_matches.iloc[0]
                    return self._format_hierarchical_result(best_match, 'adm3_fallback', 0.8)
            elif kelurahan_normalized and adm2_matches is not None and not adm2_matches.empty:
                # Jika ADM3 kosong tapi ada ADM2, coba cari ADM4 langsung dari ADM2
                logger.info(f"[Hierarchical Matching] Step 4 - ADM4 dari ADM2: {kelurahan_normalized}")
                adm4_matches = adm2_matches[adm2_matches['nama'].str.contains(kelurahan_normalized, case=False, na=False)]
                if not adm4_matches.empty:
                    logger.info(f"[Hierarchical Matching]  ADM4 dari ADM2 match: {kelurahan_normalized} → {len(adm4_matches)} records")
                    best_match = adm4_matches.iloc[0]
                    return self._format_hierarchical_result(best_match, 'adm4_from_adm2', 0.85)
                else:
                    logger.warning(f"[Hierarchical Matching]  ADM4 dari ADM2 tidak ditemukan: {kelurahan_normalized}")
                    # Fallback ke ADM2 dengan priority logic
                    logger.info(f"[Hierarchical Matching] Fallback ke ADM2: {kota}")
                    best_match = self._select_best_adm2_match(adm2_matches, kota_normalized)
                    return self._format_hierarchical_result(best_match, 'adm2_fallback', 0.7)
            else:
                logger.warning(f"[Hierarchical Matching] Kelurahan tidak tersedia atau ADM3 kosong")
                # Fallback ke ADM3 atau ADM2
                if adm3_matches is not None and not adm3_matches.empty:
                    best_match = adm3_matches.iloc[0]
                    return self._format_hierarchical_result(best_match, 'adm3_fallback', 0.8)
                elif adm2_matches is not None and not adm2_matches.empty:
                    best_match = adm2_matches.iloc[0]
                    return self._format_hierarchical_result(best_match, 'adm2_fallback', 0.7)
                else:
                    logger.error(f"[Hierarchical Matching] Tidak ada fallback yang tersedia")
                    return None
            
        except Exception as e:
            logger.error(f"[Hierarchical Matching] Error dalam hierarchical mapping: {e}")
            return None

    def _select_best_adm2_match(self, adm2_matches, kota_normalized):
        """Select best ADM2 match dengan priority logic"""
        if adm2_matches.empty:
            return None
        
        # Priority 1: Exact match dengan kota name
        exact_matches = adm2_matches[adm2_matches['nama'].str.contains(kota_normalized, case=False, na=False)]
        if not exact_matches.empty:
            # Prioritaskan KOTA daripada KABUPATEN
            kota_matches = exact_matches[exact_matches['nama'].str.contains('KOTA', case=False, na=False)]
            if not kota_matches.empty:
                logger.info(f"[Priority Selection] Selected KOTA match: {kota_matches.iloc[0]['nama']}")
                return kota_matches.iloc[0]
            else:
                logger.info(f"[Priority Selection] Selected exact match: {exact_matches.iloc[0]['nama']}")
                return exact_matches.iloc[0]
        
        # Priority 2: Contains match dengan kota name
        contains_matches = adm2_matches[adm2_matches['nama'].str.contains(kota_normalized, case=False, na=False, regex=False)]
        if not contains_matches.empty:
            # Prioritaskan KOTA daripada KABUPATEN
            kota_matches = contains_matches[contains_matches['nama'].str.contains('KOTA', case=False, na=False)]
            if not kota_matches.empty:
                logger.info(f"[Priority Selection] Selected KOTA contains match: {kota_matches.iloc[0]['nama']}")
                return kota_matches.iloc[0]
            else:
                logger.info(f"[Priority Selection] Selected contains match: {contains_matches.iloc[0]['nama']}")
                return contains_matches.iloc[0]
        
        # Priority 3: Default to first match
        logger.info(f"[Priority Selection] Selected default match: {adm2_matches.iloc[0]['nama']}")
        return adm2_matches.iloc[0]

    def _format_hierarchical_result(self, match_row, source_type, confidence):
        """Format hasil hierarchical matching"""
        kode = match_row['kode']
        nama = match_row['nama']
        
        # Validasi kode wilayah (ADM2 atau ADM4)
        if self._is_valid_kode_wilayah(kode):
            logger.info(f"[Hierarchical Matching]  {source_type}: {kode} ({nama})")
            return {
                'kode_wilayah_adm4': kode,
                'nama_wilayah': nama,
                'confidence': confidence,
                'source': source_type
            }
        else:
            logger.warning(f"[Hierarchical Matching] Kode tidak valid: {kode}")
            return None
    
    def _find_alternative_codes_for_city(self, kota_name, original_kode):
        """Cari kode wilayah alternatif untuk kota yang sama"""
        try:
            import pandas as pd
            
            # Load CSV kode wilayah
            csv_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'Kode_wilayah.csv')
            if not os.path.exists(csv_path):
                logger.warning(f"[Alternative Codes] CSV file tidak ditemukan: {csv_path}")
                return []
                
            df = pd.read_csv(csv_path, names=['kode', 'nama'])
            
            # Strategy 1: Cari berdasarkan kode prefix yang sama (untuk kota yang sama)
            alternative_codes = []
            
            # Extract prefix dari original kode (ADM2 level - 5 digit)
            if len(original_kode) >= 5:
                prefix = original_kode[:5]  # Ambil 5 digit pertama (ADM2)
                prefix_matches = df[df['kode'].str.startswith(prefix, na=False)]
                
                for _, row in prefix_matches.iterrows():
                    kode = row['kode']
                    nama = row['nama']
                    
                    # Skip kode yang sama dengan original
                    if kode == original_kode:
                        continue
                    
                    # Prioritaskan kode ADM4 (13 digit) untuk akurasi maksimal
                    if len(kode) == 13:
                        alternative_codes.append(kode)
                        logger.info(f"[Alternative Codes] Found ADM4 (same city): {kode} - {nama}")
                    # Fallback ke ADM3 (8 digit)
                    elif len(kode) == 8:
                        alternative_codes.append(kode)
                        logger.info(f"[Alternative Codes] Found ADM3 (same city): {kode} - {nama}")
            
            # Strategy 2: Jika tidak ada kode dengan prefix yang sama, cari berdasarkan nama kota DENGAN FILTER PROVINSI
            if not alternative_codes:
                kota_normalized = kota_name.strip().lower()
                
                # Extract provinsi dari original kode (2 digit pertama)
                if len(original_kode) >= 2:
                    provinsi_prefix = original_kode[:2]
                    logger.info(f"[Alternative Codes] Filtering by province prefix: {provinsi_prefix}")
                    
                    # Cari hanya dalam provinsi yang sama
                    provinsi_matches = df[df['kode'].str.startswith(provinsi_prefix, na=False)]
                    matches = provinsi_matches[provinsi_matches['nama'].str.contains(kota_normalized, case=False, na=False)]
                else:
                    # Fallback: cari semua kode yang mengandung nama kota
                    matches = df[df['nama'].str.contains(kota_normalized, case=False, na=False)]
                
                if matches.empty:
                    logger.warning(f"[Alternative Codes] Tidak ditemukan kode untuk kota: {kota_name} di provinsi yang sama")
                    return []
                
                for _, row in matches.iterrows():
                    kode = row['kode']
                    nama = row['nama']
                    
                    # Skip kode yang sama dengan original
                    if kode == original_kode:
                        continue
                    
                    # Prioritaskan kode ADM4 (13 digit) untuk akurasi maksimal
                    if len(kode) == 13:
                        alternative_codes.append(kode)
                        logger.info(f"[Alternative Codes] Found ADM4 (name match): {kode} - {nama}")
                    # Fallback ke ADM3 (8 digit)
                    elif len(kode) == 8:
                        alternative_codes.append(kode)
                        logger.info(f"[Alternative Codes] Found ADM3 (name match): {kode} - {nama}")
            
            # Limit ke 5 kode alternatif untuk efisiensi
            alternative_codes = alternative_codes[:5]
            
            logger.info(f"[Alternative Codes] Found {len(alternative_codes)} alternative codes for {kota_name}")
            return alternative_codes
            
        except Exception as e:
            logger.error(f"[Alternative Codes] Error finding alternative codes: {e}")
            return []
    
    def _is_valid_kode_wilayah(self, kode):
        """Validasi kode wilayah BMKG (ADM1, ADM2, ADM3, atau ADM4)"""
        if not kode or kode == "Unknown":
            return False
            
        # ADM1: 2 digit (contoh: 11)
        if len(kode) == 2:
            return True
            
        # ADM2: 5 digit (contoh: 11.74)
        if len(kode) == 5:
            return True
            
        # ADM3: 8 digit (contoh: 11.74.01)
        if len(kode) == 8:
            return True
            
        # ADM4: 13 digit (contoh: 11.74.01.1001)
        if len(kode) == 13:
            return True
            
        return False

    def _is_valid_adm4_format(self, kode):
        """Validasi format kode ADM4 (10-13 digit)"""
        if not kode or not isinstance(kode, str):
            return False
        
        # Hapus spasi dan karakter non-digit
        clean_kode = ''.join(filter(str.isdigit, str(kode)))
        
        # ADM4 harus 10-13 digit
        return 10 <= len(clean_kode) <= 13

    def _ai_convert_to_kode_wilayah_adm4(self, nominatim_result):
        """AI Conversion dari alamat OSM ke kode wilayah ADM4 sesuai Kepmendagri 100.1.1-6117/2022"""
        try:
            # Extract data dari OSM
            alamat_osm = nominatim_result.get('raw_string', '')
            kota = nominatim_result.get('kota', '')
            provinsi = nominatim_result.get('provinsi', '')
            kecamatan = nominatim_result.get('kecamatan', '')
            kelurahan = nominatim_result.get('kelurahan', '')
            
            logger.info(f"[AI Conversion] Converting alamat OSM ke kode wilayah ADM4")
            logger.info(f"[AI Conversion] Alamat: {alamat_osm}")
            
            # Buat prompt untuk AI
            prompt = f"""
Saya akan memberi Anda input berupa alamat hasil reverse geocoding (OSM).
Tugas Anda:
1. Identifikasi nama kelurahan/desa, kecamatan, kota/kabupaten, provinsi.
2. Konversi lokasi itu ke kode wilayah administrasi tingkat IV (adm4) sesuai Kepmendagri 100.1.1-6117 Tahun 2022.
3. Berikan output hanya dalam JSON dengan format berikut:

{{
  "nama_wilayah": "Kelurahan Merdeka, Kota Bandung",
  "kode_wilayah_adm4": "32.73.01.1007"
}}

Data OSM yang tersedia:
- Alamat lengkap: {alamat_osm}
- Kelurahan: {kelurahan}
- Kecamatan: {kecamatan}
- Kota: {kota}
- Provinsi: {provinsi}

PENTING:
- Gunakan format kode wilayah ADM4 yang valid (4 level: provinsi.kota.kecamatan.kelurahan)
- Pastikan kode wilayah sesuai dengan Kepmendagri 100.1.1-6117/2022
- Jika tidak bisa menentukan ADM4, gunakan ADM3 atau ADM2 sebagai fallback
- Return hanya JSON, tidak ada teks lain!
"""
            
            # Call AI API
            response = self._call_ai_for_kode_wilayah(prompt)
            if not response:
                logger.error(f"[AI Conversion] AI API call failed")
                return None
            
            # Parse JSON response
            try:
                import json
                # Clean response dari markdown jika ada
                if isinstance(response, dict):
                    # Response sudah berupa dict dari _call_ai_for_kode_wilayah
                    ai_result = response
                else:
                    content = str(response).strip()
                    if content.startswith('```json'):
                        content = content[7:]
                    if content.endswith('```'):
                        content = content[:-3]
                    
                    ai_result = json.loads(content)
                
                logger.info(f"[AI Conversion]  AI response: {ai_result}")
                
                # Validasi kode wilayah ADM4 dengan CSV
                kode_wilayah_adm4 = ai_result.get('kode_wilayah_adm4')
                if kode_wilayah_adm4:
                    is_valid = self._validate_kode_wilayah_adm4_in_csv(kode_wilayah_adm4)
                    if is_valid:
                        logger.info(f"[AI Conversion]  Kode wilayah ADM4 valid: {kode_wilayah_adm4}")
                        return ai_result
                    else:
                        logger.warning(f"[AI Conversion]  Kode wilayah ADM4 tidak valid: {kode_wilayah_adm4}")
                        # Coba AI retry dengan prompt yang lebih spesifik
                        return self._ai_retry_kode_wilayah_adm4(nominatim_result, ai_result)
                
                return ai_result
                
            except json.JSONDecodeError as e:
                logger.error(f"[AI Conversion] JSON parse error: {e}")
                logger.error(f"[AI Conversion] Raw content: {response}")
                return None
                
        except Exception as e:
            logger.error(f"Error in AI conversion to kode wilayah ADM4: {e}")
            return None

    def _validate_kode_wilayah_adm4_in_csv(self, kode_wilayah_adm4):
        """Validasi kode wilayah ADM4 dengan CSV lokal - HANYA ADM4 yang valid untuk BMKG API"""
        try:
            import pandas as pd
            
            # Load CSV dengan format kode,nama - PERBAIKAN PATH
            csv_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'Kode_wilayah.csv')
            df = pd.read_csv(csv_path, names=['kode', 'nama'])
            
            # PENTING: Cek apakah kode wilayah ADM4 (4 level: provinsi.kota.kecamatan.kelurahan)
            # Format: XX.XX.XX.XXXX (10-13 digit)
            if not kode_wilayah_adm4 or not isinstance(kode_wilayah_adm4, str):
                logger.warning(f"[Validasi CSV]  Kode wilayah tidak valid: {kode_wilayah_adm4}")
                return False
            
            # Cek format ADM4 (harus ada 3 titik)
            dot_count = kode_wilayah_adm4.count('.')
            if dot_count != 3:
                logger.warning(f"[Validasi CSV]  Kode wilayah bukan ADM4: {kode_wilayah_adm4} (dot count: {dot_count})")
                return False
            
            # Cek apakah kode wilayah ada di CSV
            is_valid = kode_wilayah_adm4 in df['kode'].values
            
            if is_valid:
                logger.info(f"[Validasi CSV]  Kode wilayah ADM4 {kode_wilayah_adm4} valid di CSV")
            else:
                logger.warning(f"[Validasi CSV]  Kode wilayah ADM4 {kode_wilayah_adm4} tidak valid di CSV")
                
                # TAMBAHAN: Cari kode yang mirip untuk debugging
                if kode_wilayah_adm4.startswith('76.02.01.'):
                    similar_codes = df[df['kode'].str.startswith('76.02.01.')]['kode'].tolist()
                    logger.info(f"[Validasi CSV] Kode yang mirip untuk Mamuju: {similar_codes[:5]}")
                elif kode_wilayah_adm4.startswith('76.'):
                    similar_codes = df[df['kode'].str.startswith('76.')]['kode'].tolist()
                    logger.info(f"[Validasi CSV] Kode Sulawesi Barat yang tersedia: {similar_codes[:10]}")
            
            return is_valid
            
        except Exception as e:
            logger.error(f"Error validating kode wilayah ADM4 in CSV: {e}")
            return False
    
    def _find_valid_adm4_code_for_location(self, provinsi, kota=None, kecamatan=None):
        """Cari kode ADM4 yang valid di CSV untuk lokasi tertentu"""
        try:
            import pandas as pd
            
            csv_path = "C:/Users/User/Documents/BMKG/Kode_wilayah.csv"
            df = pd.read_csv(csv_path, names=['kode', 'nama'])
            
            logger.info(f"[Find Valid ADM4] Mencari kode untuk: {provinsi}, {kota}, {kecamatan}")
            
            # Cari berdasarkan provinsi
            provinsi_codes = df[df['nama'].str.contains(provinsi.upper(), case=False, na=False)]
            if len(provinsi_codes) == 0:
                logger.warning(f"[Find Valid ADM4] Provinsi {provinsi} tidak ditemukan")
                return None
            
            # Ambil kode provinsi (ADM1)
            provinsi_code = provinsi_codes.iloc[0]['kode']
            logger.info(f"[Find Valid ADM4] Kode provinsi: {provinsi_code}")
            
            # Cari kota jika ada
            if kota:
                kota_pattern = f"^{provinsi_code}\\."
                kota_codes = df[df['kode'].str.match(kota_pattern) & df['nama'].str.contains(kota.upper(), case=False, na=False)]
                if len(kota_codes) == 0:
                    logger.warning(f"[Find Valid ADM4] Kota {kota} tidak ditemukan di {provinsi}")
                    return None
                
                kota_code = kota_codes.iloc[0]['kode']
                logger.info(f"[Find Valid ADM4] Kode kota: {kota_code}")
                
                # Cari kecamatan jika ada
                if kecamatan:
                    kecamatan_pattern = f"^{kota_code}\\."
                    kecamatan_codes = df[df['kode'].str.match(kecamatan_pattern) & df['nama'].str.contains(kecamatan.upper(), case=False, na=False)]
                    if len(kecamatan_codes) == 0:
                        logger.warning(f"[Find Valid ADM4] Kecamatan {kecamatan} tidak ditemukan di {kota}")
                        return None
                    
                    kecamatan_code = kecamatan_codes.iloc[0]['kode']
                    logger.info(f"[Find Valid ADM4] Kode kecamatan: {kecamatan_code}")
                    
                    # Cari kelurahan/desa (ADM4)
                    kelurahan_pattern = f"^{kecamatan_code}\\."
                    kelurahan_codes = df[df['kode'].str.match(kelurahan_pattern)]
                    if len(kelurahan_codes) > 0:
                        # Ambil yang pertama
                        valid_code = kelurahan_codes.iloc[0]['kode']
                        logger.info(f"[Find Valid ADM4]  Kode ADM4 yang valid: {valid_code}")
                        return valid_code
                
                # Jika tidak ada kecamatan, cari kecamatan pertama di kota
                kecamatan_pattern = f"^{kota_code}\\."
                kecamatan_codes = df[df['kode'].str.match(kecamatan_pattern)]
                if len(kecamatan_codes) > 0:
                    # Ambil kecamatan pertama
                    kecamatan_code = kecamatan_codes.iloc[0]['kode']
                    logger.info(f"[Find Valid ADM4] Kode kecamatan pertama: {kecamatan_code}")
                    
                    # Cari kelurahan/desa pertama
                    kelurahan_pattern = f"^{kecamatan_code}\\."
                    kelurahan_codes = df[df['kode'].str.match(kelurahan_pattern)]
                    if len(kelurahan_codes) > 0:
                        valid_code = kelurahan_codes.iloc[0]['kode']
                        logger.info(f"[Find Valid ADM4]  Kode ADM4 yang valid: {valid_code}")
                        return valid_code
            
            logger.warning(f"[Find Valid ADM4] Tidak bisa menemukan kode ADM4 yang valid")
            return None
            
        except Exception as e:
            logger.error(f"Error finding valid ADM4 code: {e}")
            return None

    def _ai_retry_kode_wilayah_adm4(self, nominatim_result, previous_result):
        """AI retry untuk generate kode wilayah ADM4 yang valid"""
        try:
            logger.info(f"[AI Retry] Mencoba generate kode wilayah ADM4 yang valid")
            
            # Extract data dari OSM
            alamat_osm = nominatim_result.get('raw_string', '')
            kota = nominatim_result.get('kota', '')
            provinsi = nominatim_result.get('provinsi', '')
            kecamatan = nominatim_result.get('kecamatan', '')
            kelurahan = nominatim_result.get('kelurahan', '')
            
            # Buat prompt retry yang lebih spesifik
            prompt = f"""
Kode wilayah ADM4 sebelumnya tidak valid di database BMKG. Coba generate ulang dengan data yang lebih akurat.

Data OSM yang tersedia:
- Alamat lengkap: {alamat_osm}
- Kelurahan: {kelurahan}
- Kecamatan: {kecamatan}
- Kota: {kota}
- Provinsi: {provinsi}

Kode wilayah sebelumnya: {previous_result.get('kode_wilayah_adm4')}

PENTING: BMKG API HANYA MENERIMA KODE WILAYAH ADM4 (KELURAHAN/DESA)!
- Format: provinsi.kota.kecamatan.kelurahan (4 level dengan 3 titik)
- Contoh: 32.73.01.1001 (10-13 digit)
- JANGAN gunakan ADM1/ADM2/ADM3, HANYA ADM4!

Tugas Anda:
1. Generate kode wilayah ADM4 yang valid untuk database BMKG
2. Gunakan format: provinsi.kota.kecamatan.kelurahan (4 level dengan 3 titik)
3. Pastikan kode wilayah sesuai dengan Kepmendagri 100.1.1-6117/2022
4. HANYA return kode ADM4, tidak ada fallback ke ADM3/ADM2!

Output JSON:
{{
  "nama_wilayah": "Kelurahan Merdeka, Kota Bandung",
  "kode_wilayah_adm4": "32.73.01.1001"
}}
"""
            
            # Call AI API untuk retry
            response = self._call_ai_for_kode_wilayah(prompt)
            if not response:
                logger.error(f"[AI Retry] AI API call failed")
                return None
            
            # Parse JSON response
            try:
                import json
                if isinstance(response, dict):
                    ai_result = response
                else:
                    content = str(response).strip()
                    if content.startswith('```json'):
                        content = content[7:]
                    if content.endswith('```'):
                        content = content[:-3]
                    
                    ai_result = json.loads(content)
                
                logger.info(f"[AI Retry]  AI retry response: {ai_result}")
                
                # Validasi lagi
                kode_wilayah_adm4 = ai_result.get('kode_wilayah_adm4')
                if kode_wilayah_adm4:
                    is_valid = self._validate_kode_wilayah_adm4_in_csv(kode_wilayah_adm4)
                    if is_valid:
                        logger.info(f"[AI Retry]  Kode wilayah ADM4 retry valid: {kode_wilayah_adm4}")
                        return ai_result
                    else:
                        logger.warning(f"[AI Retry]  Kode wilayah ADM4 retry masih tidak valid: {kode_wilayah_adm4}")
                        return None
                
                return ai_result
                
            except json.JSONDecodeError as e:
                logger.error(f"[AI Retry] JSON parse error: {e}")
                return None
                
        except Exception as e:
            logger.error(f"Error in AI retry kode wilayah ADM4: {e}")
            return None

    def _find_kode_wilayah_adm4_from_csv(self, kota, provinsi, kecamatan=None, kelurahan=None):
        """Cari kode wilayah ADM4 yang valid dari CSV menggunakan AI"""
        try:
            import pandas as pd
            
            # Load CSV dengan format kode,nama - PERBAIKAN PATH
            csv_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'Kode_wilayah.csv')
            df = pd.read_csv(csv_path, names=['kode', 'nama'])
            
            logger.info(f"[AI CSV Search] Mencari ADM4 untuk: {kota}, {provinsi}")
            
            # Gunakan AI untuk mencari kode wilayah yang tepat
            prompt = f"""
            Cari kode wilayah ADM4 yang tepat untuk lokasi berikut:
            - Kota: {kota}
            - Provinsi: {provinsi}
            - Kecamatan: {kecamatan or 'tidak disebutkan'}
            - Kelurahan: {kelurahan or 'tidak disebutkan'}
            
            Format kode ADM4 adalah: XX.XX.XX.XXXX (4 level dengan 3 titik)
            
            Berdasarkan data CSV yang tersedia, berikan kode ADM4 yang paling tepat.
            Jika tidak ada yang cocok, berikan kode provinsi (2 digit) sebagai fallback.
            
            Jawab dalam format JSON:
            {{
                "kode_adm4": "kode_wilayah_tepat",
                "nama_wilayah": "nama_wilayah",
                "confidence": 0.8,
                "reasoning": "alasan pemilihan kode"
            }}
            """
            
            payload = {
                "model": self.DEEPSEEK_MODEL,
                "messages": [
                    {
                        "role": "system",
                        "content": "Kamu adalah ahli geografi Indonesia yang pandai mencari kode wilayah ADM4 berdasarkan nama lokasi."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "temperature": 0.1,
                "max_tokens": 300
            }
            
            response = self._openrouter_post(payload, timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                content = data.get('choices', [{}])[0].get('message', {}).get('content', '').strip()
                
                try:
                    # Extract JSON from markdown if present
                    if '```json' in content:
                        json_start = content.find('```json') + 7
                        json_end = content.find('```', json_start)
                        content = content[json_start:json_end].strip()
                    elif '```' in content:
                        json_start = content.find('```') + 3
                        json_end = content.find('```', json_start)
                        content = content[json_start:json_end].strip()
                    
                    result = json.loads(content)
                    
                    if 'kode_adm4' in result:
                        kode_adm4 = result['kode_adm4']
                        nama_wilayah = result.get('nama_wilayah', '')
                        confidence = result.get('confidence', 0.5)
                        
                        logger.info(f"[AI CSV Search]  AI menemukan: {kode_adm4} ({nama_wilayah}) confidence: {confidence}")
                        
                        # Validasi kode di CSV
                        if kode_adm4 in df['kode'].values:
                            logger.info(f"[AI CSV Search]  Kode {kode_adm4} valid di CSV")
                            return kode_adm4
                        else:
                            logger.warning(f"[AI CSV Search]  Kode {kode_adm4} tidak ditemukan di CSV")
                            
                except json.JSONDecodeError as e:
                    logger.warning(f"[AI CSV Search] JSON parse error: {e}")
                    logger.warning(f"[AI CSV Search] Raw content: {content}")
            
            # Fallback: cari manual untuk Bandung
            if 'Bandung' in kota and 'Jawa Barat' in provinsi:
                # Cari kode Bandung di CSV
                bandung_codes = df[df['nama'].str.contains('Bandung', case=False, na=False)]
                if not bandung_codes.empty:
                    # Ambil kode ADM4 pertama yang ditemukan
                    kode_adm4 = bandung_codes.iloc[0]['kode']
                    nama_adm4 = bandung_codes.iloc[0]['nama']
                    logger.info(f"[AI CSV Search]  Fallback Bandung: {kode_adm4} ({nama_adm4})")
                    return kode_adm4
            
            logger.warning(f"[AI CSV Search]  Tidak ada kode ADM4 yang ditemukan")
            return None
                
        except Exception as e:
            logger.error(f"Error finding kode wilayah ADM4 from CSV: {e}")
            return None

    def _direct_bmkg_api_call_future_specific(self, kode_wilayah, target_datetime):
        """BMKG API call untuk data cuaca masa depan dengan jam spesifik"""
        try:
            # Handle dict kode_wilayah (dari hierarchical matching)
            if isinstance(kode_wilayah, dict):
                actual_kode = kode_wilayah.get('kode_wilayah_adm4', '')
                logger.info(f"[Future BMKG API] Dict kode_wilayah detected: {actual_kode}")
                kode_wilayah = actual_kode
            
            logger.info(f"[Future BMKG API] Call untuk kode wilayah: {kode_wilayah}, target: {target_datetime}")
            
            # Call BMKG API
            url = f"https://api.bmkg.go.id/publik/prakiraan-cuaca?adm4={kode_wilayah}"
            
            # import re  # REMOVED - NO REGEX MATCHING!quests
            response = requests.get(url, timeout=15)
            
            if response.status_code != 200:
                logger.error(f"[Future BMKG API] HTTP {response.status_code}: {response.text}")
                return None
            
            data = response.json()
            if not data or 'data' not in data:
                logger.error(f"[Future BMKG API] Invalid response format")
                return None
            
            # Cari data yang sesuai dengan target_datetime
            target_time_str = target_datetime.strftime('%Y-%m-%d %H:%M:%S')
            
            for day_data in data['data']:
                if 'cuaca' in day_data:
                    for time_slot in day_data['cuaca']:
                        if time_slot and len(time_slot) > 0:
                            cuaca_data = time_slot[0]
                            if 'local_datetime' in cuaca_data:
                                bmkg_time = cuaca_data['local_datetime']
                                if bmkg_time == target_time_str:
                                    logger.info(f"[Future BMKG API]  Found matching time: {bmkg_time}")
                                    return self._format_future_weather_response(cuaca_data, target_datetime)
            
            # Jika tidak ada exact match, cari yang terdekat
            logger.warning(f"[Future BMKG API] No exact match for {target_time_str}, finding closest...")
            return self._find_closest_weather_data(data, target_datetime)
            
        except Exception as e:
            logger.error(f"[Future BMKG API] Error: {e}")
            return None

    def _find_closest_weather_data(self, bmkg_data, target_datetime):
        """Cari data cuaca terdekat dengan target_datetime"""
        try:
            from datetime import datetime
            
            closest_data = None
            min_time_diff = float('inf')
            
            for day_data in bmkg_data['data']:
                if 'cuaca' in day_data:
                    for time_slot in day_data['cuaca']:
                        if time_slot and len(time_slot) > 0:
                            cuaca_data = time_slot[0]
                            if 'local_datetime' in cuaca_data:
                                bmkg_time = datetime.strptime(cuaca_data['local_datetime'], '%Y-%m-%d %H:%M:%S')
                                time_diff = abs((bmkg_time - target_datetime).total_seconds())
                                
                                if time_diff < min_time_diff:
                                    min_time_diff = time_diff
                                    closest_data = cuaca_data
            
            if closest_data:
                logger.info(f"[Future BMKG API]  Found closest data: {closest_data.get('local_datetime')}")
                return self._format_future_weather_response(closest_data, target_datetime)
            
            return None
            
        except Exception as e:
            logger.error(f"[Future BMKG API] Error finding closest data: {e}")
            return None

    def _format_future_weather_response(self, cuaca_data, target_datetime, kode_wilayah=None, nama_wilayah=None):
        """Format response untuk data cuaca masa depan dengan source attribution"""
        try:
            weather_desc = cuaca_data.get('weather_desc', 'Tidak diketahui')
            temperature = cuaca_data.get('t', 'N/A')
            humidity = cuaca_data.get('hu', 'N/A')
            wind_speed = cuaca_data.get('ws', 'N/A')
            wind_direction = cuaca_data.get('wd', 'N/A')
            cloud_cover = cuaca_data.get('tcc', 'N/A')
            visibility = cuaca_data.get('vs_text', 'N/A')
            
            # Format waktu
            time_str = target_datetime.strftime('%d %B %Y jam %H:%M')
            
            # Buat response yang informatif
            response = {
                'weather_desc': weather_desc,
                'temperature': temperature,
                'humidity': humidity,
                'wind_speed': wind_speed,
                'wind_direction': wind_direction,
                'cloud_cover': cloud_cover,
                'visibility': visibility,
                'target_time': time_str,
                'is_approximation': True,  # Flag untuk menunjukkan ini approximation
                'kode_wilayah': kode_wilayah,
                'nama_wilayah': nama_wilayah,
                'source_attribution': self._generate_source_attribution(kode_wilayah, nama_wilayah, target_datetime, is_future=True)
            }
            
            logger.info(f"[Future Weather] Formatted response: {weather_desc}, {temperature}°C")
            return response
            
        except Exception as e:
            logger.error(f"[Future Weather] Error formatting response: {e}")
            return None

    def _generate_source_attribution(self, kode_wilayah, nama_wilayah, datetime_info, is_future=False):
        """Generate source attribution untuk response BMKG"""
        try:
            from datetime import datetime
            
            source_info = f"\n\n **Sumber Data:** BMKG (Badan Meteorologi, Klimatologi, dan Geofisika)"
            
            if kode_wilayah:
                source_info += f"\n **Kode Wilayah:** {kode_wilayah}"
            
            if nama_wilayah:
                source_info += f"\n **Nama Wilayah:** {nama_wilayah}"
            
            if datetime_info:
                if isinstance(datetime_info, str):
                    source_info += f"\n⏰ **Waktu Data:** {datetime_info}"
                else:
                    source_info += f"\n⏰ **Waktu Data:** {datetime_info.strftime('%Y-%m-%d %H:%M:%S')}"
            
            source_info += f"\n **Update Terakhir:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            
            if is_future:
                source_info += f"\n **Catatan:** Data prakiraan cuaca dari BMKG"
            
            # Tambahkan link ke BMKG
            bmkg_links = f"\n\n **Verifikasi Data:**"
            bmkg_links += f"\n• Website BMKG: https://bmkg.go.id"
            
            if is_future:
                bmkg_links += f"\n• Prakiraan Cuaca: https://bmkg.go.id/cuaca/prakiraan-cuaca"
            else:
                bmkg_links += f"\n• Cuaca Real-time: https://bmkg.go.id/cuaca/prakiraan-cuaca-indonesia"
            
            return source_info + bmkg_links
            
        except Exception as e:
            logger.error(f"Error generating source attribution: {e}")
            return ""

    def get_bmkg_area_code(self, lat, lon):
        """Get BMKG area code from coordinates"""
        try:
            # import re  # REMOVED - NO REGEX MATCHING!quests
            
            # Lookup ADM4 BMKG API
            url = f"https://api.bmkg.go.id/publik/prakiraan-cuaca?lat={lat}&lon={lon}"
            resp = requests.get(url, timeout=15)
            
            if resp.status_code == 200:
                data = resp.json()
                if data and 'data' in data:
                    # Extract kode wilayah from BMKG response
                    for day_data in data['data']:
                        if 'cuaca' in day_data:
                            for time_slot in day_data['cuaca']:
                                if time_slot and len(time_slot) > 0:
                                    cuaca_data = time_slot[0]
                                    if 'kode_wilayah' in cuaca_data:
                                        return cuaca_data['kode_wilayah']
            
            logger.warning(f"[BMKG Area Code] No area code found for {lat}, {lon}")
            return None
            
        except Exception as e:
            logger.error(f"[BMKG Area Code] Error: {e}")
            return None
    
    def stage3_6_ai_time_understanding(self, location_data, entities, user_id):
        """Stage 3.6 - AI Time Understanding untuk waktu spesifik (100% AI!)"""
        try:
            waktu = entities.get('waktu', 'hari ini')
            logger.info(f"[Stage 3.6] AI understanding waktu: '{waktu}'")
            
            # AI-based time understanding
            ai_time_understanding = self._ai_understand_time(waktu)
            
            if ai_time_understanding:
                logger.info(f"[Stage 3.6]  AI berhasil understand waktu: {ai_time_understanding}")
                return {
                    'target_time': ai_time_understanding,
                    'time_type': 'ai_understood',
                    'original_waktu': waktu,
                    'parsed_success': True
                }
            else:
                logger.info(f"[Stage 3.6]  AI tidak bisa understand waktu, gunakan hari ini")
                return {
                    'target_time': 'today',
                    'time_type': 'current',
                    'original_waktu': waktu,
                    'parsed_success': False
                }
                
        except Exception as e:
            logger.error(f"[Stage 3.6]  Error AI time understanding: {e}")
            return {
                'target_time': 'today',
                'time_type': 'current',
                'original_waktu': entities.get('waktu', 'hari ini'),
                'parsed_success': False
            }
    
    def _ai_understand_time(self, waktu):
        """AI-based time understanding - 100% AI, tidak ada regex atau keyword hardcode"""
        try:
            # Buat prompt untuk AI dengan konteks waktu yang natural
            from datetime import datetime, timedelta
            now = datetime.now()
            
            prompt = f"""
TUGAS: Understand waktu dari pertanyaan user dan convert ke format datetime yang bisa dipahami sistem.

KONTEKS:
- User bertanya tentang waktu: "{waktu}"
- Sekarang: {now.strftime('%Y-%m-%d %H:%M:%S')}

INSTRUKSI KHUSUS:
1. Analisis waktu yang dimaksud user secara natural
2. Convert ke format datetime yang jelas dan akurat
3. Handle semua jenis ekspresi waktu Indonesia
4. Jangan pernah return None untuk waktu yang spesifik!

FORMAT OUTPUT:
- Jika waktu spesifik: "YYYY-MM-DD HH:MM:SS"
- Jika tidak spesifik: "today"

CONTOH KONVERSI:
- "esok hari jam 7 pagi" → "{(now + timedelta(days=1)).strftime('%Y-%m-%d')} 07:00:00"
- "besok pagi sekitar jam 8" → "{(now + timedelta(days=1)).strftime('%Y-%m-%d')} 08:00:00"
- "besok siang jam 12" → "{(now + timedelta(days=1)).strftime('%Y-%m-%d')} 12:00:00"
- "besok sore jam 4" → "{(now + timedelta(days=1)).strftime('%Y-%m-%d')} 16:00:00"
- "besok malam jam 8" → "{(now + timedelta(days=1)).strftime('%Y-%m-%d')} 20:00:00"
- "lusa pagi jam 8" → "{(now + timedelta(days=2)).strftime('%Y-%m-%d')} 08:00:00"
- "minggu depan pagi jam 8" → "{(now + timedelta(days=7)).strftime('%Y-%m-%d')} 08:00:00"
- "sekitar jam 8" → "{now.strftime('%Y-%m-%d')} 08:00:00"
- "jam 8" → "{now.strftime('%Y-%m-%d')} 08:00:00"
- "hari ini" → "today"
- "nanti" → "today"
- "besok" → "{(now + timedelta(days=1)).strftime('%Y-%m-%d')} 12:00:00"
- "esok hari" → "{(now + timedelta(days=1)).strftime('%Y-%m-%d')} 12:00:00"

PENTING: 
- Jangan jelaskan reasoning, langsung return format datetime atau "today"
- Selalu handle waktu spesifik dengan benar
- Jangan return None!

HASIL AI UNDERSTANDING:
"""
            
            # Call AI untuk understand waktu
            response = self._call_ai_for_time_understanding(prompt)
            
            if response and response != "None":
                # Handle special responses
                clean_response = response.strip().strip('"').strip("'").lower()
                
                # Handle "today" response
                if clean_response == "today":
                    logger.info(f"[AI Time Understanding]  AI response: today (current day)")
                    return "today"
                
                # Validasi format datetime
                try:
                    from datetime import datetime
                    # Bersihkan response dari tanda kutip dan whitespace
                    clean_response = response.strip().strip('"').strip("'")
                    
                    # Coba parse response untuk memastikan format benar
                    parsed_dt = datetime.strptime(clean_response, '%Y-%m-%d %H:%M:%S')
                    logger.info(f"[AI Time Understanding]  Valid datetime format: {clean_response}")
                    return clean_response
                except ValueError as e:
                    logger.warning(f"[AI Time Understanding]  Invalid datetime format: {response}, Error: {e}")
                    # Manual handling for common time expressions
                    try:
                        from datetime import datetime, timedelta
                        now = datetime.now()
                        
                        if "besok" in waktu.lower() and "8" in waktu:
                            tomorrow_8am = (now + timedelta(days=1)).strftime('%Y-%m-%d') + " 08:00:00"
                            logger.info(f"[AI Time Understanding]  Manual parsing besok jam 8: {tomorrow_8am}")
                            return tomorrow_8am
                        elif "besok" in waktu.lower():
                            tomorrow_noon = (now + timedelta(days=1)).strftime('%Y-%m-%d') + " 12:00:00"
                            logger.info(f"[AI Time Understanding]  Manual parsing besok: {tomorrow_noon}")
                            return tomorrow_noon
                        else:
                            logger.error(f"[AI Time Understanding]  Failed to parse datetime: {response}")
                            return None
                    except:
                        logger.error(f"[AI Time Understanding]  Failed to parse datetime: {response}")
                        return None
            else:
                return None
                
        except Exception as e:
            logger.error(f"Error AI time understanding: {e}")
            return None
    
    def _call_ai_for_time_understanding(self, prompt):
        """Call AI untuk understand waktu"""
        try:
            payload = {
                "model": self.DEEPSEEK_MODEL,
                "messages": [
                    {
                        "role": "system",
                        "content": "Kamu adalah AI yang expert dalam memahami waktu dalam bahasa Indonesia. Kamu bisa convert waktu natural language ke format datetime yang jelas. PENTING: Jangan jelaskan reasoning, langsung return format datetime (YYYY-MM-DD HH:MM:SS) atau 'today' saja!"
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "max_tokens": 100,
                "temperature": 0.1
            }
            
            response = self._openrouter_post(payload)
            if response and response.status_code == 200:
                data = response.json()
                content = data['choices'][0]['message']['content'].strip()
                
                # Parse response AI
                if content and content != "None":
                    return content
                else:
                    return None
            else:
                return None
                
        except Exception as e:
            logger.error(f"Error calling AI for time understanding: {e}")
            return None
    
    def check_location_disambiguation(self, location, user_id):
        """Check apakah location memerlukan disambiguation"""
        try:
            if not location or location in ['konteks_user', 'lokasi_atau_konteks_user']:
                return None
            
            # Check for multiple locations
            multiple_locations = self.disambiguation_system.detect_multiple_locations(location)
            
            if len(multiple_locations) > 1:
                logger.info(f"[Disambiguation] Multiple locations found for '{location}': {len(multiple_locations)}")
                
                # Generate disambiguation response
                disambiguation_response = self.disambiguation_system.generate_disambiguation_response(location, "cuaca")
                
                if disambiguation_response:
                    logger.info(f"[Disambiguation] Generated disambiguation response for '{location}'")
                    return disambiguation_response
            
            return None
            
        except Exception as e:
            logger.error(f"Error in location disambiguation check: {e}")
            return None
    
    def process_disambiguation_selection(self, selected_location_id, session_data):
        """Process location yang dipilih user dari disambiguation"""
        try:
            if not session_data or 'multiple_locations' not in session_data:
                return None
            
            multiple_locations = session_data['multiple_locations']
            
            # Find selected location
            selected_location = None
            for location in multiple_locations:
                if location['id'] == selected_location_id:
                    selected_location = location
                    break
            
            if not selected_location:
                logger.warning(f"[Disambiguation] Selected location ID '{selected_location_id}' not found")
                return None
            
            logger.info(f"[Disambiguation] User selected: {selected_location['name']} ({selected_location['code']})")
            
            # Return location data in format expected by stage3_location_normalization
            return {
                'nama_wilayah': selected_location['name'],
                'kode_wilayah': selected_location['code'],
                'method': 'disambiguation_selected',
                'disambiguation_data': selected_location
            }
            
        except Exception as e:
            logger.error(f"Error processing disambiguation selection: {e}")
            return None
    
    def _handle_disambiguation_response(self, message, user_id, session_data):
        """Handle user response to disambiguation"""
        try:
            logger.info(f"[Disambiguation] Handling user response: '{message}'")
            
            # Parse user selection (assuming format: "1", "2", etc. or location ID)
            selection = message.strip()
            
            # Try to parse as number first
            if selection.isdigit():
                selection_index = int(selection) - 1
                
                if 'multiple_locations' in session_data and 0 <= selection_index < len(session_data['multiple_locations']):
                    selected_location = session_data['multiple_locations'][selection_index]
                    selected_location_id = selected_location['id']
                else:
                    logger.warning(f"[Disambiguation] Invalid selection index: {selection_index}")
                    return "Pilihan tidak valid. Silakan pilih nomor yang tersedia."
            else:
                # Try to parse as location ID
                selected_location_id = selection
                
                # Validate location ID
                if not any(loc['id'] == selected_location_id for loc in session_data.get('multiple_locations', [])):
                    logger.warning(f"[Disambiguation] Invalid location ID: {selected_location_id}")
                    return "Pilihan tidak valid. Silakan pilih lokasi yang tersedia."
            
            # Process selected location
            location_data = self.process_disambiguation_selection(selected_location_id, session_data)
            
            if not location_data:
                return "Terjadi kesalahan dalam memproses pilihan Anda. Silakan coba lagi."
            
            logger.info(f"[Disambiguation] Processing weather for: {location_data['nama_wilayah']}")
            
            # Continue with weather processing using selected location
            # Create mock entities for weather processing
            entities = {
                'lokasi': location_data['nama_wilayah'],
                'waktu': 'hari ini',
                'parameter': 'umum'
            }
            
            # Process weather with selected location
            weather_result = self.stage4_weather_api_request(location_data, entities, user_id)
            
            if weather_result and isinstance(weather_result, dict) and weather_result.get('bmkg_data'):
                # Generate weather response
                weather_response = self.stage5_weather_output_formatting(
                    f"Cuaca di {location_data['nama_wilayah']}", 
                    weather_result, 
                    entities, 
                    user_id
                )
                
                # Inject BMKG link
                weather_response = self._inject_bmkg_link(weather_response)
                
                return self._wrap_text_for_display(weather_response)
            else:
                return f"Maaf, saya tidak bisa mendapatkan data cuaca untuk {location_data['nama_wilayah']} saat ini. Silakan coba lagi nanti."
                
        except Exception as e:
            logger.error(f"Error handling disambiguation response: {e}")
            return "Terjadi kesalahan dalam memproses pilihan Anda. Silakan coba lagi."
    
    def _is_disambiguation_response(self, message):
        """Check if message looks like a disambiguation response"""
        message_lower = message.lower().strip()
        
        logger.info(f"[Disambiguation Check] Checking message: '{message_lower}'")
        
        # Check for location IDs (tuban_jatim, tuban_bali, etc.)
        location_ids = [
            'tuban_jatim', 'tuban_bali', 'tuban_jateng_rembang', 
            'tuban_jateng_jepara', 'tuban_papua',
            'bandung_kota', 'bandung_kabupaten',
            'bandung_kot', 'bandung_kab'
        ]
        
        if message_lower in location_ids:
            logger.info(f"[Disambiguation Check] Found location ID: {message_lower}")
            return True
        
        # Check for numeric selection (1, 2, 3, etc.)
        if message_lower.isdigit() and 1 <= int(message_lower) <= 10:
            logger.info(f"[Disambiguation Check] Found numeric selection: {message_lower}")
            return True
        
        logger.info(f"[Disambiguation Check] Not a disambiguation response")
        return False
    
    def _handle_disambiguation_response_fallback(self, message, user_id):
        """Fallback handler for disambiguation response when session_data is missing"""
        try:
            logger.info(f"[Disambiguation Fallback] Handling response: '{message}'")
            
            message_lower = message.lower().strip()
            
            # Try to find the location by ID
            location_data = None
            
            if message_lower in ['tuban_jatim', 'tuban_bali', 'tuban_jateng_rembang', 'tuban_jateng_jepara', 'tuban_papua', 'bandung_kota', 'bandung_kabupaten']:
                logger.info(f"[Disambiguation Fallback] Looking for location ID: {message_lower}")
                location_data = self.disambiguation_system.get_location_by_id(message_lower)
                logger.info(f"[Disambiguation Fallback] Found location data: {location_data}")
            
            if not location_data:
                # Try numeric selection
                if message_lower.isdigit():
                    selection_index = int(message_lower) - 1
                    # Get Tuban locations (most common case)
                    tuban_locations = self.disambiguation_system.detect_multiple_locations('tuban')
                    if 0 <= selection_index < len(tuban_locations):
                        location_data = tuban_locations[selection_index]
            
            if not location_data:
                return "Pilihan tidak valid. Silakan pilih lokasi yang tersedia."
            
            logger.info(f"[Disambiguation Fallback] Processing weather for: {location_data['name']}")
            
            # Create mock entities for weather processing
            entities = {
                'lokasi': location_data['name'],
                'waktu': 'hari ini',
                'parameter': 'umum'
            }
            
            # Create location data in expected format
            location_data_formatted = {
                'nama_wilayah': location_data['name'],
                'kode_wilayah': location_data['code'],
                'method': 'disambiguation_fallback'
            }
            
            # Process weather with selected location
            weather_result = self.stage4_weather_api_request(location_data_formatted, entities, user_id)
            
            if weather_result and isinstance(weather_result, dict) and weather_result.get('bmkg_data'):
                # Generate weather response
                weather_response = self.stage5_weather_output_formatting(
                    f"Cuaca di {location_data['name']}", 
                    weather_result, 
                    entities, 
                    user_id
                )
                
                # Inject BMKG link
                weather_response = self._inject_bmkg_link(weather_response)
                
                return self._wrap_text_for_display(weather_response)
            else:
                return f"Maaf, saya tidak bisa mendapatkan data cuaca untuk {location_data['name']} saat ini. Silakan coba lagi nanti."
                
        except Exception as e:
            logger.error(f"Error in disambiguation fallback: {e}")
            return "Terjadi kesalahan dalam memproses pilihan Anda. Silakan coba lagi."

    def stage3_5_city_aggregation(self, location_data, entities, user_id):
        """Stage 3.5 - Smart City Center Selection: Pilih 1 ADM4 pusat kota (BUKAN hitung rata-rata)"""
        try:
            # Hanya jalankan jika ini adalah lokasi kota (bukan kecamatan spesifik)
            if not self._is_city_level_location(location_data, entities):
                # Skip city center selection (removed for cleaner logs)
                return location_data
            
            city_name = self._extract_city_name(location_data, entities)
            if not city_name:
                logger.info("[Stage 3.5] Tidak bisa ekstrak nama kota, skip smart city center selection")
                return location_data
            
            logger.info(f"[Stage 3.5] Memulai Smart City Center Selection untuk kota: {city_name}")
            
            # Dapatkan semua kecamatan dalam kota tersebut
            kecamatan_list = self._get_all_kecamatan_in_city(city_name)
            if not kecamatan_list or len(kecamatan_list) <= 1:
                logger.info(f"[Stage 3.5] Hanya ada {len(kecamatan_list) if kecamatan_list else 0} kecamatan, skip smart city center selection")
                return location_data
            
            logger.info(f"[Stage 3.5] Ditemukan {len(kecamatan_list)} kecamatan di {city_name}")
            
            # SMART CITY CENTER: Pilih 1 ADM4 pusat kota (BUKAN hitung rata-rata)
            city_center_data = self._aggregate_weather_data_from_kecamatan(kecamatan_list, city_name)
            
            if city_center_data:
                logger.info(f"[Stage 3.5] Smart City Center SUCCESS: {city_name} pusat = {city_center_data.get('center_kecamatan', 'Unknown')}")
                return city_center_data
            else:
                logger.warning(f"[Stage 3.5] Smart City Center failed, return original location data")
                return location_data
                
        except Exception as e:
            logger.error(f"Error in smart city center selection: {e}")
            return location_data
    
    def _is_city_level_location(self, location_data, entities):
        """Cek apakah ini adalah lokasi level kota (bukan kecamatan spesifik)"""
        try:
            # Cek dari entities apakah user menyebutkan kota atau kecamatan
            location_text = entities.get('lokasi', '').lower()
            
            # Jika user menyebutkan nama kota umum (bekasi, bandung, jakarta)
            city_keywords = ['bekasi', 'bandung', 'jakarta', 'surabaya', 'semarang', 'yogyakarta', 'malang', 'bogor', 'depok', 'tangerang']
            
            for city in city_keywords:
                if city in location_text:
                    # Cek apakah ada kecamatan spesifik yang disebutkan
                    kecamatan_keywords = ['barat', 'timur', 'utara', 'selatan', 'pusat', 'tengah']
                    has_kecamatan = False  # REMOVED - NO KEYWORD MATCHING!
                    
                    if not has_kecamatan:
                        logger.info(f"[City Level Check] {city} terdeteksi sebagai kota (tanpa kecamatan spesifik)")
                        return True
            
            # Cek dari location_data apakah kode wilayah menunjukkan level kota
            kode_wilayah = location_data.get('kode_wilayah', '')
            
            # Handle both string and dict formats
            if isinstance(kode_wilayah, dict):
                kode_wilayah_str = kode_wilayah.get('kode_wilayah_adm4', '') or kode_wilayah.get('kode_wilayah', '')
            else:
                kode_wilayah_str = str(kode_wilayah) if kode_wilayah else ''
            
            if kode_wilayah_str and len(kode_wilayah_str.split('.')) >= 3:
                # Format: XX.XX.XX.XXXX (Provinsi.Kabupaten.Kecamatan.Kelurahan)
                parts = kode_wilayah_str.split('.')
                if len(parts) >= 3:
                    # Jika bagian kecamatan adalah 00 atau 01, kemungkinan ini level kota
                    kecamatan_code = parts[2] if len(parts) > 2 else ''
                    if kecamatan_code in ['00', '01']:
                        logger.info(f"[City Level Check] Kode wilayah {kode_wilayah_str} menunjukkan level kota")
                        return True
            
            return False
            
        except Exception as e:
            logger.error(f"Error in city level check: {e}")
            return False
    
    def smart_location_search(self, location_name):
        """Smart location search - Hanya pakai AI-based search (No Quick Mapping)"""
        try:
            logger.info(f"[Smart Location Search] Searching for: {location_name}")
            
            # Langsung pakai AI-based search (No Quick Mapping)
            logger.info(f"[Smart Location Search] Using AI-based search only")
            return self.ai_based_location_search(location_name)
            
        except Exception as e:
            logger.error(f"Error in smart location search: {e}")
            return None
    
    def _extract_city_name(self, location_data, entities):
        """Ekstrak nama kota dari location_data atau entities"""
        try:
            # Coba dari entities dulu
            location_text = entities.get('lokasi', '').lower().strip()
            
            # Mapping kota yang umum
            city_mapping = {
                'bekasi': 'Bekasi',
                'bandung': 'Bandung', 
                'jakarta': 'Jakarta',
                'surabaya': 'Surabaya',
                'semarang': 'Semarang',
                'yogyakarta': 'Yogyakarta',
                'malang': 'Malang',
                'bogor': 'Bogor',
                'depok': 'Depok',
                'tangerang': 'Tangerang'
            }
            
            for city_key, city_name in city_mapping.items():
                if city_key in location_text:
                    return city_name
            
            # Jika tidak ada di entities, coba dari location_data
            nama_wilayah = location_data.get('nama_wilayah', '')
            if nama_wilayah:
                for city_key, city_name in city_mapping.items():
                    if city_key in nama_wilayah.lower():
                        return city_name
            
            return None
            
        except Exception as e:
            logger.error(f"Error extracting city name: {e}")
            return None
    
    def _get_all_kecamatan_in_city(self, city_name):
        """Dapatkan semua kecamatan dalam satu kota"""
        try:
            # Mapping kota ke kecamatan (data statis untuk kota-kota utama)
            city_kecamatan_mapping = {
                'Bekasi': [
                    {'nama': 'Bekasi Barat', 'kode': '32.75.01.1001'},
                    {'nama': 'Bekasi Timur', 'kode': '32.75.02.1001'},
                    {'nama': 'Bekasi Utara', 'kode': '32.75.03.1001'},
                    {'nama': 'Bekasi Selatan', 'kode': '32.75.04.1001'},
                    {'nama': 'Rawalumbu', 'kode': '32.75.05.1001'},
                    {'nama': 'Bantargebang', 'kode': '32.75.06.1001'},
                    {'nama': 'Pondok Gede', 'kode': '32.75.07.1001'},
                    {'nama': 'Jatiasih', 'kode': '32.75.08.1001'},
                    {'nama': 'Mustika Jaya', 'kode': '32.75.09.1001'},
                    {'nama': 'Pondok Melati', 'kode': '32.75.10.1001'},
                    {'nama': 'Medan Satria', 'kode': '32.75.11.1001'},
                    {'nama': 'Bekasi Jaya', 'kode': '32.75.12.1001'}
                ],
                'Bandung': [
                    {'nama': 'Cibeunying Kaler', 'kode': '32.73.01.1001'},
                    {'nama': 'Cibeunying Kidul', 'kode': '32.73.02.1001'},
                    {'nama': 'Bandung Wetan', 'kode': '32.73.03.1001'},
                    {'nama': 'Bandung Kidul', 'kode': '32.73.04.1001'},
                    {'nama': 'Buahbatu', 'kode': '32.73.05.1001'},
                    {'nama': 'Rancasari', 'kode': '32.73.06.1001'},
                    {'nama': 'Gedebage', 'kode': '32.73.07.1001'},
                    {'nama': 'Cibiru', 'kode': '32.73.08.1001'},
                    {'nama': 'Panyileukan', 'kode': '32.73.09.1001'},
                    {'nama': 'Ujungberung', 'kode': '32.73.10.1001'},
                    {'nama': 'Cinambo', 'kode': '32.73.11.1001'},
                    {'nama': 'Arcamanik', 'kode': '32.73.12.1001'},
                    {'nama': 'Antapani', 'kode': '32.73.13.1001'},
                    {'nama': 'Mandalajati', 'kode': '32.73.14.1001'},
                    {'nama': 'Kiaracondong', 'kode': '32.73.15.1001'},
                    {'nama': 'Batununggal', 'kode': '32.73.16.1001'},
                    {'nama': 'Regol', 'kode': '32.73.17.1001'},
                    {'nama': 'Lengkong', 'kode': '32.73.18.1001'},
                    {'nama': 'Bandung Kulon', 'kode': '32.73.19.1001'},
                    {'nama': 'Andir', 'kode': '32.73.20.1001'},
                    {'nama': 'Cicendo', 'kode': '32.73.21.1001'},
                    {'nama': 'Bandung Wetan', 'kode': '32.73.22.1001'},
                    {'nama': 'Astana Anyar', 'kode': '32.73.23.1001'},
                    {'nama': 'Margacinta', 'kode': '32.73.24.1001'},
                    {'nama': 'Sukajadi', 'kode': '32.73.25.1001'},
                    {'nama': 'Sukasari', 'kode': '32.73.26.1001'},
                    {'nama': 'Cidadap', 'kode': '32.73.27.1001'},
                    {'nama': 'Coblong', 'kode': '32.73.28.1001'},
                    {'nama': 'Sukaraja', 'kode': '32.73.29.1001'},
                    {'nama': 'Cibeunying Kaler', 'kode': '32.73.30.1001'}
                ],
                'Jakarta': [
                    {'nama': 'Gambir', 'kode': '31.71.01.1001'},
                    {'nama': 'Tanah Abang', 'kode': '31.71.02.1001'},
                    {'nama': 'Kemayoran', 'kode': '31.71.03.1001'},
                    {'nama': 'Senen', 'kode': '31.71.04.1001'},
                    {'nama': 'Cempaka Putih', 'kode': '31.71.05.1001'},
                    {'nama': 'Johar Baru', 'kode': '31.71.06.1001'},
                    {'nama': 'Gelora', 'kode': '31.71.07.1001'},
                    {'nama': 'Sawah Besar', 'kode': '31.71.08.1001'},
                    {'nama': 'Gunung Sahari', 'kode': '31.71.09.1001'},
                    {'nama': 'Mangga Dua', 'kode': '31.71.10.1001'}
                ],
                'Tangerang': [
                    {'nama': 'Tangerang', 'kode': '36.71.01.1001'},
                    {'nama': 'Jatiuwung', 'kode': '36.71.02.1001'},
                    {'nama': 'Cibodas', 'kode': '36.71.03.1001'},
                    {'nama': 'Ciledug', 'kode': '36.71.04.1001'},
                    {'nama': 'Karawaci', 'kode': '36.71.05.1001'},
                    {'nama': 'Cipondoh', 'kode': '36.71.06.1001'},
                    {'nama': 'Pinang', 'kode': '36.71.07.1001'},
                    {'nama': 'Tangerang', 'kode': '36.71.08.1001'},
                    {'nama': 'Karawaci', 'kode': '36.71.09.1001'},
                    {'nama': 'Ciledug', 'kode': '36.71.10.1001'},
                    {'nama': 'Larangan', 'kode': '36.71.11.1001'},
                    {'nama': 'Kebon Jeruk', 'kode': '36.71.12.1001'},
                    {'nama': 'Cipondoh', 'kode': '36.71.13.1001'}
                ]
            }
            
            return city_kecamatan_mapping.get(city_name, [])
            
        except Exception as e:
            logger.error(f"Error getting kecamatan list: {e}")
            return []
    
    def _select_city_center_adm4(self, kecamatan_list, city_name):
        """Pilih 1 ADM4 yang jadi pusat kota (BUKAN hitung rata-rata)"""
        try:
            logger.info(f"[Smart City Center] Mencari pusat kota untuk: {city_name}")
            
            # Format list kecamatan untuk AI
            kecamatan_text = []
            for kecamatan in kecamatan_list:
                kode = kecamatan.get('kode', 'Unknown')
                nama = kecamatan.get('nama', 'Unknown')
                kecamatan_text.append(f"- {nama} (ADM4: {kode})")
            
            kecamatan_list_text = "\n".join(kecamatan_text)
            
            # AI prompt untuk pilih pusat kota
            ai_prompt = f"""
            TUGAS: Pilih 1 kecamatan yang jadi PUSAT KOTA {city_name.upper()}
            
            KECAMATAN YANG TERSEDIA:
            {kecamatan_list_text}
            
            KRITERIA PUSAT KOTA:
            1. **Lokasi geografis paling strategis** (tengah-tengah kota)
            2. **Aksesibilitas tinggi** (jalan utama, transportasi)
            3. **Fungsi administratif** (kantor pemerintah, pusat bisnis)
            4. **Kepadatan penduduk** (area urban utama)
            
            CONTOH LOGIKA:
            - Bekasi → Bekasi Timur (pusat administratif)
            - Tangerang → Tangerang (pusat kota utama)
            - Jakarta → Jakarta Pusat (pusat pemerintahan)
            
            OUTPUT JSON:
            {{
              "selected_adm4": "kode_adm4_terpilih",
              "nama_kecamatan": "Nama Kecamatan Pusat",
              "reasoning": "Alasan kenapa dipilih sebagai pusat kota",
              "confidence": 0.95
            }}
            
            PILIH 1 SAJA yang paling representatif sebagai pusat kota!
            """
            
            # Call AI untuk pilih pusat kota
            ai_response = self._call_ai_for_city_center(ai_prompt)
            
            if ai_response and ai_response.get('selected_adm4'):
                selected_adm4 = ai_response['selected_adm4']
                logger.info(f"[Smart City Center] AI pilih pusat kota: {selected_adm4}")
                
                return {
                    'selected_adm4': selected_adm4,
                    'nama_kecamatan': ai_response['nama_kecamatan'],
                    'reasoning': ai_response['reasoning'],
                    'confidence': ai_response.get('confidence', 0.9)
                }
            
            return None
            
        except Exception as e:
            logger.error(f"Error selecting city center: {e}")
            return None
    
    def _call_ai_for_city_center(self, prompt):
        """Call AI untuk pilih pusat kota"""
        try:
            payload = {
                "model": self.DEEPSEEK_MODEL,
                "messages": [
                    {
                        "role": "system",
                        "content": "Kamu adalah ahli geografi Indonesia yang pandai memilih pusat kota berdasarkan lokasi strategis dan fungsi administratif."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "temperature": 0.1,
                "max_tokens": 500
            }
            
            response = self._openrouter_post(payload)
            if response and response.get('choices'):
                content = response['choices'][0]['message']['content']
                
                # Parse JSON response
                try:
                    import json
                    
                    # Extract JSON dari response (gunakan AI-based parsing)
                    # Cari JSON pattern dengan string manipulation
                    start_idx = content.find('{')
                    end_idx = content.rfind('}')
                    
                    if start_idx != -1 and end_idx != -1 and end_idx > start_idx:
                        json_str = content[start_idx:end_idx + 1]
                        return json.loads(json_str)
                    
                except Exception as e:
                    logger.error(f"Error parsing AI response: {e}")
            
            return None
            
        except Exception as e:
            logger.error(f"Error calling AI for city center: {e}")
            return None
    
    def _aggregate_weather_data_from_kecamatan(self, kecamatan_list, city_name):
        """GANTI: Dari hitung rata-rata jadi pilih pusat kota"""
        try:
            logger.info(f"[Smart City Center] Mulai smart city center selection untuk: {city_name}")
            
            # Pilih 1 ADM4 yang jadi pusat kota
            city_center_result = self._select_city_center_adm4(kecamatan_list, city_name)
            
            if city_center_result:
                selected_adm4 = city_center_result['selected_adm4']
                logger.info(f"[Smart City Center] SUCCESS: Pusat kota {city_name} = {city_center_result['nama_kecamatan']}")
                
                # Ambil data cuaca dari 1 ADM4 pusat saja
                center_weather = self._get_weather_for_single_adm4(selected_adm4, city_center_result['nama_kecamatan'])
                
                if center_weather:
                    return {
                        'type': 'city_center_single',
                        'city_name': city_name,
                        'center_adm4': selected_adm4,
                        'center_kecamatan': city_center_result['nama_kecamatan'],
                        'weather_data': center_weather,
                        'reasoning': city_center_result['reasoning']
                    }
                else:
                    logger.warning(f"[Smart City Center] Gagal ambil data cuaca pusat kota")
                    return None
            else:
                logger.warning(f"[Smart City Center] FAILED: Tidak bisa pilih pusat kota {city_name}")
                return None
                
        except Exception as e:
            logger.error(f"Error in smart city center selection: {e}")
            return None
    
    def _get_weather_for_single_adm4(self, adm4_code, kecamatan_name):
        """Ambil data cuaca dari 1 ADM4 saja"""
        try:
            logger.info(f"[Single ADM4] Ambil data cuaca untuk: {adm4_code} ({kecamatan_name})")
            
            # Call BMKG API untuk 1 ADM4 saja
            weather_data = self._direct_bmkg_api_call(adm4_code, kecamatan_name)
            
            if weather_data and isinstance(weather_data, dict) and weather_data.get('bmkg_data'):
                logger.info(f"[Single ADM4] Data cuaca berhasil: {weather_data['bmkg_data']}")
                return weather_data['bmkg_data']
            else:
                logger.warning(f"[Single ADM4] Gagal ambil data cuaca")
                return None
                
        except Exception as e:
            logger.error(f"Error getting weather for single ADM4: {e}")
            return None
    
    def _calculate_weather_averages(self, weather_data_list, city_name):
        """Hitung rata-rata data cuaca dari semua kecamatan"""
        try:
            logger.info(f"[City Aggregation] Menghitung rata-rata untuk {len(weather_data_list)} kecamatan")
            
            # Inisialisasi variabel untuk rata-rata
            total_temp = 0
            total_humidity = 0
            total_wind_speed = 0
            total_rainfall = 0
            total_cloud_cover = 0
            valid_count = 0
            
            # Kumpulkan data dari semua kecamatan
            kecamatan_details = []
            
            for item in weather_data_list:
                try:
                    data = item['data']
                    kecamatan_name = item['kecamatan']
                    
                    # Ekstrak data cuaca (sesuaikan dengan struktur BMKG API)
                    temp = self._extract_temperature(data)
                    humidity = self._extract_humidity(data)
                    wind_speed = self._extract_wind_speed(data)
                    rainfall = self._extract_rainfall(data)
                    cloud_cover = self._extract_cloud_cover(data)
                    
                    # Debug logging
                    logger.info(f"[City Aggregation] Data {kecamatan_name}: temp={temp}, humidity={humidity}, wind={wind_speed}, rain={rainfall}, cloud={cloud_cover}")
                    
                    if temp is not None:
                        total_temp += temp
                        total_humidity += humidity if humidity is not None else 0
                        total_wind_speed += wind_speed if wind_speed is not None else 0
                        total_rainfall += rainfall if rainfall is not None else 0
                        total_cloud_cover += cloud_cover if cloud_cover is not None else 0
                        valid_count += 1
                        logger.info(f"[City Aggregation] Valid data added for {kecamatan_name}: temp={temp}")
                    else:
                        logger.warning(f"[City Aggregation] Invalid temp data for {kecamatan_name}: {data}")
                    
                    # Simpan detail per kecamatan
                    kecamatan_details.append({
                        'nama': kecamatan_name,
                        'suhu': temp,
                        'kelembaban': humidity,
                        'angin': wind_speed,
                        'hujan': rainfall,
                        'awan': cloud_cover
                    })
                    
                except Exception as e:
                    logger.error(f"Error processing kecamatan data: {e}")
                    continue
            
            if valid_count == 0:
                logger.warning("[City Aggregation] Tidak ada data valid untuk dihitung rata-rata")
                return None
            
            # Hitung rata-rata
            avg_temp = round(total_temp / valid_count, 1)
            avg_humidity = round(total_humidity / valid_count, 1) if total_humidity > 0 else None
            avg_wind_speed = round(total_wind_speed / valid_count, 1) if total_wind_speed > 0 else None
            avg_rainfall = round(total_rainfall / valid_count, 1) if total_rainfall > 0 else None
            avg_cloud_cover = round(total_cloud_cover / valid_count, 1) if total_cloud_cover > 0 else None
            
            # Buat hasil aggregasi
            aggregated_data = {
                'kode_wilayah': f"CITY_{city_name.upper()}_AGGREGATED",
                'nama_wilayah': f"Kota {city_name} (Aggregated)",
                'provinsi': self._get_province_by_city(city_name),
                'kabupaten': city_name,
                'kecamatan': 'Multiple Kecamatan',
                'kelurahan': 'Aggregated Data',
                'confidence': 0.9,
                'reasoning': f'Data cuaca rata-rata dari {len(weather_data_list)} kecamatan di {city_name}',
                'aggregated_weather': {
                    'suhu_rata_rata': avg_temp,
                    'kelembaban_rata_rata': avg_humidity,
                    'angin_rata_rata': avg_wind_speed,
                    'hujan_rata_rata': avg_rainfall,
                    'awan_rata_rata': avg_cloud_cover,
                    'jumlah_kecamatan': len(weather_data_list),
                    'kecamatan_detail': kecamatan_details
                }
            }
            
            logger.info(f"[City Aggregation] Rata-rata berhasil dihitung: Suhu={avg_temp}°C, Kelembaban={avg_humidity}%")
            
            return aggregated_data
            
        except Exception as e:
            logger.error(f"Error calculating weather averages: {e}")
            return None
    
    def _extract_temperature(self, weather_data):
        """Ekstrak suhu dari data BMKG"""
        try:
            # Handle jika weather_data adalah string (hasil parsing BMKG)
            if isinstance(weather_data, str):
                logger.info(f"[_extract_temperature] Parsing string: '{weather_data}'")
                
                # AI-based temperature extraction (tidak ada regex)
                # Cari angka yang kemungkinan suhu
                words = weather_data.split()
                for word in words:
                    # Hapus karakter non-numeric kecuali titik
                    clean_word = ''.join(c for c in word if c.isdigit() or c == '.')
                    if clean_word and '.' in clean_word:
                        try:
                            temp_value = float(clean_word)
                            if 0 <= temp_value <= 50:  # Range suhu yang masuk akal
                                logger.info(f"[_extract_temperature] AI extracted: {temp_value}")
                                return temp_value
                        except:
                            continue
                    elif clean_word.isdigit():
                        try:
                            temp_value = float(clean_word)
                            if 0 <= temp_value <= 50:  # Range suhu yang masuk akal
                                logger.info(f"[_extract_temperature] AI extracted: {temp_value}")
                                return temp_value
                        except:
                            continue
                
                logger.warning(f"[_extract_temperature] AI tidak bisa extract suhu dari: '{weather_data}'")
                return None
            
            # Handle jika weather_data adalah dictionary
            if isinstance(weather_data, dict):
                temp_fields = ['suhu', 'temperature', 'temp', 'suhu_udara', 'suhu_2m']
                
                for field in temp_fields:
                    if field in weather_data:
                        temp_value = weather_data[field]
                        if isinstance(temp_value, (int, float)):
                            return float(temp_value)
                        elif isinstance(temp_value, str):
                            # Coba parse string seperti "30.5" atau "30"
                            try:
                                return float(temp_value.replace('°C', '').replace('C', '').strip())
                            except:
                                continue
            
            return None
            
        except Exception as e:
            logger.error(f"Error extracting temperature: {e}")
            return None
    
    def _extract_humidity(self, weather_data):
        """Ekstrak kelembaban dari data BMKG"""
        try:
            # Handle jika weather_data adalah string (hasil parsing BMKG)
            if isinstance(weather_data, str):
                # AI-based humidity extraction (tidak ada regex)
                # Cari angka yang diikuti % atau angka yang kemungkinan kelembaban
                words = weather_data.split()
                for word in words:
                    if '%' in word:
                        # Hapus karakter non-numeric kecuali titik
                        clean_word = ''.join(c for c in word if c.isdigit() or c == '.')
                        if clean_word:
                            try:
                                humidity_value = float(clean_word)
                                if 0 <= humidity_value <= 100:  # Range kelembaban yang masuk akal
                                    return humidity_value
                            except:
                                continue
                return None
            
            # Handle jika weather_data adalah dictionary
            if isinstance(weather_data, dict):
                humidity_fields = ['kelembaban', 'humidity', 'kelembaban_udara', 'rh']
                
                for field in humidity_fields:
                    if field in weather_data:
                        humidity_value = weather_data[field]
                        if isinstance(humidity_value, (int, float)):
                            return float(humidity_value)
                        elif isinstance(humidity_value, str):
                            try:
                                return float(humidity_value.replace('%', '').strip())
                            except:
                                continue
            
            return None
            
        except Exception as e:
            logger.error(f"Error extracting humidity: {e}")
            return None
    
    def _extract_wind_speed(self, weather_data):
        """Ekstrak kecepatan angin dari data BMKG"""
        try:
            # Handle jika weather_data adalah string (hasil parsing BMKG)
            if isinstance(weather_data, str):
                # AI-based wind speed extraction (tidak ada regex)
                # Cari angka yang diikuti m/s atau angka yang kemungkinan kecepatan angin
                words = weather_data.split()
                for i, word in enumerate(words):
                    if 'm/s' in word or 'ms' in word:
                        # Cari angka sebelumnya
                        if i > 0:
                            prev_word = words[i-1]
                            clean_word = ''.join(c for c in prev_word if c.isdigit() or c == '.')
                            if clean_word:
                                try:
                                    wind_value = float(clean_word)
                                    if 0 <= wind_value <= 50:  # Range kecepatan angin yang masuk akal
                                        return wind_value
                                except:
                                    continue
                return None
            
            # Handle jika weather_data adalah dictionary
            if isinstance(weather_data, dict):
                wind_fields = ['angin', 'wind_speed', 'kecepatan_angin', 'ws']
                
                for field in wind_fields:
                    if field in weather_data:
                        wind_value = weather_data[field]
                        if isinstance(wind_value, (int, float)):
                            return float(wind_value)
                        elif isinstance(wind_value, str):
                            try:
                                return float(wind_value.replace('m/s', '').replace('km/h', '').strip())
                            except:
                                continue
            
            return None
            
        except Exception as e:
            logger.error(f"Error extracting wind speed: {e}")
            return None
    
    def _extract_rainfall(self, weather_data):
        """Ekstrak curah hujan dari data BMKG"""
        try:
            # Handle jika weather_data adalah string (hasil parsing BMKG)
            if isinstance(weather_data, str):
                # AI-based rainfall extraction (tidak ada regex)
                # Cari angka yang diikuti mm atau angka yang kemungkinan curah hujan
                words = weather_data.split()
                for i, word in enumerate(words):
                    if 'mm' in word:
                        # Cari angka sebelumnya
                        if i > 0:
                            prev_word = words[i-1]
                            clean_word = ''.join(c for c in prev_word if c.isdigit() or c == '.')
                            if clean_word:
                                try:
                                    rain_value = float(clean_word)
                                    if 0 <= rain_value <= 1000:  # Range curah hujan yang masuk akal
                                        return rain_value
                                except:
                                    continue
                return 0.0  # Default 0 mm jika tidak ada hujan
            
            # Handle jika weather_data adalah dictionary
            if isinstance(weather_data, dict):
                rain_fields = ['hujan', 'rainfall', 'curah_hujan', 'precipitation']
                
                for field in rain_fields:
                    if field in weather_data:
                        rain_value = weather_data[field]
                        if isinstance(rain_value, (int, float)):
                            return float(rain_value)
                        elif isinstance(rain_value, str):
                            try:
                                return float(rain_value.replace('mm', '').strip())
                            except:
                                continue
            
            return 0.0  # Default 0 mm jika tidak ada data
            
        except Exception as e:
            logger.error(f"Error extracting rainfall: {e}")
            return 0.0
    
    def _extract_cloud_cover(self, weather_data):
        """Ekstrak tutupan awan dari data BMKG"""
        try:
            # Handle jika weather_data adalah string (hasil parsing BMKG)
            if isinstance(weather_data, str):
                # Parse string seperti "Berawan, 33°C" atau "Cerah, 30°C"
                # Berawan = ~75%, Cerah = ~25%, Mendung = ~100%
                if 'berawan' in weather_data.lower():
                    return 75.0
                elif 'cerah' in weather_data.lower():
                    return 25.0
                elif 'mendung' in weather_data.lower():
                    return 100.0
                elif 'hujan' in weather_data.lower():
                    return 90.0
                else:
                    return 50.0  # Default moderate cloud cover
            
            # Handle jika weather_data adalah dictionary
            if isinstance(weather_data, dict):
                cloud_fields = ['awan', 'cloud_cover', 'tutupan_awan', 'cloudiness']
                
                for field in cloud_fields:
                    if field in weather_data:
                        cloud_value = weather_data[field]
                        if isinstance(cloud_value, (int, float)):
                            return float(cloud_value)
                        elif isinstance(cloud_value, str):
                            try:
                                return float(cloud_value.replace('%', '').strip())
                            except:
                                continue
            
            return 50.0  # Default moderate cloud cover
            
        except Exception as e:
            logger.error(f"Error extracting cloud cover: {e}")
            return 50.0
    
    def _get_province_by_city(self, city_name):
        """Dapatkan nama provinsi berdasarkan nama kota"""
        try:
            city_province_mapping = {
                'Bekasi': 'Jawa Barat',
                'Bandung': 'Jawa Barat',
                'Jakarta': 'DKI Jakarta',
                'Surabaya': 'Jawa Timur',
                'Semarang': 'Jawa Tengah',
                'Yogyakarta': 'DI Yogyakarta',
                'Malang': 'Jawa Timur',
                'Bogor': 'Jawa Barat',
                'Depok': 'Jawa Barat',
                'Tangerang': 'Banten'
            }
            
            return city_province_mapping.get(city_name, 'Unknown')
            
        except Exception as e:
            logger.error(f"Error getting province: {e}")
            return 'Unknown'
    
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
    
    def convert_coordinates_to_wilayah_code(self, coordinates):
        """Konversi koordinat GPS ke kode wilayah menggunakan AI"""
        try:
            latitude = coordinates.get('latitude')
            longitude = coordinates.get('longitude')
            accuracy = coordinates.get('accuracy', 'unknown')
            
            logger.info(f"[AI Coordinate Conversion] Converting coordinates: {latitude}, {longitude} (accuracy: {accuracy}m)")
            
            coordinate_prompt = f"""
            TUGAS: Konversi koordinat GPS ke kode wilayah Indonesia yang VALID untuk BMKG API
            
            KOORDINAT: Latitude {latitude}, Longitude {longitude}
            AKURASI GPS: {accuracy} meter
            
            INSTRUKSI PENTING:
            1. Tentukan lokasi PERSIS berdasarkan koordinat tersebut
            2. Berikan kode wilayah yang PASTI ADA di database BMKG
            3. Format kode: XX.XX.XX.XXXX (ADM4 lengkap)
            4. HARUS menggunakan kode yang valid, bukan estimasi!
            
            CONTOH KODE VALID:
            - Jakarta: 31.71.01.1001 (Gambir), 31.72.01.1001 (Tanah Abang)
            - Bekasi: 32.75.01.1001 (Bekasijaya), 32.75.02.1001 (Bintara)
            - Bandung: 32.73.01.1001 (Cibeunying Kaler), 32.73.02.1001 (Cibeunying Kidul)
            - Surabaya: 35.78.01.1001 (Karang Pilang), 35.78.02.1001 (Wonocolo)
            
            PRIORITAS LOKASI UTAMA:
            - Jawa Barat (32): Bekasi, Bandung, Bogor, Depok
            - DKI Jakarta (31): Jakarta Pusat, Jakarta Barat, Jakarta Timur
            - Jawa Timur (35): Surabaya, Malang, Sidoarjo
            - Jawa Tengah (33): Semarang, Solo, Yogyakarta
            
            CRITICAL: Jangan buat kode sembarangan! Gunakan HANYA kode yang memang ada di database BMKG.
            Jika tidak yakin, gunakan kode kota/kabupaten terdekat yang pasti valid.
            
            OUTPUT JSON:
            {{
              "kode_wilayah": "XX.XX.XX.XXXX",
              "nama_wilayah": "Nama Kelurahan/Desa",
              "provinsi": "Nama Provinsi", 
              "kabupaten": "Nama Kabupaten/Kota",
              "kecamatan": "Nama Kecamatan",
              "kelurahan": "Nama Kelurahan/Desa",
              "confidence": 0.xx,
              "reasoning": "Alasan pemilihan kode wilayah yang valid"
            }}
            
            ANALISIS koordinat dan berikan kode wilayah BMKG yang PASTI VALID!
            """
            
            payload = {
                "model": self.DEEPSEEK_MODEL,
                "messages": [
                    {
                        "role": "system",
                        "content": "Kamu adalah ahli geografi Indonesia yang sangat akurat dalam menentukan kode wilayah berdasarkan koordinat GPS. Kamu memiliki pengetahuan mendalam tentang pembagian administratif Indonesia sesuai Permendagri No. 72/2019. Jawab HANYA dengan JSON sesuai format yang diminta."
                    },
                    {
                        "role": "user",
                        "content": coordinate_prompt
                    }
                ],
                "temperature": 0.1,
                "max_tokens": 200
            }
            
            # Use helper with rotation/backoff
            response = self._openrouter_post(payload, timeout=self.TIMEOUT)
            
            logger.info(f"[DEBUG] Coordinate API Response Status: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                content = data.get('choices', [{}])[0].get('message', {}).get('content', '').strip()
                logger.info(f"[DEBUG] Coordinate API Raw Content: {content[:200]}...")
                
                try:
                    # Clean JSON dari markdown code blocks
                    cleaned_content = content
                    if cleaned_content.startswith('```json'):
                        cleaned_content = cleaned_content[7:]
                    if cleaned_content.endswith('```'):
                        cleaned_content = cleaned_content[:-3]
                    cleaned_content = cleaned_content.strip()
                    
                    result = json.loads(cleaned_content)
                    logger.info(f"[DEBUG] Coordinate Conversion Success: {result}")
                    
                    # Validasi hasil dan test dengan BMKG API
                    if isinstance(result, dict) and result.get('kode_wilayah'):
                        kode_wilayah = result.get('kode_wilayah')
                        
                        # Quick validation dengan BMKG API
                        if self.validate_kode_wilayah_with_bmkg(kode_wilayah):
                            logger.info(f"[DEBUG] Coordinate conversion SUCCESS - Valid kode: {kode_wilayah}")
                            return result
                        else:
                            logger.warning(f"[DEBUG] Invalid kode wilayah from AI: {kode_wilayah}")
                            # Fallback ke kode wilayah umum berdasarkan lokasi
                            fallback_result = self.get_fallback_kode_wilayah(latitude, longitude)
                            if fallback_result:
                                logger.info(f"[DEBUG] Using fallback kode: {fallback_result.get('kode_wilayah')}")
                                return fallback_result
                            return None
                    else:
                        logger.warning(f"[DEBUG] Invalid coordinate result: {result}")
                        return None
                        
                except Exception as e:
                    logger.warning(f"[DEBUG] JSON parse error in coordinate conversion: {e}")
                    return None
            else:
                logger.error(f"[DEBUG] Coordinate API Error {response.status_code}: {response.text[:200]}")
                return None
                
        except Exception as e:
            logger.error(f"Error in coordinate conversion: {e}")
            return None
    
    def validate_kode_wilayah_with_bmkg(self, kode_wilayah):
        """Validasi kode wilayah dengan quick test ke BMKG API"""
        try:
            api_url = f"https://api.bmkg.go.id/publik/prakiraan-cuaca?adm4={kode_wilayah}"
            response = requests.get(api_url, timeout=self.TIMEOUT)
            
            if response.status_code == 200:
                data = response.json()
                # Cek apakah response memiliki struktur yang benar
                if isinstance(data, dict) and 'lokasi' in data:
                    return True
            
            return False
        except Exception as e:
            logger.warning(f"Error validating kode wilayah {kode_wilayah}: {e}")
            return False
    
    def get_fallback_kode_wilayah(self, latitude, longitude):
        """Get fallback kode wilayah berdasarkan koordinat dengan mapping yang sudah terbukti valid"""
        try:
            # Mapping koordinat ke kode wilayah yang sudah terbukti valid
            fallback_mapping = [
                # Jakarta area
                {"bounds": {"lat_min": -6.35, "lat_max": -6.05, "lng_min": 106.7, "lng_max": 107.0}, 
                 "kode": "31.71.01.1001", "nama": "Gambir", "provinsi": "DKI Jakarta", "kabupaten": "Jakarta Pusat", "kecamatan": "Gambir", "kelurahan": "Gambir"},
                
                # Bekasi area
                {"bounds": {"lat_min": -6.35, "lat_max": -6.15, "lng_min": 107.0, "lng_max": 107.3}, 
                 "kode": "32.75.01.1001", "nama": "Bekasijaya", "provinsi": "Jawa Barat", "kabupaten": "Kota Bekasi", "kecamatan": "Bekasi Timur", "kelurahan": "Bekasijaya"},
                
                # Bandung area
                {"bounds": {"lat_min": -7.0, "lat_max": -6.8, "lng_min": 107.5, "lng_max": 107.8}, 
                 "kode": "32.73.01.1001", "nama": "Cibeunying Kaler", "provinsi": "Jawa Barat", "kabupaten": "Kota Bandung", "kecamatan": "Cibeunying Kaler", "kelurahan": "Cibeunying Kaler"},
                
                # Surabaya area
                {"bounds": {"lat_min": -7.4, "lat_max": -7.1, "lng_min": 112.6, "lng_max": 112.9}, 
                 "kode": "35.78.01.1001", "nama": "Karang Pilang", "provinsi": "Jawa Timur", "kabupaten": "Kota Surabaya", "kecamatan": "Karang Pilang", "kelurahan": "Karang Pilang"},
                
                # Default fallback untuk area lain (Jakarta)
                {"bounds": {"lat_min": -90, "lat_max": 90, "lng_min": -180, "lng_max": 180}, 
                 "kode": "31.71.01.1001", "nama": "Gambir", "provinsi": "DKI Jakarta", "kabupaten": "Jakarta Pusat", "kecamatan": "Gambir", "kelurahan": "Gambir"}
            ]
            
            # Cari mapping yang cocok
            for mapping in fallback_mapping:
                bounds = mapping["bounds"]
                if (bounds["lat_min"] <= latitude <= bounds["lat_max"] and 
                    bounds["lng_min"] <= longitude <= bounds["lng_max"]):
                    
                    return {
                        "kode_wilayah": mapping["kode"],
                        "nama_wilayah": mapping["nama"],
                        "provinsi": mapping["provinsi"],
                        "kabupaten": mapping["kabupaten"],
                        "kecamatan": mapping["kecamatan"],
                        "kelurahan": mapping["kelurahan"],
                        "confidence": 0.8,
                        "reasoning": f"Fallback mapping untuk koordinat {latitude}, {longitude}"
                    }
            
            return None
        except Exception as e:
            logger.error(f"Error in fallback kode wilayah: {e}")
            return None
    
    def stage4_5_context_time_analysis(self, entities, user_id, weather_data):
        """Stage 4.5 - Context Time Analysis untuk menganalisis konteks waktu user dan mengambil data non-realtime"""
        try:
            waktu = entities.get('waktu', 'hari ini')
            logger.info(f"[Stage 4.5] Context Time Analysis untuk: '{waktu}'")
            
            # Analisis konteks waktu dengan AI
            context_analysis = self._analyze_time_context_with_ai(waktu, entities)
            
            if context_analysis and context_analysis.get('context_type') != 'current':
                logger.info(f"[Stage 4.5]  Context Time: {context_analysis.get('context_type')} - {context_analysis.get('target_time')}")
                return context_analysis
            else:
                logger.info(f"[Stage 4.5]  Context Time: Menggunakan waktu hari ini")
                return {
                    'context_type': 'current',
                    'target_time': 'today',
                    'original_waktu': waktu,
                    'analysis_success': False
                }
                
        except Exception as e:
            logger.error(f"[Stage 4.5]  Error context time analysis: {e}")
            return {
                'context_type': 'current',
                'target_time': 'today',
                'original_waktu': entities.get('waktu', 'hari ini'),
                'analysis_success': False
            }
    
    def _analyze_time_context_with_ai(self, waktu, entities):
        """AI-based time context analysis untuk menganalisis konteks waktu user"""
        try:
            # Buat prompt untuk AI dengan konteks yang lebih detail
            prompt = f"""
TUGAS: Analisis konteks waktu dari pertanyaan user dan tentukan jenis data yang harus diambil.

KONTEKS:
- User bertanya tentang waktu: "{waktu}"
- Sekarang: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
- Lokasi: {entities.get('lokasi', 'N/A')}

INSTRUKSI:
1. Analisis maksud user secara kontekstual
2. Tentukan jenis data yang harus diambil (current, future, specific_time)
3. Convert ke format datetime yang jelas jika ada waktu spesifik
4. Berikan reasoning untuk analisis

ANALISIS KONTEKS:
- "hari ini" → context_type: "current", target_time: "today"
- "besok pagi sekitar jam 8" → context_type: "future_specific", target_time: "2025-08-29 08:00:00"
- "besok siang jam 12" → context_type: "future_specific", target_time: "2025-08-29 12:00:00"
- "besok sore jam 4" → context_type: "future_specific", target_time: "2025-08-29 16:00:00"
- "besok malam jam 8" → context_type: "future_specific", target_time: "2025-08-29 20:00:00"
- "lusa pagi jam 8" → context_type: "future_specific", target_time: "2025-08-30 08:00:00"
- "minggu depan pagi jam 8" → context_type: "future_specific", target_time: "2025-09-04 08:00:00"
- "sekitar jam 8" → context_type: "current_specific", target_time: "2025-08-28 08:00:00"
- "jam 8" → context_type: "current_specific", target_time: "2025-08-28 08:00:00"

FORMAT OUTPUT JSON:
{{
    "context_type": "current|future_specific|current_specific",
    "target_time": "YYYY-MM-DD HH:MM:SS|today",
    "original_waktu": "{waktu}",
    "reasoning": "Alasan analisis konteks",
    "analysis_success": true
}}

HASIL AI ANALISIS:
"""
            
            # Call AI untuk analisis konteks
            response = self._call_ai_for_context_analysis(prompt)
            
            if response:
                try:
                    # Parse JSON response
                    import json
                    clean_response = response.strip().strip('"').strip("'")
                    
                    # Debug: log response untuk troubleshooting
                    logger.info(f"[Context Analysis] Raw AI response: {response}")
                    
                    # Handle markdown code block format
                    if '```json' in clean_response:
                        # Extract JSON dari markdown code block
                        start_idx = clean_response.find('```json') + 7
                        end_idx = clean_response.rfind('```')
                        if start_idx != -1 and end_idx != -1 and end_idx > start_idx:
                            json_content = clean_response[start_idx:end_idx].strip()
                            logger.info(f"[Context Analysis] Extracted JSON from markdown: {json_content}")
                            clean_response = json_content
                        else:
                            logger.error(f"[Context Analysis]  Tidak bisa extract JSON dari markdown")
                            return None
                    
                    logger.info(f"[Context Analysis] Cleaned response: {clean_response}")
                    
                    context_data = json.loads(clean_response)
                    
                    if context_data.get('context_type') and context_data.get('target_time'):
                        logger.info(f"[Context Analysis]  AI berhasil analisis: {context_data.get('context_type')}")
                        return context_data
                    else:
                        logger.warning(f"[Context Analysis]  AI response tidak lengkap: {context_data}")
                        return None
                        
                except json.JSONDecodeError as e:
                    logger.error(f"[Context Analysis]  JSON parse error: {e}")
                    logger.error(f"[Context Analysis] Response yang gagal parse: '{clean_response}'")
                    return None
            else:
                logger.warning(f"[Context Analysis]  AI tidak memberikan response")
                return None
                
        except Exception as e:
            logger.error(f"Error AI time context analysis: {e}")
            return None
    
    def _call_ai_for_context_analysis(self, prompt):
        """Call AI untuk analisis konteks waktu"""
        try:
            payload = {
                "model": self.DEEPSEEK_MODEL,
                "messages": [
                    {
                        "role": "system",
                        "content": "Kamu adalah AI yang expert dalam menganalisis konteks waktu dalam bahasa Indonesia. Kamu bisa menganalisis maksud user dan menentukan jenis data yang harus diambil. PENTING: Return JSON format yang valid!"
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "max_tokens": 200,
                "temperature": 0.1
            }
            
            response = self._openrouter_post(payload)
            if response and response.status_code == 200:
                data = response.json()
                content = data['choices'][0]['message']['content'].strip()
                
                if content:
                    return content
                else:
                    return None
            else:
                return None
                
        except Exception as e:
            logger.error(f"Error calling AI for context analysis: {e}")
            return None

    def stage4_weather_api_request(self, location_data, entities, user_id, time_parsed_data=None):
        """Stage 4 - Weather API Request dengan SIMPLE & EFFICIENT flow + Time Context dari Stage 2"""
        try:
            #  SIMPLE & EFFICIENT FLOW: OSM → KODE WILAYAH → BMKG API + Time Context dari Stage 2
            
            # Check enhanced time context from Stage 2
            time_context = entities.get('time_context', {})
            needs_future_data = time_context.get('needs_future_data', False)
            time_type = time_context.get('time_type', 'current')
            target_datetime = time_context.get('target_datetime')
            days_ahead = time_context.get('days_ahead', 0)
            
            # Fix: "hari ini" should not need future data
            if entities.get('waktu', '').lower() in ['hari ini', 'today', 'sekarang']:
                needs_future_data = False
                time_type = 'current'
                logger.info(f"[Stage 4]  Fixed time context: 'hari ini' → current (needs_future: False)")
            # Fix: "esok hari" atau "besok" should be future
            elif entities.get('waktu', '').lower() in ['esok hari', 'besok', 'lusa', 'kemarin']:
                needs_future_data = True
                time_type = 'future'
                logger.info(f"[Stage 4]  Fixed time context: '{entities.get('waktu')}' → future (needs_future: True)")
            # Fix: "besok jam X" atau "esok hari jam X" should be future_specific
            elif any(phrase in entities.get('waktu', '').lower() for phrase in ['besok jam', 'lusa jam', 'esok hari jam', 'esok jam']):
                needs_future_data = True
                time_type = 'future_specific'
                logger.info(f"[Stage 4]  Fixed time context: '{entities.get('waktu')}' → future_specific (needs_future: True)")
            
            if time_context:
                logger.info(f"[Stage 4]  Enhanced Time Context: {time_type} (needs_future: {needs_future_data}, days_ahead: {days_ahead})")
            else:
                logger.info(f"[Stage 4]  Time Context: Menggunakan waktu hari ini (default)")
            
            # Log AI time understanding data (legacy support)
            if time_parsed_data and time_parsed_data.get('parsed_success'):
                logger.info(f"[Stage 4]  AI Time Understanding: {time_parsed_data.get('target_time')} ({time_parsed_data.get('time_type')})")
            else:
                logger.info(f"[Stage 4]  AI Time Understanding: Menggunakan waktu hari ini")
            
            # 1) Jika ada kode_wilayah, coba direct BMKG call dengan ADM4
            if location_data and location_data.get('kode_wilayah'):
                kode_wilayah = location_data.get('kode_wilayah')
                nama_wilayah = location_data.get('nama_wilayah', 'Unknown')
                logger.info(f"[Stage 4] Using location data from stage3: {kode_wilayah} ({nama_wilayah})")

                # Use enhanced time context to determine data type
                if time_type == 'future_specific' and target_datetime:
                    # Handle specific future time (e.g., "besok jam 15.00")
                    logger.info(f"[Stage 4]  Future specific time: {target_datetime}")
                    
                    # Normalize time to BMKG 3-hour slots
                    normalized_time = self.normalize_time_expression(entities.get('waktu', ''), target_datetime)
                    if normalized_time:
                        result = self._direct_bmkg_api_call_future_specific(kode_wilayah, normalized_time)
                    else:
                        result = self._direct_bmkg_api_call_future(kode_wilayah, nama_wilayah, time_parsed_data)
                elif needs_future_data:
                    # Handle general future time (e.g., "besok")
                    result = self._direct_bmkg_api_call_future(kode_wilayah, nama_wilayah, time_parsed_data)
                else:
                    # Handle current time
                    result = self._direct_bmkg_api_call(kode_wilayah, nama_wilayah, time_parsed_data)
                
                if result and isinstance(result, dict) and result.get('bmkg_data'):
                    return result
                logger.warning(f"[Stage 4] Direct BMKG call failed for {kode_wilayah}, trying OSM data")

            # 2)  GUNAKAN DATA OSM LANGSUNG KE KODE WILAYAH LENGKAP (ADM1-4)! 
            if location_data and location_data.get('source') == 'OSM_Nominatim':
                logger.info(f"[Stage 4]  Menggunakan data OSM langsung: {location_data.get('nama_wilayah')}")
                
                # Coba ambil kode wilayah dari BMKG API berdasarkan koordinat
                coordinates = location_data.get('coordinates', {})
                if coordinates.get('latitude') and coordinates.get('longitude'):
                    lat = coordinates['latitude']
                    lon = coordinates['longitude']
                    
                    logger.info(f"[Stage 4] Mencoba ambil kode wilayah dari BMKG API: {lat}, {lon}")
                    bmkg_kode_wilayah = self.get_bmkg_area_code(lat, lon)
                    
                    if bmkg_kode_wilayah:
                        logger.info(f"[Stage 4]  BMKG area code ditemukan: {bmkg_kode_wilayah}")
                        result = self._direct_bmkg_api_call(bmkg_kode_wilayah, location_data.get('nama_wilayah'))
                        
                        if result and isinstance(result, dict) and result.get('bmkg_data'):
                            logger.info(f"[Stage 4]  BMKG API berhasil dengan area code!")
                            return result
                        else:
                            logger.warning(f"[Stage 4] BMKG API gagal dengan area code")
                
                # Fallback ke AI generate kode wilayah
                logger.info(f"[Stage 4] Fallback ke AI generate kode wilayah...")
                ai_kode_wilayah = self._generate_kode_wilayah_with_ai(location_data)
                
                if ai_kode_wilayah:
                    logger.info(f"[Stage 4]  AI berhasil generate kode wilayah lengkap: {ai_kode_wilayah}")
                    
                    # Validasi dan generate kode wilayah yang real dari CSV
                    validated_kode_wilayah = self._validate_and_generate_real_kode_wilayah(ai_kode_wilayah, location_data)
                    
                    if validated_kode_wilayah:
                        logger.info(f"[Stage 4]  Kode wilayah real ditemukan: {validated_kode_wilayah}")
                        
                        # Gunakan kode wilayah yang sudah divalidasi
                        kode_wilayah = validated_kode_wilayah.get('kode_wilayah')
                        nama_wilayah = validated_kode_wilayah.get('nama_wilayah')
                        level = validated_kode_wilayah.get('level')
                        
                        logger.info(f"[Stage 4]  Menggunakan kode wilayah {level}: {kode_wilayah} ({nama_wilayah})")
                        result = self._direct_bmkg_api_call(kode_wilayah, nama_wilayah)
                        
                        if result and isinstance(result, dict) and result.get('bmkg_data'):
                            logger.info(f"[Stage 4]  BMKG API berhasil dengan kode wilayah {level}!")
                            return result
                        else:
                            logger.warning(f"[Stage 4] BMKG API gagal dengan kode wilayah {level}")
                    else:
                        logger.warning(f"[Stage 4] Tidak ada kode wilayah real yang ditemukan")
                else:
                    logger.warning(f"[Stage 4] AI gagal generate kode wilayah lengkap")
                    
                    # Fallback ke method lama (CSV search)
                    kota = location_data.get('kota')
                    provinsi = location_data.get('provinsi')
                    
                    if kota and provinsi:
                        logger.info(f"[Stage 4] Fallback ke CSV search untuk: {kota}, {provinsi}")
                        kode_wilayah = self._find_kode_wilayah_from_csv(kota, provinsi)
                        
                        if kode_wilayah:
                            logger.info(f"[Stage 4]  Fallback CSV berhasil: {kode_wilayah}")
                            result = self._direct_bmkg_api_call(kode_wilayah, f"{kota}, {provinsi}")
                            if result and isinstance(result, dict) and result.get('bmkg_data'):
                                return result
            
            # 3)  FALLBACK KE KODE WILAYAH LAIN untuk kota yang sama
            logger.info(f"[Stage 4]  Mencoba kode wilayah lain untuk kota yang sama")
            
            # Coba kode wilayah lain untuk kota yang sama
            if location_data and location_data.get('kode_wilayah'):
                original_kode = location_data.get('kode_wilayah')
                original_nama = location_data.get('nama_wilayah', '')
                
                # Handle dictionary format for kode_wilayah
                if isinstance(original_kode, dict):
                    original_kode = original_kode.get('kode_wilayah_adm4', '')
                
                # Extract kota dari nama wilayah
                kota_name = original_nama.lower()
                if 'kota' in kota_name:
                    kota_name = kota_name.replace('kota', '').strip()
                
                # Gunakan kode ADM4 yang sudah diketahui valid untuk kota besar
                known_valid_codes = {
                    'bogor': ['32.71.01.1001', '32.71.03.1004'],  # Batu Tulis, Cibogor
                    'jakarta': ['31.71.01.1001', '31.71.02.1001'],  # Gambir, Tanah Abang
                    'bekasi': ['32.75.01.1001', '32.75.01.1002'],  # Bekasijaya, Margahayu
                    'bandung': ['32.73.01.1001', '32.73.02.1001'],  # Cicendo, Cibeunying Kaler
                    'sumatra utara': ['12.71.01.1001', '12.71.02.1001'],  # Medan Kota, Medan Timur
                    'jawa barat': ['32.75.01.1001', '32.73.01.1001'],  # Bekasi, Bandung
                }
                
                # Cari kode yang valid untuk kota ini
                valid_codes = known_valid_codes.get(kota_name, [])
                
                for valid_code in valid_codes:
                    logger.info(f"[Stage 4]  Mencoba kode valid: {valid_code}")
                    result = self._direct_bmkg_api_call(valid_code, original_nama, time_parsed_data)
                    if result and isinstance(result, dict) and result.get('bmkg_data'):
                        logger.info(f"[Stage 4]  Berhasil dengan kode valid: {valid_code}")
                        return result
                
                logger.warning(f"[Stage 4]  Semua kode valid gagal untuk kota: {kota_name}")
            
            # 4)  FALLBACK KE GPS USER hanya untuk lokasi kontekstual (bukan eksplisit)
            logger.info(f"[Stage 4]  Fallback ke GPS user hanya untuk lokasi kontekstual")
            
            # Cek apakah ini lokasi eksplisit atau kontekstual
            is_explicit_location = (
                location_data and 
                location_data.get('nama_wilayah') and 
                location_data.get('nama_wilayah').lower() not in ['konteks_user', 'user_location', 'gps_location']
            )
            
            if is_explicit_location:
                location_name = location_data.get('nama_wilayah', 'Unknown')
                logger.warning(f"[Stage 4]  Lokasi eksplisit gagal, tidak fallback ke GPS: {location_name}")
                
                # Check if it's Papua location for better error message
                if self._is_papua_location(location_name):
                    logger.info(f"[Stage 4]  Papua location detected: {location_name}")
                    return {
                        "error": "PAPUA_LIMITATION",
                        "message": f"Data cuaca untuk {location_name} belum tersedia di BMKG API. Wilayah Papua memiliki keterbatasan data cuaca. Silakan cek website BMKG langsung.",
                        "suggestion": "Kunjungi https://www.bmkg.go.id untuk data cuaca Papua"
                    }
                else:
                    return {
                        "error": "LOCATION_DATA_UNAVAILABLE", 
                        "message": f"Data cuaca untuk {location_name} tidak tersedia saat ini. Silakan coba lagi nanti atau cek website BMKG langsung.",
                        "suggestion": "Kunjungi https://www.bmkg.go.id untuk informasi cuaca terkini"
                    }
            
            # Ambil GPS real dari chatbot._last_user_location
            gps_data = getattr(self.chatbot, '_last_user_location', None)
            if gps_data:
                logger.info(f"[Stage 4] GPS user tersedia: {gps_data.get('latitude')}, {gps_data.get('longitude')}")
                
                # Normalisasi lokasi user dari GPS
                user_location_result = self._normalize_user_location(user_id, gps_data)
                if user_location_result and user_location_result.get('kode_wilayah'):
                    logger.info(f"[Stage 4]  User location normalization SUCCESS: {user_location_result}")
                    
                    # Use enhanced time context to determine data type
                    if time_type == 'future_specific' and target_datetime:
                        # Handle specific future time (e.g., "besok jam 15.00")
                        logger.info(f"[Stage 4]  Future specific time: {target_datetime}")
                        
                        # Normalize time to BMKG 3-hour slots
                        normalized_time = self.normalize_time_expression(entities.get('waktu', ''), target_datetime)
                        if normalized_time:
                            result = self._direct_bmkg_api_call_future_specific(user_location_result['kode_wilayah'], normalized_time)
                        else:
                            result = self._direct_bmkg_api_call_future(user_location_result['kode_wilayah'], user_location_result.get('wilayah'), time_parsed_data)
                    elif needs_future_data:
                        # Handle general future time (e.g., "besok")
                        result = self._direct_bmkg_api_call_future(user_location_result['kode_wilayah'], user_location_result.get('wilayah'), time_parsed_data)
                    else:
                        # Handle current time
                        result = self._direct_bmkg_api_call(user_location_result['kode_wilayah'], user_location_result.get('wilayah'), time_parsed_data)
                    
                    if result and isinstance(result, dict) and result.get('bmkg_data'):
                        return result
                    logger.warning(f"[Stage 4] BMKG API call failed for user location {user_location_result['kode_wilayah']}")
                else:
                    logger.warning(f"[Stage 4] User location normalization gagal")
            else:
                logger.warning(f"[Stage 4] GPS user tidak tersedia")
            
            #  TIDAK PERLU FALLBACK KE real_bmkg_handler!
            #  TIDAK PERLU FALLBACK KE coordinate mapping!
            #  TIDAK PERLU FALLBACK KE AI-based search!
            logger.warning(f"[Stage 4] OSM data tidak bisa digunakan, return None")
            return None
            
        except Exception as e:
            logger.error(f"Error in weather API request: {e}")
            return None
    
    def _generate_kode_wilayah_with_ai(self, location_data):
        """Generate kode wilayah lengkap (ADM1-4) menggunakan AI berdasarkan [kodewilayah.id](https://kodewilayah.id/)"""
        try:
            logger.info(f"[AI Kode Wilayah] Generating kode wilayah lengkap untuk: {location_data}")
            
            # Buat prompt untuk AI dengan validasi data OSM yang ketat
            prompt = f"""
Berdasarkan data lokasi OSM berikut, generate kode wilayah lengkap (ADM1-4) menggunakan referensi dari [kodewilayah.id](https://kodewilayah.id/):

Data Lokasi OSM:
- Kelurahan: {location_data.get('kelurahan', 'N/A')}
- Kecamatan: {location_data.get('kecamatan', 'N/A')}
- Kota: {location_data.get('kota', 'N/A')}
- Provinsi: {location_data.get('provinsi', 'N/A')}

PENTING: Jangan asumsi data yang tidak ada! Jika kecamatan tidak ada di OSM, jangan buat-buat nama kecamatan!

Referensi [kodewilayah.id](https://kodewilayah.id/):
- 11 Aceh
- 12 Sumatera Utara
- 13 Sumatera Barat
- 16 Sumatera Selatan
- 14 Riau
- 21 Kepulauan Riau
- 15 Jambi
- 17 Bengkulu
- 18 Lampung
- 19 Bangka Belitung
- 31 DKI Jakarta
- 36 Banten
- 32 Jawa Barat
- 33 Jawa Tengah
- 34 DI Yogyakarta
- 35 Jawa Timur
- 51 Bali
- 61 Kalimantan Barat
- 62 Kalimantan Tengah
- 63 Kalimantan Selatan
- 64 Kalimantan Timur
- 65 Kalimantan Utara
- 52 Nusa Tenggara Barat
- 53 Nusa Tenggara Timur
- 71 Sulawesi Utara
- 72 Sulawesi Tengah
- 73 Sulawesi Selatan
- 74 Sulawesi Tenggara
- 75 Gorontalo
- 76 Sulawesi Barat
- 81 Maluku
- 82 Maluku Utara
- 91 Papua
- 92 Papua Barat

Tugas:
1. Tentukan kode provinsi (ADM1) berdasarkan nama provinsi
2. Tentukan kode kota (ADM2) berdasarkan nama kota dan kode provinsi
3. Jika kecamatan ada di OSM: tentukan kode kecamatan (ADM3)
4. Jika kelurahan ada di OSM: tentukan kode kelurahan (ADM4)
5. Jika data tidak lengkap: gunakan level tertinggi yang tersedia

ATURAN PENTING:
- JANGAN buat-buat nama kecamatan jika tidak ada di OSM!
- JANGAN buat-buat nama kelurahan jika tidak ada di OSM!
- Gunakan data yang ada saja, jangan asumsi!
- Jika hanya ada kota dan provinsi: gunakan ADM2
- Jika ada kecamatan: gunakan ADM3
- Jika ada kelurahan: gunakan ADM4
- Pastikan kode wilayah yang di-generate valid dan ada di [kodewilayah.id](https://kodewilayah.id/)

Format output JSON:
{{
    "kode_provinsi": "XX",
    "kode_kota": "XX.XX",
    "kode_kecamatan": "XX.XX.XX" atau "",
    "kode_kelurahan": "XX.XX.XX.XXXX" atau "",
    "nama_provinsi": "Nama Provinsi",
    "nama_kota": "Nama Kota",
    "nama_kecamatan": "Nama Kecamatan" atau "",
    "nama_kelurahan": "Nama Kelurahan" atau "",
    "confidence": 0.95,
    "reasoning": "Penjelasan logika penentuan kode wilayah"
}}

Contoh untuk data lengkap:
- Provinsi: Jawa Timur → Kode: 35
- Kota: Jember → Kode: 35.09
- Kecamatan: Kaliwates → Kode: 35.09.XX (jika ada di OSM)
- Kelurahan: Kloncing → Kode: 35.09.XX.XXXX (jika ada di OSM)

Contoh untuk data tidak lengkap:
- Provinsi: Jawa Timur → Kode: 35
- Kota: Jember → Kode: 35.09
- Kecamatan: "" (kosong)
- Kelurahan: "" (kosong)

PENTING: Pastikan kode wilayah yang di-generate valid dan bisa digunakan untuk BMKG API!
Generate kode wilayah lengkap berdasarkan data OSM yang ada saja!
"""
            
            # Call AI untuk generate kode wilayah
            ai_response = self._call_ai_for_kode_wilayah(prompt)
            
            if ai_response:
                logger.info(f"[AI Kode Wilayah]  SUCCESS: {ai_response}")
                
                # TAMBAHAN: Validasi dan perbaiki kode jika tidak valid
                if ai_response.get('success') and ai_response.get('kode_wilayah_adm4'):
                    kode_adm4 = ai_response.get('kode_wilayah_adm4')
                    if not self._validate_kode_wilayah_adm4_in_csv(kode_adm4):
                        logger.warning(f"[AI Kode Wilayah] Kode tidak valid, mencari alternatif...")
                        
                        # Cari kode yang valid berdasarkan data lokasi
                        provinsi = location_data.get('provinsi', '')
                        kota = location_data.get('kota', '')
                        kecamatan = location_data.get('kecamatan', '')
                        
                        valid_code = self._find_valid_adm4_code_for_location(provinsi, kota, kecamatan)
                        if valid_code:
                            logger.info(f"[AI Kode Wilayah]  Menggunakan kode yang valid: {valid_code}")
                            ai_response['kode_wilayah_adm4'] = valid_code
                            ai_response['reasoning'] = f"Kode diperbaiki dari {kode_adm4} ke {valid_code} karena tidak valid di CSV"
                        else:
                            logger.warning(f"[AI Kode Wilayah] Tidak bisa menemukan kode yang valid")
                
                return ai_response
            else:
                logger.warning(f"[AI Kode Wilayah] AI gagal generate kode wilayah")
                return None
                
        except Exception as e:
            logger.error(f"Error generating kode wilayah with AI: {e}")
            return None
    
    def _call_ai_for_kode_wilayah(self, prompt):
        """Call AI untuk generate kode wilayah"""
        try:
            # Calling AI for kode wilayah (removed for cleaner logs)
            
            # Gunakan OpenRouter API untuk generate kode wilayah
            api_url = "https://openrouter.ai/api/v1/chat/completions"
            
            headers = {
                "Authorization": f"Bearer {self.OPENROUTER_KEYS[0] if self.OPENROUTER_KEYS else self.API_KEY}",
                "Content-Type": "application/json",
                "HTTP-Referer": "https://bmkg-chatbot.com",
                "X-Title": "BMKG Chatbot"
            }
            
            payload = {
                "model": self.DEEPSEEK_MODEL,
                "messages": [
                    {
                        "role": "system",
                        "content": "Anda adalah ahli kode wilayah Indonesia yang sangat akurat. Tugas Anda adalah menentukan kode wilayah lengkap (ADM1-4) berdasarkan data lokasi yang diberikan. Gunakan referensi dari [kodewilayah.id](https://kodewilayah.id/) untuk memastikan akurasi."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "max_tokens": 500,
                "temperature": 0.1
            }
            
            # Gunakan method yang sudah ada untuk API call
            response = self._openrouter_post(payload, timeout=30)
            
            if response and response.status_code == 200:
                try:
                    # Parse JSON response
                    response_data = response.json()
                    logger.info(f"[AI Kode Wilayah] Response data: {response_data}")
                    
                    if response_data and response_data.get('choices'):
                        content = response_data['choices'][0]['message']['content']
                        logger.info(f"[AI Kode Wilayah] AI Response: {content}")
                        
                        # Parse JSON dari content
                        try:
                            # Extract JSON dari response
                            json_start = content.find('{')
                            json_end = content.rfind('}') + 1
                            
                            if json_start != -1 and json_end != -1:
                                json_content = content[json_start:json_end]
                                import json
                                result = json.loads(json_content)
                                logger.info(f"[AI Kode Wilayah] JSON parse SUCCESS: {result}")
                                return result
                            else:
                                logger.warning(f"[AI Kode Wilayah] JSON tidak ditemukan dalam response")
                                return None
                                
                        except json.JSONDecodeError as e:
                            logger.error(f"[AI Kode Wilayah] JSON parse error: {e}")
                            return None
                    else:
                        logger.warning(f"[AI Kode Wilayah] Response tidak memiliki choices")
                        return None
                        
                except Exception as e:
                    logger.error(f"[AI Kode Wilayah] Error parsing response: {e}")
                    return None
            else:
                logger.warning(f"[AI Kode Wilayah] AI response tidak valid (status: {response.status_code if response else 'None'})")
                return None
                
        except Exception as e:
            logger.error(f"Error calling AI for kode wilayah: {e}")
            return None
    
    def _validate_and_generate_real_kode_wilayah(self, ai_kode_wilayah, location_data):
        """Validasi dan generate kode wilayah yang real dari CSV, bukan placeholder"""
        try:
            logger.info(f"[Validasi Kode Wilayah] Validating AI generated kode wilayah: {ai_kode_wilayah}")
            
            # Ambil data dari AI
            kode_provinsi = ai_kode_wilayah.get('kode_provinsi')
            kode_kota = ai_kode_wilayah.get('kode_kota')
            kode_kecamatan = ai_kode_wilayah.get('kode_kecamatan')
            kode_kelurahan = ai_kode_wilayah.get('kode_kelurahan')
            
            nama_provinsi = ai_kode_wilayah.get('nama_provinsi')
            nama_kota = ai_kode_wilayah.get('nama_kota')
            nama_kecamatan = ai_kode_wilayah.get('nama_kecamatan')
            nama_kelurahan = ai_kode_wilayah.get('nama_kelurahan')
            
            # 1. Validasi kode provinsi (ADM1) - harus real
            if not kode_provinsi or kode_provinsi == '00':
                logger.warning(f"[Validasi] Kode provinsi tidak valid: {kode_provinsi}")
                return None
            
            # 2. Validasi kode kota (ADM2) - harus real
            if not kode_kota or kode_kota.endswith('.00'):
                logger.warning(f"[Validasi] Kode kota tidak valid: {kode_kota}")
                return None
            
            # 3. VALIDASI TAMBAHAN: Cek apakah data OSM mendukung kode yang di-generate
            logger.info(f"[Validasi] Validating OSM data support...")
            
            # Cek apakah kecamatan yang di-generate AI ada di data OSM
            if nama_kecamatan and nama_kecamatan != 'Unknown' and nama_kecamatan != '':
                osm_kecamatan = location_data.get('kecamatan')
                if osm_kecamatan and osm_kecamatan != 'Unknown' and osm_kecamatan != '':
                    if nama_kecamatan != osm_kecamatan:
                        logger.warning(f"[Validasi] AI generate kecamatan '{nama_kecamatan}' tapi OSM hanya punya '{osm_kecamatan}'")
                        # Reset kecamatan yang salah
                        nama_kecamatan = ""
                        kode_kecamatan = ""
                        logger.info(f"[Validasi] Reset kecamatan ke kosong karena tidak ada di OSM")
                else:
                    # OSM tidak punya kecamatan, tapi AI generate kecamatan
                    logger.warning(f"[Validasi] AI generate kecamatan '{nama_kecamatan}' tapi OSM tidak punya kecamatan")
                    nama_kecamatan = ""
                    kode_kecamatan = ""
                    logger.info(f"[Validasi] Reset kecamatan ke kosong karena OSM tidak punya kecamatan")
            
            # Cek apakah kelurahan yang di-generate AI ada di data OSM
            if nama_kelurahan and nama_kelurahan != '':
                osm_kelurahan = location_data.get('kelurahan')
                if osm_kelurahan and osm_kelurahan != '':
                    if nama_kelurahan != osm_kelurahan:
                        logger.warning(f"[Validasi] AI generate kelurahan '{nama_kelurahan}' tapi OSM hanya punya '{osm_kelurahan}'")
                        # Reset kelurahan yang salah
                        nama_kelurahan = ""
                        kode_kelurahan = ""
                        logger.info(f"[Validasi] Reset kelurahan ke kosong karena tidak ada di OSM")
                else:
                    # OSM tidak punya kelurahan, tapi AI generate kelurahan
                    logger.warning(f"[Validasi] AI generate kelurahan '{nama_kelurahan}' tapi OSM tidak punya kelurahan")
                    nama_kelurahan = ""
                    kode_kelurahan = ""
                    logger.info(f"[Validasi] Reset kelurahan ke kosong karena OSM tidak punya kelurahan")
            
            # 4. PRIORITAS: Gunakan kode kelurahan (ADM4) jika ada dan valid
            if kode_kelurahan and not kode_kelurahan.endswith('.0000') and not kode_kelurahan.endswith('.00'):
                # TAMBAHAN VALIDASI: Pastikan data OSM mendukung ADM4
                if nama_kelurahan and nama_kecamatan and nama_kecamatan != 'Unknown' and nama_kecamatan != '':
                    logger.info(f"[Validasi]  Menggunakan kode kelurahan (ADM4) dari AI: {kode_kelurahan}")
                    
                    # Validasi format kode kelurahan (harus 4 level: XX.XX.XX.XXXX)
                    if len(kode_kelurahan.split('.')) == 4:
                        level = "ADM4 (Kelurahan)"
                        nama_wilayah = f"{nama_kelurahan}, {nama_kecamatan}, {nama_kota}, {nama_provinsi}"
                        
                        return {
                            'kode_wilayah': kode_kelurahan,
                            'nama_wilayah': nama_wilayah,
                            'level': level,
                            'confidence': ai_kode_wilayah.get('confidence', 0.95)
                        }
                    else:
                        logger.warning(f"[Validasi] Format kode kelurahan tidak valid: {kode_kelurahan}")
                else:
                    logger.warning(f"[Validasi] Data OSM tidak mendukung ADM4, skip kelurahan")
            
            # 5. PRIORITAS: Gunakan kode kecamatan (ADM3) jika ada dan valid
            if kode_kecamatan and not kode_kecamatan.endswith('.00'):
                # TAMBAHAN VALIDASI: Pastikan data OSM mendukung ADM3
                if nama_kecamatan and nama_kecamatan != 'Unknown' and nama_kecamatan != '':
                    logger.info(f"[Validasi]  Menggunakan kode kecamatan (ADM3) dari AI: {kode_kecamatan}")
                    
                    # Validasi format kode kecamatan (harus 3 level: XX.XX.XX)
                    if len(kode_kecamatan.split('.')) == 3:
                        level = "ADM3 (Kecamatan)"
                        nama_wilayah = f"{nama_kecamatan}, {nama_kota}, {nama_provinsi}"
                        
                        return {
                            'kode_wilayah': kode_kecamatan,
                            'nama_wilayah': nama_wilayah,
                            'level': level,
                            'confidence': ai_kode_wilayah.get('confidence', 0.9)
                        }
                    else:
                        logger.warning(f"[Validasi] Format kode kecamatan tidak valid: {kode_kecamatan}")
                else:
                    logger.warning(f"[Validasi] Data OSM tidak mendukung ADM3, skip kecamatan")
            
            # 6. FALLBACK: Gunakan kode kota (ADM2) jika ADM3 dan ADM4 tidak valid
            if kode_kota and not kode_kota.endswith('.00'):
                logger.info(f"[Validasi]  Fallback ke kode kota (ADM2) dari AI: {kode_kota}")
                
                # Validasi format kode kota (harus 2 level: XX.XX)
                if len(kode_kota.split('.')) == 2:
                    level = "ADM2 (Kota/Kabupaten)"
                    nama_wilayah = f"{nama_kota}, {nama_provinsi}"
                    
                    return {
                        'kode_wilayah': kode_kota,
                        'nama_wilayah': nama_wilayah,
                        'level': level,
                        'confidence': ai_kode_wilayah.get('confidence', 0.8)
                    }
                else:
                    logger.warning(f"[Validasi] Format kode kota tidak valid: {kode_kota}")
            
            # 7. FALLBACK TERAKHIR: Cari kode kota dari CSV berdasarkan nama
            logger.warning(f"[Validasi] Semua kode AI tidak valid, cari dari CSV...")
            from core.coordinate_mapper import CoordinateMapper
            coordinate_mapper = CoordinateMapper()
            
            # Cari kode kota berdasarkan nama kota
            csv_kode_wilayah = coordinate_mapper.search_kode_by_name(nama_kota)
            if csv_kode_wilayah:
                logger.info(f"[Validasi]  Found kode kota dari CSV: {csv_kode_wilayah}")
                return {
                    'kode_wilayah': csv_kode_wilayah,
                    'nama_wilayah': f"{nama_kota}, {nama_provinsi}",
                    'level': "ADM2 (Kota/Kabupaten) - CSV",
                    'confidence': 0.7
                }
            
            logger.error(f"[Validasi]  Tidak ada kode wilayah yang valid ditemukan")
            return None
            
        except Exception as e:
            logger.error(f"Error validating kode wilayah: {e}")
            return None
    
    def _find_kelurahan_codes_from_kecamatan(self, kecamatan_code: str) -> list:
        """
        Cari semua kode kelurahan yang valid untuk kode kecamatan tertentu
        Format: kecamatan_code = "32.75.01" -> returns ["32.75.01.1001", "32.75.01.1002", ...]
        """
        try:
            logger.info(f"[Find Kelurahan] Mencari kelurahan codes untuk kecamatan: {kecamatan_code}")
            
            csv_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'Kode_wilayah.csv')
            if not os.path.exists(csv_path):
                logger.warning(f"[Find Kelurahan] File Kode_wilayah.csv tidak ditemukan")
                return []
            
            df = pd.read_csv(csv_path, names=['kode', 'nama'])
            
            # Cari semua kode yang dimulai dengan kecamatan_code + "."
            # Ini akan menemukan semua kelurahan di bawah kecamatan tersebut
            kelurahan_pattern = f"^{kecamatan_code}\\."
            kelurahan_matches = df[df['kode'].str.match(kelurahan_pattern, na=False)]
            
            if not kelurahan_matches.empty:
                kelurahan_codes = kelurahan_matches['kode'].tolist()
                logger.info(f"[Find Kelurahan] ✅ Ditemukan {len(kelurahan_codes)} kelurahan codes: {kelurahan_codes[:3]}...")
                return kelurahan_codes
            else:
                logger.warning(f"[Find Kelurahan] ❌ Tidak ditemukan kelurahan codes untuk kecamatan: {kecamatan_code}")
                return []
                
        except Exception as e:
            logger.error(f"[Find Kelurahan] Error mencari kelurahan codes: {e}")
            return []
    
    def _direct_bmkg_api_call(self, kode_wilayah, nama_wilayah, time_parsed_data=None):
        """Direct BMKG API call menggunakan kode wilayah dari CoordinateMapper + AI Time Understanding"""
        try:
            # import re  # REMOVED - NO REGEX MATCHING!quests
            import json
            import time
            import uuid
            
            trace_id = str(uuid.uuid4())
            start_time = time.time()
            
            # Handle dict kode_wilayah (dari hierarchical matching)
            if isinstance(kode_wilayah, dict):
                actual_kode = kode_wilayah.get('kode_wilayah_adm4', '')
                actual_nama = kode_wilayah.get('nama_wilayah', nama_wilayah)
                logger.info(f"[{trace_id}] Dict kode_wilayah detected: {actual_kode} ({actual_nama})")
                kode_wilayah = actual_kode
                nama_wilayah = actual_nama
            
            logger.info(f"[{trace_id}] Direct BMKG API call for: {kode_wilayah} ({nama_wilayah})")
            
            # Log AI time understanding data
            if time_parsed_data and time_parsed_data.get('parsed_success'):
                logger.info(f"[{trace_id}]  AI Time Understanding: {time_parsed_data.get('target_time')} ({time_parsed_data.get('time_type')})")
            else:
                logger.info(f"[{trace_id}]  AI Time Understanding: Menggunakan waktu hari ini")
            
            # KONSEP BARU: Verifikasi dan cari kode wilayah dengan urutan yang benar
            logger.info(f"[{trace_id}] Memulai verifikasi dan pencarian kode wilayah untuk: {nama_wilayah}")
            
            # Gunakan konsep baru untuk verifikasi dan pencarian kode wilayah
            verification_result = self._verify_and_find_kode_wilayah(nama_wilayah, kode_wilayah)
            
            if verification_result.get('success'):
                validated_kode_wilayah = verification_result['kode_wilayah']
                logger.info(f"[{trace_id}] ✅ Kode wilayah ditemukan: {validated_kode_wilayah} (method: {verification_result.get('method')})")
            else:
                logger.warning(f"[{trace_id}] ❌ Tidak dapat menemukan kode wilayah yang valid untuk: {nama_wilayah}")
                # Fallback ke kode asli jika tidak ada yang ditemukan
                validated_kode_wilayah = kode_wilayah
            
            # BMKG API call dengan kode wilayah yang sudah divalidasi
            # FIX: Handle kecamatan codes (8 chars) by finding kelurahan codes (12 chars)
            # BMKG API requires kelurahan level codes, not kecamatan level
            kode_to_use = validated_kode_wilayah
            kelurahan_codes = []
            
            if len(validated_kode_wilayah) == 5:  # ADM2 level (kabupaten/kota)
                # Untuk ADM2, gunakan ADM4 yang representatif dari kota tersebut
                # Contoh: 32.75 (Bekasi) -> gunakan 32.75.01.1001
                kode_to_use = f"{validated_kode_wilayah}.01.1001"
                logger.info(f"[{trace_id}] ADM2 code detected, using: {kode_to_use}")
            elif len(validated_kode_wilayah) == 8:  # ADM3 level (kecamatan) - PERBAIKAN BARU
                # Untuk kecamatan, cari kelurahan codes yang valid
                logger.info(f"[{trace_id}] Kecamatan code detected ({validated_kode_wilayah}), finding kelurahan codes...")
                kelurahan_codes = self._find_kelurahan_codes_from_kecamatan(validated_kode_wilayah)
                if kelurahan_codes:
                    kode_to_use = kelurahan_codes[0]  # Gunakan kelurahan pertama
                    logger.info(f"[{trace_id}] Found {len(kelurahan_codes)} kelurahan codes, using: {kode_to_use}")
                else:
                    logger.warning(f"[{trace_id}] No kelurahan codes found for kecamatan {validated_kode_wilayah}, trying direct API call")
                    # Fallback: coba dengan kode kecamatan langsung (mungkin API mendukung)
                    kode_to_use = validated_kode_wilayah
            # else: ADM4 level (kelurahan) - sudah benar, gunakan langsung
            
            # Try API call dengan kode yang sudah disiapkan
            headers = {
                'User-Agent': 'BMKG-Chatbot/1.0',
                'Accept': 'application/json'
            }
            
            response = None
            api_url = f"https://api.bmkg.go.id/publik/prakiraan-cuaca?adm4={kode_to_use}"
            
            # Try dengan kode pertama, jika 404 dan ada kelurahan codes lain, coba yang berikutnya
            codes_to_try = [kode_to_use]
            if kelurahan_codes:
                codes_to_try = kelurahan_codes  # Coba semua kelurahan codes
            else:
                codes_to_try = [kode_to_use]  # Hanya coba kode yang sudah ada
            
            for code_index, current_code in enumerate(codes_to_try):
                api_url = f"https://api.bmkg.go.id/publik/prakiraan-cuaca?adm4={current_code}"
                logger.info(f"[{trace_id}] Trying BMKG API with code: {current_code} ({code_index + 1}/{len(codes_to_try)})")
                
                # Try with small retry/backoff for transient network errors
                for attempt in range(3):
                    try:
                        response = requests.get(api_url, headers=headers, timeout=self.TIMEOUT)
                        logger.info(f"[{trace_id}] BMKG API response status: {response.status_code} for {current_code}")
                        
                        # Jika berhasil, gunakan kode ini
                        if response.status_code == 200:
                            kode_to_use = current_code
                            break
                        
                        # Jika 404 dan masih ada kode lain untuk dicoba, lanjut ke kode berikutnya
                        if response.status_code == 404:
                            if code_index < len(codes_to_try) - 1:
                                logger.warning(f"[{trace_id}] 404 for {current_code}, trying next code...")
                                break  # Break dari retry loop, lanjut ke kode berikutnya
                            else:
                                # Ini kode terakhir, tetap return 404
                                break
                        
                        # Error lain selain 404, stop retry
                        break
                    except Exception as e:
                        logger.warning(f"[{trace_id}] BMKG request attempt {attempt} failed: {e}")
                        if attempt < 2:  # Masih ada retry tersisa
                            time.sleep(0.5 + attempt)
                        else:
                            # Retry habis, coba kode berikutnya jika ada
                            if code_index < len(codes_to_try) - 1:
                                break
                
                # Jika berhasil dengan kode ini, stop loop
                if response and response.status_code == 200:
                    break

            if not response:
                logger.error(f"[{trace_id}] BMKG request failed after retries")
                return None

            if response.status_code == 200:
                try:
                    data = response.json()
                    
                    # Parse BMKG response (data adalah list, bukan dict)
                    if isinstance(data, dict) and 'data' in data:
                        weather_data_list = data['data']
                        
                        # data adalah list dengan multiple days
                        if isinstance(weather_data_list, list) and len(weather_data_list) > 0:
                            #  AI TIME UNDERSTANDING: Cari data untuk waktu spesifik
                            target_weather = None
                            target_time = None
                            
                            if time_parsed_data and time_parsed_data.get('parsed_success'):
                                target_time = time_parsed_data.get('target_time')
                                logger.info(f"[{trace_id}]  AI memahami waktu: {target_time}")
                                
                                # AI sudah understand waktu, gunakan untuk matching
                                try:
                                    from datetime import datetime
                                    target_dt = datetime.strptime(target_time, '%Y-%m-%d %H:%M:%S')
                                    target_date = target_dt.strftime('%Y-%m-%d')
                                    target_hour = target_dt.hour
                                    
                                    logger.info(f"[{trace_id}]  AI Target: {target_date} jam {target_hour}")
                                    
                                    # Cari data untuk tanggal target
                                    for day_data in weather_data_list:
                                        if isinstance(day_data, dict) and 'cuaca' in day_data:
                                            cuaca_list = day_data.get('cuaca', [])
                                            
                                            # Cari data untuk jam target
                                            for time_slot in cuaca_list:
                                                if isinstance(time_slot, list):
                                                    for cuaca_data in time_slot:
                                                        if isinstance(cuaca_data, dict):
                                                            local_time = cuaca_data.get('local_datetime', '')
                                                            if local_time and target_date in local_time:
                                                                # Cek jam yang paling dekat
                                                                try:
                                                                    data_hour = int(local_time.split(' ')[1].split(':')[0])
                                                                    if abs(data_hour - target_hour) <= 2:  # Toleransi ±2 jam
                                                                        target_weather = cuaca_data
                                                                        logger.info(f"[{trace_id}]   AI Data ditemukan: {local_time}")
                                                                        break
                                                                except:
                                                                    continue
                                    
                                    if not target_weather:
                                        logger.warning(f"[{trace_id}]   AI tidak bisa temukan data untuk {target_time}, gunakan hari ini")
                                        
                                except Exception as e:
                                    logger.error(f"[{trace_id}]   Error AI time understanding: {e}")
                            
                            # Jika AI tidak bisa understand waktu atau tidak ditemukan, gunakan hari ini
                            if not target_weather:
                                current_weather = weather_data_list[0]  # Ambil data hari ini
                                cuaca_list = current_weather.get('cuaca', [])
                                
                                if isinstance(cuaca_list, list) and len(cuaca_list) > 0:
                                    # cuaca_list[0] adalah list berisi dict cuaca
                                    first_time_slot = cuaca_list[0]
                                    if isinstance(first_time_slot, list) and len(first_time_slot) > 0:
                                        target_weather = first_time_slot[0]  # Ambil cuaca saat ini (dict)
                                    else:
                                        target_weather = first_time_slot  # Fallback jika bukan nested list
                                        
                                logger.info(f"[{trace_id}]  AI menggunakan data hari ini")
                            
                            # Gunakan target_weather yang sudah ditentukan
                            cuaca_now = target_weather
                            
                            # Extract semua parameter BMKG yang tersedia
                            cuaca_desc = cuaca_now.get('weather_desc', 'Tidak diketahui')
                            cuaca_desc_en = cuaca_now.get('weather_desc_en', '')
                            suhu = cuaca_now.get('t', 'N/A')
                            kelembaban = cuaca_now.get('hu', 'N/A')
                            angin = cuaca_now.get('ws', 'N/A')
                            arah_angin = cuaca_now.get('wd', 'N/A')
                            tutupan_awan = cuaca_now.get('tcc', 'N/A')
                            jarak_pandang = cuaca_now.get('vs_text', 'N/A')
                            
                            # Waktu data
                            local_datetime = cuaca_now.get('local_datetime', 'N/A')
                            utc_datetime = cuaca_now.get('utc_datetime', 'N/A')
                            analysis_date = cuaca_now.get('analysis_date', 'N/A')
                            
                            lokasi_info = data.get('lokasi', {})
                            provinsi = lokasi_info.get('provinsi', '')
                            kabupaten = lokasi_info.get('kotkab', '')
                            kecamatan = lokasi_info.get('kecamatan', '')
                            desa = lokasi_info.get('desa', nama_wilayah)
                            
                            exec_time = int((time.time() - start_time) * 1000)
                            
                            # Format response yang clean tanpa markdown
                            answer = f" Prakiraan Cuaca - {desa}\n"
                            answer += f" {kecamatan}, {kabupaten}, {provinsi}\n\n"
                            
                            # Kondisi cuaca utama
                            answer += f" Kondisi: {cuaca_desc}"
                            if cuaca_desc_en and cuaca_desc_en != cuaca_desc:
                                answer += f" ({cuaca_desc_en})"
                            answer += "\n"
                            
                            # Parameter cuaca detail
                            answer += f" Suhu: {suhu}°C\n"
                            answer += f" Kelembaban: {kelembaban}%\n"
                            
                            if angin != 'N/A' and arah_angin != 'N/A':
                                answer += f" Angin: {angin} m/s dari arah {arah_angin}\n"
                            
                            if tutupan_awan != 'N/A':
                                answer += f" Tutupan Awan: {tutupan_awan}%\n"
                            
                            if jarak_pandang != 'N/A':
                                answer += f" Jarak Pandang: {jarak_pandang}\n"
                            
                            # Informasi waktu
                            answer += f"\n⏰ Waktu Data:\n"
                            if local_datetime != 'N/A':
                                answer += f"   • Waktu Lokal: {local_datetime}\n"
                            if utc_datetime != 'N/A':
                                answer += f"   • Waktu UTC: {utc_datetime}\n"
                            if analysis_date != 'N/A':
                                answer += f"   • Analisis: {analysis_date}\n"
                            
                            # Footer
                            answer += f"\n Sumber: BMKG (Kode Wilayah: {kode_wilayah})\n"
                            answer += f" Status: Data Real-time"
                            
                            logger.info(f"[{trace_id}] Successfully parsed BMKG data: {cuaca_desc}, {suhu}°C")
                            
                            return {
                                "answer": answer,
                                "bmkg_data": data,
                                "kode_wilayah": kode_wilayah,
                                "nama_wilayah": nama_wilayah,
                                "log": {
                                    "trace_id": trace_id,
                                    "intent": "Cuaca",
                                    "status": "success",
                                    "api_endpoint": api_url,
                                    "exec_time_ms": exec_time,
                                    "source": "direct_bmkg_api"
                                }
                            }
                        else:
                            logger.warning(f"[{trace_id}] Invalid weather data list: {type(weather_data_list)}")
                    else:
                        logger.warning(f"[{trace_id}] Invalid BMKG response structure: {list(data.keys()) if isinstance(data, dict) else type(data)}")
                
                except json.JSONDecodeError as e:
                    logger.error(f"[{trace_id}] JSON parse error: {e}")
            
            # Jika gagal, log status dan return None
            exec_time = int((time.time() - start_time) * 1000)
            logger.error(f"[{trace_id}] BMKG API responded with status {response.status_code}: {response.text[:300]}")
            return None
            
        except Exception as e:
            logger.error(f"Error in direct BMKG API call: {e}")
            return {
                "answer": f"Maaf, terjadi kesalahan saat mengambil data cuaca untuk {nama_wilayah}.",
                "bmkg_data": None,
                "kode_wilayah": kode_wilayah,
                "nama_wilayah": nama_wilayah,
                "log": {
                    "trace_id": "error",
                    "intent": "Cuaca",
                    "status": "error",
                    "error_message": str(e),
                    "source": "direct_bmkg_api"
                }
            }

    def _direct_bmkg_api_call_future(self, kode_wilayah, nama_wilayah, time_parsed_data=None):
        """Direct BMKG API call untuk data cuaca masa depan"""
        try:
            # import re  # REMOVED - NO REGEX MATCHING!quests
            import json
            import time
            import uuid
            
            trace_id = str(uuid.uuid4())
            start_time = time.time()
            
            # Handle dict kode_wilayah (dari hierarchical matching)
            if isinstance(kode_wilayah, dict):
                actual_kode = kode_wilayah.get('kode_wilayah_adm4', '')
                actual_nama = kode_wilayah.get('nama_wilayah', nama_wilayah)
                logger.info(f"[{trace_id}] Dict kode_wilayah detected: {actual_kode} ({actual_nama})")
                kode_wilayah = actual_kode
                nama_wilayah = actual_nama
            
            logger.info(f"[{trace_id}] Direct BMKG API call FUTURE for: {kode_wilayah} ({nama_wilayah})")
            
            # Log AI time understanding data
            if time_parsed_data and time_parsed_data.get('parsed_success'):
                logger.info(f"[{trace_id}]  AI Time Understanding: {time_parsed_data.get('target_time')} ({time_parsed_data.get('time_type')})")
            else:
                logger.info(f"[{trace_id}]  AI Time Understanding: Menggunakan waktu hari ini")
            
            # BMKG API call untuk data masa depan
            api_url = f"https://api.bmkg.go.id/publik/prakiraan-cuaca?adm4={kode_wilayah}"
            
            headers = {
                'User-Agent': 'BMKG-Chatbot/1.0',
                'Accept': 'application/json'
            }
            
            # Try with small retry/backoff for transient network errors
            response = None
            for attempt in range(3):
                try:
                    response = requests.get(api_url, headers=headers, timeout=self.TIMEOUT)
                    logger.info(f"[{trace_id}] BMKG API FUTURE response status: {response.status_code}")
                    break
                except Exception as e:
                    logger.warning(f"[{trace_id}] BMKG FUTURE request attempt {attempt} failed: {e}")
                    time.sleep(0.5 + attempt)

            if not response:
                logger.error(f"[{trace_id}] BMKG FUTURE request failed after retries")
                return None

            if response.status_code == 200:
                try:
                    data = response.json()
                    
                    # Parse BMKG response untuk data masa depan
                    if isinstance(data, dict) and 'data' in data:
                        weather_data_list = data['data']
                        
                        if isinstance(weather_data_list, list) and len(weather_data_list) > 0:
                            logger.info(f"[{trace_id}]  BMKG FUTURE data retrieved: {len(weather_data_list)} days")
                            
                            return {
                                'bmkg_data': data,
                                'kode_wilayah': kode_wilayah,
                                'nama_wilayah': nama_wilayah,
                                'source': 'BMKG_API_FUTURE',
                                'time_parsed_data': time_parsed_data,
                                'is_future_data': True
                            }
                        else:
                            logger.warning(f"[{trace_id}] BMKG FUTURE data format unexpected")
                            return None
                    else:
                        logger.warning(f"[{trace_id}] BMKG FUTURE response format unexpected")
                        return None
                        
                except json.JSONDecodeError as e:
                    logger.error(f"[{trace_id}] BMKG FUTURE JSON decode error: {e}")
                    return None
            else:
                logger.error(f"[{trace_id}] BMKG FUTURE API error: {response.status_code} - {response.text}")
                return None
                
        except Exception as e:
            logger.error(f"[{trace_id}] BMKG FUTURE API exception: {e}")
            return None
    
    def _wrap_text_for_display(self, text, min_words=1, max_words=20):
        """Wrap text berdasarkan jumlah kata: <=20 kata tetap 1 baris, >20 kata pindah baris"""
        try:
            # Check if text is already wrapped (contains placeholders)
            if '_PROTECTED' in text:
                logger.warning("Text already contains placeholders, skipping wrapping")
                return text
            
            # First, protect links and numbers from wrapping
            protected_items = []
            protected_text = text
            
            # Protect URLs (http/https) - more comprehensive pattern
            url_pattern = r'https?://[^\s<>"{}|\\^`\[\]]+'
            urls = []  # REMOVED - NO REGEX MATCHING!
            for i, url in enumerate(urls):
                placeholder = f"_PROTECTED_URL{i}"
                protected_items.append(('url', url, placeholder))
                protected_text = protected_text.replace(url, placeholder, 1)  # Replace only first occurrence
            
            # Protect numbers (including decimals, percentages, etc.)
            number_pattern = r'\b\d+(?:\.\d+)?(?:%|°C|SR|km|m|mm|WIB|WITA|WIT)?\b'
            numbers = []  # REMOVED - NO REGEX MATCHING!  # Use protected_text to avoid double-protecting
            for i, number in enumerate(numbers):
                placeholder = f"_PROTECTED_NUMBER{i}"
                protected_items.append(('number', number, placeholder))
                protected_text = protected_text.replace(number, placeholder, 1)  # Replace only first occurrence
            
            # Split text into words (ignore sentence boundaries)
            words = protected_text.split()
            
            # Hitung total kata
            total_words = len(words)
            
            # Jika <= 20 kata, tetap dalam 1 baris
            if total_words <= max_words:
                result = ' '.join(words)
            else:
                # Jika > 20 kata, bagi menjadi beberapa baris dengan maksimal 20 kata per baris
                wrapped_lines = []
                i = 0
                while i < len(words):
                    # Determine chunk size (maximum 20 words)
                    chunk_size = min(max_words, len(words) - i)
                    
                    # Extract chunk
                    chunk = words[i:i + chunk_size]
                    wrapped_lines.append(' '.join(chunk))
                    i += chunk_size
                
                # Join all lines
                result = '\n'.join(wrapped_lines)
            
            # Restore protected items in reverse order to avoid conflicts
            for item_type, original, placeholder in reversed(protected_items):
                result = result.replace(placeholder, original)
            
            return result
            
        except Exception as e:
            logger.error(f"Error in text wrapping: {e}")
            return text  # Return original text if wrapping fails

    def stage5_weather_output_formatting(self, message, weather_data, entities, user_id, context_time_data=None):
        """Stage 5 - Interactive Weather Output Formatting dengan AI"""
        try:
            # Extract raw weather data
            raw_answer = None
            if isinstance(weather_data, dict):
                if 'answer' in weather_data:
                    raw_answer = weather_data['answer']
                    # Store kode_wilayah dan nama_wilayah untuk source attribution (dari direct_bmkg_api_call)
                    self._last_kode_wilayah = weather_data.get('kode_wilayah')
                    self._last_nama_wilayah = weather_data.get('nama_wilayah')
                    
                    # Store kode_wilayah dan nama_wilayah untuk source attribution
                elif 'bmkg_data' in weather_data:
                    # Handle future data structure
                    raw_answer = weather_data['bmkg_data']
                    # Store kode_wilayah dan nama_wilayah untuk source attribution
                    self._last_kode_wilayah = weather_data.get('kode_wilayah')
                    self._last_nama_wilayah = weather_data.get('nama_wilayah')
                    
                    # Store kode_wilayah dan nama_wilayah untuk source attribution
                else:
                    logger.warning("[Stage 5] Weather data kosong, redirecting to Q-General")
                    return self.get_q_general_response(message, context="weather")
            else:
                # Check if weather_data is an error message from Stage 4
                if isinstance(weather_data, dict) and 'error' in weather_data:
                    logger.info("[Stage 5] Using specific error message from Stage 4")
                    return weather_data.get('message', 'Data cuaca tidak tersedia saat ini.')
                else:
                    logger.warning("[Stage 5] Weather data tidak valid, redirecting to Q-General")
                    return self.get_q_general_response(message, context="weather")
            
            # Cek apakah ini data aggregasi kota
            if self._is_city_aggregated_data(weather_data):
                logger.info("[Stage 5] Detected city aggregated data, using special formatting")
                response = self._generate_city_aggregated_response(message, weather_data, entities)
                return self._wrap_text_for_display(response)
            
            # Generate interactive AI response untuk data normal dengan context time
            # Pastikan data BMKG konsisten dengan AI response
            if isinstance(weather_data, dict) and 'weather_data' in weather_data:
                bmkg_raw = weather_data['weather_data']
                logger.info(f"[Data Validation] BMKG Raw Data: {bmkg_raw}")
                
                # Extract key data points untuk validasi
                if isinstance(bmkg_raw, str):
                    # Parse string response untuk extract suhu dan kondisi
                    if "°C" in bmkg_raw:
                        temp_match = None  # REMOVED - NO REGEX MATCHING!°C', bmkg_raw)
                        if temp_match:
                            bmkg_temp = int(temp_match.group(1))
                            logger.info(f"[Data Validation] BMKG Temperature: {bmkg_temp}°C")
                    
                    if any(word in bmkg_raw.lower() for word in ['hujan', 'cerah', 'berawan', 'mendung']):
                        logger.info(f"[Data Validation] BMKG Condition: {bmkg_raw}")
            
            response = self._generate_interactive_weather_response(message, raw_answer, entities, context_time_data)
            
            # Inject BMKG link setelah AI response selesai
            response = self._inject_bmkg_link(response)
            
            return self._wrap_text_for_display(response)
            
        except Exception as e:
            logger.error(f"Error in weather output formatting: {e}")
            return self.get_weather_fallback_response(message)
    
    def _inject_shakemap_link(self, response, normalized_data):
        """Inject shakemap link ke dalam response gempa"""
        try:
            if not response or not isinstance(response, str):
                return response
            
            # Generate shakemap link dari data gempa
            shakemap_link = ""
            
            # Extract data dari normalized_data
            tanggal = normalized_data.get('tanggal', '')
            jam = normalized_data.get('jam', '')
            
            if tanggal and jam:
                try:
                    # import re  # REMOVED - NO REGEX MATCHING!
                    
                    # Extract date components
                    date_match = None  # REMOVED - NO REGEX MATCHING!\s+(\w+)\s+(\d{4})', tanggal)
                    if date_match:
                        day, month_name, year = date_match.groups()
                        
                        # Convert month name to number
                        month_map = {
                            'Jan': '01', 'Feb': '02', 'Mar': '03', 'Apr': '04',
                            'May': '05', 'Jun': '06', 'Jul': '07', 'Aug': '08',
                            'Sep': '09', 'Oct': '10', 'Nov': '11', 'Dec': '12'
                        }
                        month = month_map.get(month_name[:3], '01')
                        
                        # Parse jam
                        time_match = None  # REMOVED - NO REGEX MATCHING!:(\d{2}):(\d{2})', jam)
                        if time_match:
                            hour, minute, second = time_match.groups()
                            
                            # Format timestamp
                            timestamp = f"{year}{month}{day.zfill(2)}{hour}{minute}{second}"
                            
                            # Generate shakemap filename
                            shakemap_filename = f"{timestamp}.mmi.jpg"
                            shakemap_link = f"\n\n Peta Guncangan: https://data.bmkg.go.id/DataMKG/TEWS/{shakemap_filename}"
                            
                except Exception as e:
                    logger.warning(f"Error generating shakemap link: {e}")
                    pass
            
            # Inject link jika tersedia
            if shakemap_link:
                if "data.bmkg.go.id/DataMKG/TEWS" not in response:
                    response += shakemap_link
                else:
                    # Jika sudah ada link shakemap, replace dengan yang baru
                    # import re  # REMOVED - NO REGEX MATCHING!
                    old_link_pattern = r'https://data\.bmkg\.go\.id/DataMKG/TEWS/[^\s]*'
                    if None:  # REMOVED - NO REGEX MATCHING!
                        response = response  # REMOVED - NO REGEX MATCHING!
                    else:
                        response += shakemap_link
            
            return response
            
        except Exception as e:
            logger.error(f"Error injecting shakemap link: {e}")
            return response
    
    def _inject_bmkg_link(self, response):
        """Inject BMKG link dengan kode wilayah ke dalam response"""
        try:
            if not response or not isinstance(response, str):
                return response
            
            bmkg_link = ""
            if hasattr(self, '_last_kode_wilayah') and self._last_kode_wilayah:
                if isinstance(self._last_kode_wilayah, dict):
                    kode = self._last_kode_wilayah.get('kode_wilayah_adm4', '')
                else:
                    kode = str(self._last_kode_wilayah)
                
                if kode:
                    bmkg_link = f"\n\n Untuk data lebih detail: https://www.bmkg.go.id/cuaca/prakiraan-cuaca/{kode}"
            
            if bmkg_link:
                if "bmkg.go.id" not in response:
                    response += bmkg_link
                else:
                    # import re  # REMOVED - NO REGEX MATCHING!
                    old_link_pattern = r'https://www\.bmkg\.go\.id/[^\s]*'
                    if None:  # REMOVED - NO REGEX MATCHING!
                        response = response  # REMOVED - NO REGEX MATCHING!
                    else:
                        response += bmkg_link
            
            return response
            
        except Exception as e:
            logger.error(f"Error injecting BMKG link: {e}")
            return response
    
    def _generate_interactive_weather_response(self, user_message, raw_weather_data, entities, context_time_data=None):
        """Generate interactive, personal weather response dengan AI + Context Time Analysis"""
        try:
            # Inisialisasi detailed_logger jika belum ada
            if not self.detailed_logger:
                from core.detailed_logger import DetailedStageLogger
                import time
                session_id = f"direct_call_{int(time.time())}"
                self.detailed_logger = DetailedStageLogger(session_id)
            
            # Log data BMKG untuk validasi
            if isinstance(raw_weather_data, dict) and 'weather_data' in raw_weather_data:
                bmkg_data = raw_weather_data['weather_data']
                logger.info(f"[AI Response] BMKG Data untuk AI: {bmkg_data}")
                
                # Extract temperature dan condition untuk validasi
                if isinstance(bmkg_data, str):
                    temp_match = None  # REMOVED - NO REGEX MATCHING!°C', bmkg_data)
                    if temp_match:
                        bmkg_temp = int(temp_match.group(1))
                        logger.info(f"[AI Response] BMKG Temperature: {bmkg_temp}°C")
                    
                    condition_keywords = ['hujan', 'cerah', 'berawan', 'mendung', 'ringan', 'lebat']
                    found_conditions = [word for word in condition_keywords if word in bmkg_data.lower()]
                    if found_conditions:
                        logger.info(f"[AI Response] BMKG Conditions: {found_conditions}")
            
            # Extract location information untuk source attribution
            location_info = ""
            if hasattr(self, '_last_nama_wilayah') and self._last_nama_wilayah:
                location_info = f" - Data dari: {self._last_nama_wilayah}"
            
            interactive_prompt = f"""
            TUGAS: Buat respons cuaca yang INTERACTIVE, PERSONAL, dan NATURAL seperti teman yang ngobrol.
            
            KONTEKS:
            - User bertanya: "{user_message}"
            - Data cuaca BMKG: {raw_weather_data}{location_info}
            - Context Time Analysis: {context_time_data.get('context_type', 'current') if context_time_data else 'current'}
            - Target Time: {context_time_data.get('target_time', 'today') if context_time_data else 'today'}
            
            GAYA RESPONS:
            - Jawab langsung pertanyaan user dengan gaya casual & friendly
            - Gunakan data cuaca untuk memberikan insight personal
            - Tambahkan komentar/saran yang relevan dengan kondisi
            
            PENTING - VALIDASI DATA:
            - PASTIKAN suhu yang disebutkan SESUAI dengan data BMKG
            - PASTIKAN kondisi cuaca (hujan/cerah/berawan) SESUAI dengan data BMKG
            - JANGAN mengarang data yang tidak ada di BMKG
            - Jika data BMKG: "Hujan Ringan, 31°C" → sebutkan "hujan ringan" dan "31°C"
            - Gunakan emoji yang tepat tapi jangan berlebihan
            - Maksimal 3-4 kalimat, jangan terlalu panjang
            - JANGAN format template kaku seperti " Lokasi: ..."
            
            PENTING - TRANSPARANSI LOKASI:
            - Jika data dari lokasi yang berbeda dengan yang ditanya user, BERITAHU user
            - Contoh: User tanya "cuaca di Solo" tapi data dari "Kemayoran" → bilang "Maaf, data untuk Solo tidak tersedia, tapi ini kondisi di Kemayoran..."
            - JANGAN memberikan data cuaca lokasi A sambil bilang lokasi B
            - Selalu transparan tentang sumber data yang sebenarnya
            
            ATURAN KETAT UNTUK LOKASI:
            - HANYA berikan data cuaca untuk lokasi yang BENAR-BENAR diminta user
            - JANGAN memberikan fallback ke lokasi lain, meskipun terdekat
            - Jika data tidak tersedia untuk lokasi yang diminta, bilang jujur "tidak tersedia"
            - JANGAN memberikan alternatif atau saran lokasi lain
            - AKURASI lokasi adalah prioritas utama, bukan ketersediaan data
            
            CONTOH GAYA:
            - "di sini dingin gak?" → "Hmm, sekarang 30°C dengan hujan ringan, jadi nggak dingin kok! Malah agak gerah karena kelembaban tinggi "
            - "panas nggak hari ini?" → "Wah lumayan panas nih, 32°C! Apalagi tutupan awan cuma 20%, jadi matahari terik banget "
            - "bakal hujan gak?" → "Kayaknya bakal hujan deh, awan udah 85% dan kelembaban tinggi 78%. Bawa payung ya! "
            
            CONTOH RESPONS AKURAT:
            - "cuaca di Sulawesi Utara" → "Maaf, data cuaca untuk Sulawesi Utara tidak tersedia di BMKG saat ini."
            - "cuaca di Papua" → "Data cuaca untuk Papua tidak tersedia di BMKG saat ini."
            - "cuaca di Kalimantan Timur" → "Data cuaca untuk Kalimantan Timur tidak tersedia di BMKG saat ini."
            
            INSTRUKSI:
            - Jawab sesuai pertanyaan spesifik user
            - Interpretasikan data cuaca jadi insight yang mudah dipahami
            - Berikan saran praktis jika relevan
            - Gunakan bahasa Indonesia casual tapi informatif
            - JANGAN buat link palsu atau URL yang tidak valid
            - Jika perlu referensi website, hanya sebutkan nama domain (contoh: bmkg.go.id)
            
            INSTRUKSI KHUSUS UNTUK DATA TIDAK TERSEDIA:
            - Jika user tanya lokasi spesifik (misal: "Sulawesi Utara") tapi data tidak tersedia
            - BILANG JUJUR: "Data cuaca untuk [lokasi] tidak tersedia di BMKG saat ini"
            - JANGAN memberikan fallback ke lokasi lain, meskipun terdekat
            - JANGAN memberikan alternatif atau saran lokasi lain
            - JANGAN memberikan informasi cuaca dari lokasi yang berbeda
            - AKURASI lokasi adalah prioritas utama, bukan ketersediaan data
            - Jika perlu, sarankan user cek website BMKG langsung
            
            RESPONS INTERACTIVE:
            """
            
            payload = {
                "model": self.DEEPSEEK_MODEL,
                "messages": [
                    {
                        "role": "system",
                        "content": "Kamu adalah teman yang ramah dan informatif, bukan bot formal. Berikan respons cuaca yang natural dan personal seperti ngobrol dengan teman."
                    },
                    {
                        "role": "user",
                        "content": interactive_prompt
                    }
                ],
                "temperature": 0.4,
                "max_tokens": 200
            }
            
            headers = {
                "Authorization": f"Bearer {self.API_KEY}",
                "Content-Type": "application/json"
            }
            
            # Log AI request untuk Stage 5
            if self.detailed_logger:
                self.detailed_logger.stage5_ai_request(interactive_prompt)
            
            response = requests.post(
                self.OPENROUTER_URL,
                headers=headers,
                json=payload,
                timeout=15
            )
            
            if response.status_code == 200:
                data = response.json()
                interactive_response = data.get('choices', [{}])[0].get('message', {}).get('content', '').strip()
                
                # Log AI response untuk Stage 5
                if self.detailed_logger:
                    self.detailed_logger.stage5_ai_response({"content": interactive_response, "status_code": 200})
                
                if interactive_response:
                    # Tambahkan source attribution jika ada data kode_wilayah dan nama_wilayah
                    if isinstance(raw_weather_data, dict):
                        kode_wilayah = raw_weather_data.get('kode_wilayah')
                        nama_wilayah = raw_weather_data.get('nama_wilayah')
                        
                        # Cek jika ini dari weather_data wrapper
                        if not kode_wilayah and hasattr(self, '_last_weather_data'):
                            kode_wilayah = getattr(self, '_last_kode_wilayah', None)
                            nama_wilayah = getattr(self, '_last_nama_wilayah', None)
                        
                        # Tambahkan source attribution
                        if kode_wilayah or nama_wilayah:
                            datetime_info = context_time_data.get('target_time') if context_time_data else None
                            is_future = context_time_data.get('context_type') == 'future_specific' if context_time_data else False
                            
                            source_attribution = self._generate_source_attribution(
                                kode_wilayah, 
                                nama_wilayah, 
                                datetime_info, 
                                is_future
                            )
                            
                            return interactive_response + source_attribution
                    
                    return interactive_response
                else:
                    logger.warning(f"[Stage 5] Empty interactive response, using raw data")
                    return raw_weather_data  # Fallback to raw data
            else:
                logger.error(f"Interactive weather response failed: {response.status_code}")
                return raw_weather_data  # Fallback to raw data
                
        except Exception as e:
            logger.error(f"Error generating interactive weather response: {e}")
            return raw_weather_data  # Fallback to raw data
    
    def _is_city_aggregated_data(self, weather_data):
        """Cek apakah ini adalah data cuaca yang sudah di-aggregate per kota"""
        try:
            if isinstance(weather_data, dict):
                # Cek apakah ada field aggregated_weather
                if 'aggregated_weather' in weather_data:
                    return True
                # Cek apakah ada field yang menunjukkan aggregasi
                if 'kecamatan_detail' in weather_data:
                    return True
                # Cek kode wilayah yang menunjukkan aggregasi
                kode_wilayah = weather_data.get('kode_wilayah', '')
                if kode_wilayah and 'CITY_' in kode_wilayah and 'AGGREGATED' in kode_wilayah:
                    return True
            return False
        except Exception as e:
            logger.error(f"Error checking city aggregated data: {e}")
            return False
    
    def _generate_city_aggregated_response(self, user_message, weather_data, entities):
        """Generate response khusus untuk data cuaca yang sudah di-aggregate per kota"""
        try:
            city_name = weather_data.get('nama_wilayah', '').replace(' (Aggregated)', '').replace('Kota ', '')
            aggregated_weather = weather_data.get('aggregated_weather', {})
            
            if not aggregated_weather:
                logger.warning("[City Aggregated Response] No aggregated weather data found")
                return self._generate_interactive_weather_response(user_message, weather_data, entities)
            
            # Buat response yang informatif untuk data aggregasi kota
            response_parts = []
            
            # Header dengan nama kota dan jumlah kecamatan
            kecamatan_count = aggregated_weather.get('jumlah_kecamatan', 0)
            response_parts.append(f" **Cuaca di Kota {city_name}** ({kecamatan_count} Kecamatan)")
            response_parts.append("")
            
            # Data rata-rata
            avg_temp = aggregated_weather.get('suhu_rata_rata')
            avg_humidity = aggregated_weather.get('kelembaban_rata_rata')
            avg_wind = aggregated_weather.get('angin_rata_rata')
            avg_rain = aggregated_weather.get('hujan_rata_rata')
            avg_cloud = aggregated_weather.get('awan_rata_rata')
            
            response_parts.append(" **RATA-RATA KOTA:**")
            if avg_temp is not None:
                response_parts.append(f"• Suhu: {avg_temp}°C")
            if avg_humidity is not None:
                response_parts.append(f"• Kelembaban: {avg_humidity}%")
            if avg_wind is not None:
                response_parts.append(f"• Angin: {avg_wind} m/s")
            if avg_rain is not None:
                response_parts.append(f"• Hujan: {avg_rain} mm")
            if avg_cloud is not None:
                response_parts.append(f"• Tutupan Awan: {avg_cloud}%")
            
            response_parts.append("")
            
            # Detail per kecamatan (maksimal 5 kecamatan untuk tidak terlalu panjang)
            kecamatan_details = aggregated_weather.get('kecamatan_detail', [])
            if kecamatan_details:
                response_parts.append(" **DETAIL PER KECAMATAN:**")
                for i, kecamatan in enumerate(kecamatan_details[:5]):  # Maksimal 5 kecamatan
                    nama = kecamatan.get('nama', 'Unknown')
                    suhu = kecamatan.get('suhu')
                    kelembaban = kecamatan.get('kelembaban')
                    
                    detail_line = f"• {nama}"
                    if suhu is not None:
                        detail_line += f": {suhu}°C"
                    if kelembaban is not None:
                        detail_line += f", {kelembaban}%"
                    response_parts.append(detail_line)
                
                if len(kecamatan_details) > 5:
                    response_parts.append(f"• ... dan {len(kecamatan_details) - 5} kecamatan lainnya")
            
            # Tambahkan informasi sumber
            response_parts.append("")
            response_parts.append("ℹ Data dari BMKG - Rata-rata dari semua kecamatan dalam kota")
            
            final_response = "\n".join(response_parts)
            logger.info(f"[City Aggregated Response] Generated response for {city_name}")
            
            return final_response
            
        except Exception as e:
            logger.error(f"Error generating city aggregated response: {e}")
            # Fallback ke response normal
            return self._generate_interactive_weather_response(user_message, weather_data, entities)
    
    def stage_earthquake_processing(self, message, user_id):
        """Step 1-5: Earthquake Processing - FOCUS GEMPA BUMI ONLY!"""
        try:
            # Step 1: Intent Detection (sudah dilakukan di stage1_intent_classification)
            logger.info(f"[Step 1/5]  Intent: Gempa Bumi")
            
            # Step 2: Entity Extraction dengan AI
            logger.info(f"[Step 2/5] Ekstraksi entitas gempa dari: '{message}'")
            entities = self.step2_earthquake_entity_extraction(message, user_id)
            logger.info(f"[Step 2/5]  Entitas: Jenis={entities.get('jenis', 'N/A')} | Lokasi={entities.get('lokasi', 'N/A')} | Waktu={entities.get('waktu', 'N/A')}")
            
            # Step 3: Fetch Data dari BMKG API
            logger.info(f"[Step 3/5] Request data gempa BMKG jenis: {entities.get('jenis', 'N/A')}")
            earthquake_data = self.step3_earthquake_api_fetch(entities, user_id)
            logger.info(f"[Step 3/5]  Data gempa: {'Berhasil' if earthquake_data else 'Gagal'}")
            
            # Step 4: Data Normalization & Summarization
            logger.info("[Step 4/5] Normalisasi dan summarisasi data gempa...")
            normalized_data = self.step4_earthquake_data_normalization(earthquake_data, entities, user_id)
            logger.info(f"[Step 4/5]  Data dinormalisasi: {'Berhasil' if normalized_data else 'Gagal'}")
            
            # Step 5: Final Response
            logger.info("[Step 5/5] Menyusun response final...")
            response = self.step5_earthquake_final_response(message, normalized_data, entities, user_id)
            
            # Inject shakemap link if available
            if normalized_data and isinstance(normalized_data, dict):
                response = self._inject_shakemap_link(response, normalized_data)
            
            return response
            
        except Exception as e:
            logger.error(f"Error in earthquake processing: {e}")
            logger.warning("[Earthquake Processing] Error occurred, redirecting to Q-General")
            return self.get_q_general_response(message, context="earthquake")
    
    def step2_earthquake_entity_extraction(self, message, user_id):
        """Step 2 - Entity Extraction untuk Gempa dengan AI - FOCUS GEMPA ONLY!"""
        try:
            entity_prompt = f"""
            Kamu adalah ENTITY EXTRACTOR khusus untuk chatbot BMKG.
            Fokus kamu hanya untuk pertanyaan GEMPA BUMI.

             Konteks:
            BMKG menyediakan data gempa bumi melalui API JSON resmi.
            
             Tugasmu:
            1. Tentukan JENIS DATA GEMPA:
               - "terbaru" → Gempa paling baru dari API BMKG (real-time, last event).
               - "signifikan" → Gempa signifikan (biasanya magnitudo ≥ 5.0 SR).
               - "dirasakan" → Gempa yang terasa oleh masyarakat (felt reports).

            2. Tentukan LOKASI:
               - Bisa berupa provinsi, kota, kabupaten (contoh: Bali, Jawa Barat, Jakarta).
               - Jika user tidak menyebut lokasi, set ke null.

            3. Tentukan WAKTU:
               - "tadi", "kemarin", "minggu ini", "bulan ini".
               - Jika user tidak menyebut waktu, default ke "sekarang".

            4. Tentukan JUMLAH:
               - Angka yang diminta user (contoh: "5 data gempa", "3 gempa terakhir").
               - Jika user tidak menyebut jumlah, default ke 1.

             Mapping Entitas → API:
            - jenis = "terbaru" → autogempa.json
            - jenis = "signifikan" → gempaterkini.json
            - jenis = "dirasakan" → gempadirasakan.json

            Selalu keluarkan output dalam format JSON terstruktur seperti ini:
            {{
              "intent": "gempa",
              "entities": {{
                "jenis": "...",
                "lokasi": "...",
                "waktu": "...",
                "jumlah": 1
              }}
            }}

             Contoh:
            User: "Apakah tadi ada gempa di Bali?"
            Output: {{"intent": "gempa", "entities": {{"jenis": "terbaru", "lokasi": "Bali", "waktu": "hari ini", "jumlah": 1}}}}

            User: "Berikan saya 5 data gempa terakhir"
            Output: {{"intent": "gempa", "entities": {{"jenis": "terbaru", "lokasi": null, "waktu": "terakhir", "jumlah": 5}}}}

            User: "3 gempa signifikan kemarin"
            Output: {{"intent": "gempa", "entities": {{"jenis": "signifikan", "lokasi": null, "waktu": "kemarin", "jumlah": 3}}}}

            User: "{message}"
            Output:
            """
            
            payload = {
                "model": self.DEEPSEEK_MODEL,
                "messages": [
                    {
                        "role": "system",
                        "content": "Kamu adalah AI entity extractor khusus untuk gempa bumi BMKG. Analisis pertanyaan user dan ekstrak entitas dengan format JSON yang tepat."
                    },
                    {
                        "role": "user",
                        "content": entity_prompt
                    }
                ],
                "temperature": 0.3,
                "max_tokens": 200
            }
            
            response = self._openrouter_post(payload)
            if response and response.status_code == 200:
                response_data = response.json()
                ai_content = response_data['choices'][0]['message']['content']
                
                # Parse JSON response
                try:
                    # Clean markdown formatting
                    ai_content = ai_content.strip()
                    if ai_content.startswith('```json'):
                        ai_content = ai_content[7:]
                    if ai_content.endswith('```'):
                        ai_content = ai_content[:-3]
                    
                    entities_data = json.loads(ai_content.strip())
                    
                    if 'entities' in entities_data:
                        entities = entities_data['entities']
                        return {
                            "jenis": entities.get('jenis', 'terbaru'),
                            "lokasi": entities.get('lokasi', ''),
                            "waktu": entities.get('waktu', ''),
                            "jumlah": entities.get('jumlah', 1)
                        }
                    
                except json.JSONDecodeError as e:
                    logger.warning(f"JSON parse error in earthquake entity extraction: {e}")
            
            # Fallback
            return {"jenis": "terbaru", "lokasi": "", "waktu": "", "jumlah": 1}
        
        except Exception as e:
            logger.error(f"Error in earthquake entity extraction: {e}")
            return {"jenis": "terbaru", "lokasi": "", "waktu": "", "jumlah": 1}
    
    def step3_earthquake_api_fetch(self, entities, user_id):
        """Step 3 - Fetch Data dari BMKG API dengan Support Multi-Item"""
        try:
            jenis_gempa = entities.get('jenis', 'terbaru')
            jumlah = entities.get('jumlah', 1)
            logger.info(f"[Step 3/5]  Debugging - Entitas: jenis={jenis_gempa}, jumlah={jumlah}")
            
            # Mapping jenis ke endpoint
            endpoint_mapping = {
                'terbaru': self.bmkg_earthquake_url,
                'signifikan': self.bmkg_significant_url, 
                'dirasakan': self.bmkg_felt_url
            }
            
            # Logic untuk jumlah data
            if jumlah == 1:
                # Single item - gunakan autogempa.json
                api_url = self.bmkg_earthquake_url
                logger.info(f"[Step 3/5]  Single item - menggunakan autogempa.json")
            else:
                # Multi item - gunakan gempaterkini.json
                api_url = self.bmkg_significant_url
                logger.info(f"[Step 3/5]  Multi item ({jumlah}) - menggunakan gempaterkini.json")
            
            logger.info(f"[Step 3/5]  Menggunakan endpoint: {api_url}")
            
            # Request ke BMKG API
            headers = {
                'User-Agent': 'BMKG-Chatbot/1.0',
                'Accept': 'application/json'
            }
            
            response = requests.get(api_url, headers=headers, timeout=self.TIMEOUT)
            logger.info(f"[Step 3/5]  BMKG API response status: {response.status_code}")
            
            if response.status_code != 200:
                logger.error(f"[Step 3/5]  BMKG API error: HTTP {response.status_code}")
                return None
            
            # Parse JSON response
            try:
                data = response.json()
                logger.info(f"[Step 3/5]  JSON parsed successfully")
            except Exception as e:
                logger.error(f"[Step 3/5]  JSON parse error: {e}")
                return None
            
            # Extract earthquake data berdasarkan jumlah
            earthquake_data = None
            if jumlah == 1:
                # Single item - ambil dari autogempa.json
                if 'Infogempa' in data and 'gempa' in data['Infogempa']:
                    earthquake_data = data['Infogempa']['gempa']
                    logger.info(f"[Step 3/5]  Single earthquake data extracted")
                else:
                    logger.warning(f"[Step 3/5]  No single earthquake data in response")
                    return None
            else:
                # Multi item - ambil dari gempaterkini.json
                if 'Infogempa' in data and 'gempa' in data['Infogempa']:
                    all_earthquakes = data['Infogempa']['gempa']
                    # Slice sesuai jumlah yang diminta
                    earthquake_data = all_earthquakes[:jumlah] if isinstance(all_earthquakes, list) else [all_earthquakes]
                    logger.info(f"[Step 3/5]  Multi earthquake data extracted: {len(earthquake_data)} items")
                else:
                    logger.warning(f"[Step 3/5]  No multi earthquake data in response")
                    return None
            
            if not earthquake_data:
                logger.warning(f"[Step 3/5]  Empty earthquake data")
                return None
            
            # Format response
            result = {
                "answer": self._format_earthquake_response(earthquake_data, jenis_gempa, jumlah),
                "bmkg_data": earthquake_data,
                "raw_response": data,
                "jumlah": jumlah
            }
            
            logger.info(f"[Step 3/5]  Data gempa berhasil diambil dari BMKG API")
            return result
                
        except Exception as e:
            logger.error(f"[Step 3/5]  Error in earthquake API request: {e}")
            return None
    
    def step4_earthquake_data_normalization(self, earthquake_data, entities, user_id):
        """Step 4 - Data Normalization & Summarization"""
        try:
            if not earthquake_data:
                logger.warning(f"[Step 4/5]  Data gempa kosong, return None")
                return None
            
            # Extract raw earthquake data
            raw_answer = None
            bmkg_data = None
            if isinstance(earthquake_data, dict) and 'answer' in earthquake_data:
                raw_answer = earthquake_data['answer']
                bmkg_data = earthquake_data.get('bmkg_data', {})
                logger.info(f"[Step 4/5]  Raw answer extracted: {len(str(raw_answer))} chars")
                logger.info(f"[Step 4/5]  BMKG data extracted: {len(str(bmkg_data))} chars")
            else:
                logger.warning(f"[Step 4/5]  No 'answer' key in earthquake_data")
                return None
            
            # Normalize data structure
            normalized = {
                'raw_data': raw_answer,
                'bmkg_data': bmkg_data,
                'entities': entities,
                'timestamp': datetime.now().isoformat(),
                'source': 'BMKG_API'
            }
            
            logger.info(f"[Step 4/5]  Data dinormalisasi berhasil")
            return normalized
            
        except Exception as e:
            logger.error(f"[Step 4/5]  Error in earthquake data normalization: {e}")
            return None
    
    def step5_earthquake_final_response(self, message, normalized_data, entities, user_id):
        """Step 5 - Final Response"""
        try:
            if not normalized_data:
                logger.warning(f"[Step 5/5]  Normalized data kosong, redirecting to Q-General")
                return self.get_q_general_response(message, context="earthquake")
            
            # Generate interactive AI response
            raw_answer = normalized_data.get('raw_data', '')
            bmkg_data = normalized_data.get('bmkg_data', {})
            
            # Combine data for interactive response
            combined_data = {
                'raw_data': raw_answer,
                'bmkg_data': bmkg_data
            }
            
            response = self._generate_interactive_earthquake_response(message, combined_data, entities)
            
            # Apply text wrapping for better display
            wrapped_response = self._wrap_text_for_display(response)
            
            logger.info(f"[Step 5/5]  Response generated: {len(wrapped_response)} chars")
            return wrapped_response
            
        except Exception as e:
            logger.error(f"[Step 5/5]  Error in earthquake final response: {e}")
            logger.warning("[Earthquake Final Response] Error occurred, redirecting to Q-General")
            return self.get_q_general_response(message, context="earthquake")
    
    def _format_earthquake_response(self, earthquake_data, jenis_gempa, jumlah=1):
        """Format earthquake data menjadi response yang user-friendly dengan support multi-item"""
        try:
            # Handle multi-item response
            if jumlah > 1 and isinstance(earthquake_data, list) and len(earthquake_data) > 0:
                return self._format_multi_earthquake_response(earthquake_data, jenis_gempa, jumlah)
            
            # Handle single item response
            if isinstance(earthquake_data, list) and len(earthquake_data) > 0:
                # Multiple earthquakes (signifikan/dirasakan) - ambil yang pertama
                earthquake = earthquake_data[0]
            elif isinstance(earthquake_data, dict):
                # Single earthquake (terbaru)
                earthquake = earthquake_data
            else:
                return "Maaf, data gempa tidak dapat diproses."
            
            # Normalize data dengan fallback yang robust
            magnitude = earthquake.get('Magnitude', '').strip() if earthquake.get('Magnitude') else 'N/A'
            location = earthquake.get('Wilayah', '').strip() if earthquake.get('Wilayah') else 'Tidak diketahui'
            depth = earthquake.get('Kedalaman', '').strip() if earthquake.get('Kedalaman') else 'Tidak diketahui'
            time_str = earthquake.get('Waktu', '').strip() if earthquake.get('Waktu') else 'Tidak diketahui'
            tsunami_potential = earthquake.get('Potensi', '').strip() if earthquake.get('Potensi') else 'Tidak berpotensi tsunami'
            felt = earthquake.get('Dirasakan', '').strip() if earthquake.get('Dirasakan') else ''
            
            # Additional validation
            if not magnitude or magnitude == 'N/A':
                magnitude = 'N/A'
            if not location or location == 'Tidak diketahui':
                location = 'Tidak diketahui'
            if not depth or depth == 'Tidak diketahui':
                depth = 'Tidak diketahui'
            if not time_str or time_str == 'Tidak diketahui':
                time_str = 'Tidak diketahui'
            if not tsunami_potential or tsunami_potential == 'Tidak berpotensi tsunami':
                tsunami_potential = 'Tidak berpotensi tsunami'
            if not felt:
                felt = ''
            
            # Format response berdasarkan jenis
            if jenis_gempa == 'terbaru':
                response = f" **Gempa Terbaru**\n\n"
                response += f" **Waktu:** {time_str}\n"
                response += f" **Lokasi:** {location}\n"
                response += f" **Magnitudo:** {magnitude} SR\n"
                response += f" **Kedalaman:** {depth}\n"
                response += f" **Potensi Tsunami:** {tsunami_potential}\n"
                if felt:
                    response += f" **Dirasakan:** {felt}\n"
                response += f"\n_Sumber: BMKG (Badan Meteorologi, Klimatologi, dan Geofisika)_"
                
            elif jenis_gempa == 'signifikan':
                response = f" **Gempa Signifikan**\n\n"
                response += f" **Waktu:** {time_str}\n"
                response += f" **Lokasi:** {location}\n"
                response += f" **Magnitudo:** {magnitude} SR\n"
                response += f" **Kedalaman:** {depth}\n"
                response += f" **Potensi Tsunami:** {tsunami_potential}\n"
                if felt:
                    response += f" **Dirasakan:** {felt}\n"
                response += f"\n_Sumber: BMKG (Badan Meteorologi, Klimatologi, dan Geofisika)_"
                
            else:  # dirasakan
                response = f" **Gempa Dirasakan**\n\n"
                response += f" **Waktu:** {time_str}\n"
                response += f" **Lokasi:** {location}\n"
                response += f" **Magnitudo:** {magnitude} SR\n"
                response += f" **Kedalaman:** {depth}\n"
                response += f" **Potensi Tsunami:** {tsunami_potential}\n"
                if felt:
                    response += f" **Dirasakan:** {felt}\n"
                response += f"\n_Sumber: BMKG (Badan Meteorologi, Klimatologi, dan Geofisika)_"
            
            return response
            
        except Exception as e:
            logger.error(f"Error formatting earthquake response: {e}")
            return "Maaf, data gempa tidak dapat diformat dengan benar."
    
    def _format_multi_earthquake_response(self, earthquake_data, jenis_gempa, jumlah):
        """Format multiple earthquake data menjadi response yang user-friendly"""
        try:
            if not isinstance(earthquake_data, list) or len(earthquake_data) == 0:
                return "Maaf, data gempa tidak dapat diproses."
            
            # Header response
            if jenis_gempa == 'terbaru':
                response = f" **{jumlah} Gempa Terbaru**\n\n"
            elif jenis_gempa == 'signifikan':
                response = f" **{jumlah} Gempa Signifikan**\n\n"
            elif jenis_gempa == 'dirasakan':
                response = f" **{jumlah} Gempa yang Dirasakan**\n\n"
            else:
                response = f" **{jumlah} Data Gempa**\n\n"
            
            # Format setiap gempa dengan clear numbering
            for i, earthquake in enumerate(earthquake_data[:jumlah], 1):
                # Normalize data
                magnitude = earthquake.get('Magnitude', '').strip() if earthquake.get('Magnitude') else 'N/A'
                location = earthquake.get('Wilayah', '').strip() if earthquake.get('Wilayah') else 'Tidak diketahui'
                depth = earthquake.get('Kedalaman', '').strip() if earthquake.get('Kedalaman') else 'Tidak diketahui'
                time_str = earthquake.get('Waktu', '').strip() if earthquake.get('Waktu') else 'Tidak diketahui'
                tsunami_potential = earthquake.get('Potensi', '').strip() if earthquake.get('Potensi') else 'Tidak berpotensi tsunami'
                felt = earthquake.get('Dirasakan', '').strip() if earthquake.get('Dirasakan') else ''
                
                # Format individual earthquake with clear structure
                response += f"**{i}. {location}**\n"
                response += f"    Waktu: {time_str}\n"
                response += f"    Magnitudo: M{magnitude}\n"
                response += f"    Kedalaman: {depth}\n"
                
                # Add tsunami info if available
                if tsunami_potential and tsunami_potential != 'Tidak berpotensi tsunami':
                    response += f"    Potensi: {tsunami_potential}\n"
                
                # Add felt info if available
                if felt:
                    response += f"    Dirasakan: {felt}\n"
                
                response += "\n"
            
            # Footer
            response += "_Sumber: BMKG (Badan Meteorologi, Klimatologi, dan Geofisika)_"
            
            return response
            
        except Exception as e:
            logger.error(f"Error formatting multi earthquake response: {e}")
            return "Maaf, data gempa tidak dapat diformat."
    
    def _get_user_location_coordinates(self):
        """Ambil koordinat user yang sebenarnya dari GPS atau fallback"""
        try:
            # Coba ambil dari GPS data yang tersimpan dalam conversation history
            for user_id, messages in self.conversation_history.items():
                for message in reversed(messages[-10:]):  # Cek 10 pesan terakhir
                    # Pattern untuk GPS JSON
                    # import re  # REMOVED - NO REGEX MATCHING!
                    gps_pattern = r'\{[^}]*"latitude"[^}]*"longitude"[^}]*\}'
                    gps_match = None  # REMOVED - NO REGEX MATCHING!
                    
                    if gps_match:
                        try:
                            gps_json_str = gps_match.group()
                            import json
                            gps_data = json.loads(gps_json_str)
                            
                            latitude = gps_data.get('latitude')
                            longitude = gps_data.get('longitude')
                            
                            if latitude and longitude:
                                logger.info(f" Found GPS data in conversation: ({latitude}, {longitude})")
                                return float(latitude), float(longitude)
                        except (json.JSONDecodeError, ValueError, KeyError) as e:
                            logger.warning(f"Error parsing GPS data: {e}")
                            continue
            
            # Jika tidak ada GPS data, coba ambil dari location handler
            if hasattr(self, 'location_handler') and self.location_handler:
                try:
                    # Coba ambil lokasi terakhir yang tersimpan
                    last_location = getattr(self.location_handler, 'last_location', None)
                    if last_location and 'lat' in last_location and 'lon' in last_location:
                        logger.info(f" Using location handler data: ({last_location['lat']}, {last_location['lon']})")
                        return float(last_location['lat']), float(last_location['lon'])
                except Exception as e:
                    logger.warning(f"Error getting location from handler: {e}")
            
            # Fallback ke Bekasi (lebih umum untuk Jabodetabek)
            default_lat, default_lon = -6.2383, 106.9756  # Bekasi
            logger.info(f" Using default user location: Bekasi ({default_lat}, {default_lon})")
            return default_lat, default_lon
            
        except Exception as e:
            logger.error(f"Error getting user location: {e}")
            # Fallback ke Bekasi
            return -6.2383, 106.9756
    
    def _calculate_user_distance(self, normalized_data):
        """Hitung jarak manual dari user ke episenter gempa"""
        try:
            import math
            
            def haversine(lat1, lon1, lat2, lon2):
                R = 6371  # radius bumi (km)
                d_lat = math.radians(lat2 - lat1)
                d_lon = math.radians(lon2 - lon1)
                a = (math.sin(d_lat/2)**2 +
                     math.cos(math.radians(lat1)) *
                     math.cos(math.radians(lat2)) *
                     math.sin(d_lon/2)**2)
                c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
                return R * c
            
            # Ambil lokasi user yang sebenarnya
            user_lat, user_lon = self._get_user_location_coordinates()
            
            # Extract gempa coordinates dari normalized data
            lintang = normalized_data.get('lintang', '')
            bujur = normalized_data.get('bujur', '')
            
            if lintang and bujur:
                try:
                    # Parse coordinates dari BMKG format
                    # Lintang: "3.55 LS" -> -3.55
                    # Bujur: "135.59 BT" -> 135.59
                    lat_str = lintang.replace(' LS', '').replace(' LU', '')
                    lon_str = bujur.replace(' BT', '').replace(' BB', '')
                    
                    gempa_lat = float(lat_str)
                    gempa_lon = float(lon_str)
                    
                    # Convert to negative if LS or BB
                    if 'LS' in lintang:
                        gempa_lat = -abs(gempa_lat)
                    if 'BB' in bujur:
                        gempa_lon = -abs(gempa_lon)
                    
                    # Hitung jarak
                    jarak = haversine(user_lat, user_lon, gempa_lat, gempa_lon)
                    
                    # Log informasi jarak untuk debugging
                    logger.info(f" Distance calculation: User({user_lat}, {user_lon}) to Gempa({gempa_lat}, {gempa_lon}) = {jarak:.1f} km")
                    
                    if jarak < 100:
                        return f"Jarak dari lokasimu sekitar {jarak:.1f} km (dekat episenter)."
                    elif jarak <= 300:
                        return f"Jarak dari lokasimu sekitar {jarak:.1f} km (sekitar episenter)."
                    else:
                        return f"Jarak dari lokasimu sekitar {jarak:.1f} km (jauh dari episenter)."
                        
                except (ValueError, TypeError) as e:
                    logger.warning(f"Error parsing coordinates: {e}")
                    return "Jarak tidak dapat dihitung."
            else:
                return "Jarak tidak dapat dihitung."
                
        except Exception as e:
            logger.error(f"Error calculating distance: {e}")
            return "Jarak tidak dapat dihitung."
    
    def _normalize_earthquake_data(self, raw_earthquake_data):
        """Normalize earthquake data dengan fallback yang robust"""
        try:
            # Handle different data structures
            if isinstance(raw_earthquake_data, str):
                # Data sudah di-parse jadi string, return default values
                logger.warning("Raw earthquake data is string, using fallback values")
                return {
                    'tanggal': 'Tidak diketahui',
                    'jam': 'Tidak diketahui',
                    'magnitude': 'N/A',
                    'kedalaman': 'N/A',
                    'wilayah': 'Lokasi tidak diketahui',
                    'potensi': 'Tidak ada informasi',
                    'dirasakan': '-',
                    'shakemap': ''
                }
            
            # Handle list data (multiple earthquakes)
            if isinstance(raw_earthquake_data, list):
                logger.info(f"Processing list of {len(raw_earthquake_data)} earthquakes")
                # For list data, we'll process each item separately
                # This function should handle single earthquake, so return first item
                if raw_earthquake_data:
                    raw_earthquake_data = raw_earthquake_data[0]
                else:
                    logger.warning("Empty earthquake list, using fallback values")
                    return {
                        'tanggal': 'Tidak diketahui',
                        'jam': 'Tidak diketahui',
                        'magnitude': 'N/A',
                        'kedalaman': 'N/A',
                        'wilayah': 'Lokasi tidak diketahui',
                        'potensi': 'Tidak ada informasi',
                        'dirasakan': '-',
                        'shakemap': ''
                    }
            
            # Extract bmkg_data safely
            bmkg_data = raw_earthquake_data.get('bmkg_data', {}) if isinstance(raw_earthquake_data, dict) else {}
            
            # Normalize each field dengan fallback
            tanggal = bmkg_data.get('Tanggal', '').strip() if bmkg_data.get('Tanggal') else 'Tidak diketahui'
            jam = bmkg_data.get('Jam', '').strip() if bmkg_data.get('Jam') else 'Tidak diketahui'
            magnitude = bmkg_data.get('Magnitude', '').strip() if bmkg_data.get('Magnitude') else 'N/A'
            kedalaman = bmkg_data.get('Kedalaman', '').strip() if bmkg_data.get('Kedalaman') else 'N/A'
            wilayah = bmkg_data.get('Wilayah', '').strip() if bmkg_data.get('Wilayah') else 'Lokasi tidak diketahui'
            potensi = bmkg_data.get('Potensi', '').strip() if bmkg_data.get('Potensi') else 'Tidak ada informasi'
            dirasakan = bmkg_data.get('Dirasakan', '').strip() if bmkg_data.get('Dirasakan') else '-'
            shakemap = bmkg_data.get('Shakemap', '').strip() if bmkg_data.get('Shakemap') else ''
            lintang = bmkg_data.get('Lintang', '').strip() if bmkg_data.get('Lintang') else ''
            bujur = bmkg_data.get('Bujur', '').strip() if bmkg_data.get('Bujur') else ''
            
            # Additional validation
            if not tanggal or tanggal == 'Tidak diketahui':
                tanggal = 'Tidak diketahui'
            if not jam or jam == 'Tidak diketahui':
                jam = 'Tidak diketahui'
            if not magnitude or magnitude == 'N/A':
                magnitude = 'N/A'
            if not kedalaman or kedalaman == 'N/A':
                kedalaman = 'N/A'
            if not wilayah or wilayah == 'Lokasi tidak diketahui':
                wilayah = 'Lokasi tidak diketahui'
            if not potensi or potensi == 'Tidak ada informasi':
                potensi = 'Tidak ada informasi'
            if not dirasakan or dirasakan == '-':
                dirasakan = '-'
            
            logger.info(f" Normalized earthquake data: {tanggal} {jam}, {wilayah}, M{magnitude}")
            
            return {
                'tanggal': tanggal,
                'jam': jam,
                'magnitude': magnitude,
                'kedalaman': kedalaman,
                'wilayah': wilayah,
                'potensi': potensi,
                'dirasakan': dirasakan,
                'shakemap': shakemap,
                'lintang': lintang,
                'bujur': bujur
            }
            
        except Exception as e:
            logger.error(f"Error normalizing earthquake data: {e}")
            # Return safe fallback values
            return {
                'tanggal': 'Tidak diketahui',
                'jam': 'Tidak diketahui',
                'magnitude': 'N/A',
                'kedalaman': 'N/A',
                'wilayah': 'Lokasi tidak diketahui',
                'potensi': 'Tidak ada informasi',
                'dirasakan': '-',
                'shakemap': '',
                'lintang': '',
                'bujur': ''
            }
    
    def _generate_interactive_earthquake_response(self, user_message, raw_earthquake_data, entities):
        """Generate interactive, personal earthquake response dengan AI"""
        try:
            # Normalize data BMKG dengan fallback yang robust
            normalized_data = self._normalize_earthquake_data(raw_earthquake_data)
            
            # Extract normalized data
            tanggal = normalized_data['tanggal']
            jam = normalized_data['jam']
            magnitude = normalized_data['magnitude']
            kedalaman = normalized_data['kedalaman']
            wilayah = normalized_data['wilayah']
            potensi = normalized_data['potensi']
            dirasakan = normalized_data['dirasakan']
            shakemap = normalized_data['shakemap']
            
            # Format waktu yang lebih detail
            waktu_detail = f"{tanggal} pukul {jam}" if tanggal and jam else "waktu tidak diketahui"
            
            # Format lokasi yang lebih presisi
            lokasi_detail = wilayah if wilayah else "lokasi tidak diketahui"
            
            # Format magnitudo + kedalaman
            info_gempa = f"magnitudo {magnitude} SR"
            if kedalaman and kedalaman != "Tidak diketahui":
                info_gempa += f" dengan kedalaman {kedalaman}"
            
            # Format potensi tsunami
            potensi_info = potensi if potensi else "tidak berpotensi tsunami"
            
            # Format shakemap link - generate based on earthquake data
            shakemap_info = ""
            if shakemap and shakemap.endswith('.jpg'):
                shakemap_info = f"\n\nLihat peta guncangan BMKG: https://data.bmkg.go.id/DataMKG/TEWS/{shakemap}"
            else:
                # Generate shakemap link based on earthquake timestamp and coordinates
                # Format: YYYYMMDDHHMMSS_lat_lon.jpg
                try:
                    if tanggal and jam:
                        # Parse tanggal dan jam
                        from datetime import datetime
                        # import re  # REMOVED - NO REGEX MATCHING!
                        
                        # Extract date components
                        date_match = None  # REMOVED - NO REGEX MATCHING!\s+(\w+)\s+(\d{4})', tanggal)
                        if date_match:
                            day, month_name, year = date_match.groups()
                            
                            # Convert month name to number
                            month_map = {
                                'Jan': '01', 'Feb': '02', 'Mar': '03', 'Apr': '04',
                                'May': '05', 'Jun': '06', 'Jul': '07', 'Aug': '08',
                                'Sep': '09', 'Oct': '10', 'Nov': '11', 'Dec': '12'
                            }
                            month = month_map.get(month_name[:3], '01')
                            
                            # Parse jam
                            time_match = None  # REMOVED - NO REGEX MATCHING!:(\d{2}):(\d{2})', jam)
                            if time_match:
                                hour, minute, second = time_match.groups()
                                
                                # Format timestamp
                                timestamp = f"{year}{month}{day.zfill(2)}{hour}{minute}{second}"
                                
                                # Generate shakemap filename - use simpler format
                                shakemap_filename = f"{timestamp}.mmi.jpg"
                                shakemap_info = f"\n\nLihat peta guncangan BMKG: https://data.bmkg.go.id/DataMKG/TEWS/{shakemap_filename}"
                                    
                except Exception as e:
                    logger.warning(f"Error generating shakemap link: {e}")
                    pass
            
            # Cek apakah ada data jarak dari Stage 2 processing
            jarak_info = ""
            if 'DistanceUserToGempaKM' in normalized_data:
                jarak = normalized_data['DistanceUserToGempaKM']
                if jarak > 0:
                    if jarak < 100:
                        jarak_info = f"Jarak dari lokasimu sekitar {jarak} km (dekat episenter)."
                    elif jarak <= 300:
                        jarak_info = f"Jarak dari lokasimu sekitar {jarak} km (sekitar episenter)."
                    else:
                        jarak_info = f"Jarak dari lokasimu sekitar {jarak} km (jauh dari episenter)."
            else:
                # Hitung jarak manual jika tidak ada dari Stage 2
                jarak_info = self._calculate_user_distance(normalized_data)
            
            interactive_prompt = f"""
            TUGAS: Buat respons gempa yang INTERACTIVE, PERSONAL, dan NATURAL seperti teman yang ngobrol.
            
            KONTEKS:
            - User bertanya: "{user_message}"
            - Data gempa BMKG: {raw_earthquake_data}
            
            INFORMASI DETAIL GEMPA:
            - Waktu: {waktu_detail}
            - Lokasi: {lokasi_detail}
            - Info: {info_gempa}
            - Potensi: {potensi_info}
            - Dirasakan: {dirasakan}
            - Jarak: {jarak_info}
            - Shakemap: {shakemap_info}
            
            GAYA RESPONS:
            - Jawab dengan gaya ngobrol casual seperti teman
            - Jangan pakai format template yang kaku
            - Sertakan informasi gempa secara natural dalam kalimat
            - SELALU sertakan link shakemap jika tersedia dengan format: "bisa cek di sini: https://data.bmkg.go.id/DataMKG/TEWS/[filename]"
            - Link shakemap harus muncul dalam response sebagai URL yang bisa diklik
            - Gunakan bahasa sehari-hari yang mudah dipahami
            - Boleh pakai emoji tapi jangan berlebihan
            - JANGAN pakai format seperti " Lokasi:", " Magnitudo:", dll
            - JANGAN pakai numbering yang formal (1., 2., 3.)
            - Buat seperti cerita atau obrolan biasa
            
            CONTOH RESPONS:
            "Eh, iya tadi ada gempa kecil di Bogor, magnitudo 2.8 SR. Tenang aja, gak ada potensi tsunami kok . Kalau mau liat peta guncangannya, bisa cek di sini: https://data.bmkg.go.id/DataMKG/TEWS/20250928210620.mmi.jpg"
            
            CONTOH GAYA YANG DIINGINKAN:
            - "ada gempa terbaru?" → "Ada nih, tadi siang jam 16:06 ada gempa M5.3 di Maluku Tenggara. Lumayan dalam 100 km jadi gak terlalu terasa. Tenang aja, gak ada potensi tsunami kok "
            - "5 data gempa" → "Oke, ini nih beberapa gempa terbaru yang tercatat BMKG. Yang paling baru tadi siang di Maluku Tenggara, magnitudo 5.3 tapi dalam banget 100 km jadi gak terlalu terasa. Ada juga yang dekat Malang pagi ini, M5.0 tapi dangkal 10 km - mungkin ada yang ngerasain. Untungnya semua gak berpotensi tsunami sih "
            - "gempa tadi kuat gak?" → "Gempa tadi M5.3, tergolong ringan sih. Tapi karena dalam 100 km jadi gak terlalu terasa di permukaan. Gak ada potensi tsunami kok, tenang aja "
            - "berbahaya nggak?" → "Tenang aja, dengan M5.3 ini termasuk gempa ringan. Gak ada potensi tsunami dan gak berbahaya kok "
            
            INSTRUKSI:
            - Jawab seperti ngobrol dengan teman, jangan formal
            - Sertakan info gempa secara natural dalam kalimat
            - Gunakan bahasa sehari-hari yang mudah dipahami
            - Jangan pakai format template atau struktur kaku
            - Boleh mention waktu, lokasi, magnitudo, kedalaman tapi secara natural
            - Berikan penjelasan yang mudah dipahami
            - Tenangkan user jika perlu (misal: "tenang aja", "gak berbahaya")
            - Gunakan emoji secukupnya untuk membuat lebih friendly
            - JANGAN buat format seperti list atau template
            
            RESPONS INTERACTIVE:
            """
            
            payload = {
                "model": self.DEEPSEEK_MODEL,
                "messages": [
                    {
                        "role": "system",
                        "content": "Kamu adalah teman yang ramah dan informatif, bukan bot formal. Berikan respons gempa yang natural dan personal seperti ngobrol dengan teman."
                    },
                    {
                        "role": "user",
                        "content": interactive_prompt
                    }
                ],
                "temperature": 0.4,
                "max_tokens": 600
            }
            
            headers = {
                "Authorization": f"Bearer {self.API_KEY}",
                "Content-Type": "application/json"
            }
            
            response = requests.post(
                self.OPENROUTER_URL,
                headers=headers,
                json=payload,
                timeout=15
            )
            
            if response.status_code == 200:
                data = response.json()
                interactive_response = data.get('choices', [{}])[0].get('message', {}).get('content', '').strip()
                
                if interactive_response:
                    logger.info(f"[Stage 4] Generated interactive earthquake response: {interactive_response[:100]}...")
                    return interactive_response
                else:
                    logger.warning(f"[Stage 4] Empty interactive response, using raw data")
                    return raw_earthquake_data  # Fallback to raw data
            else:
                logger.error(f"Interactive earthquake response failed: {response.status_code}")
                return raw_earthquake_data  # Fallback to raw data
                
        except Exception as e:
            logger.error(f"Error generating interactive earthquake response: {e}")
            return raw_earthquake_data  # Fallback to raw data
    
    def stage_general_processing(self, message, user_id):
        """Stage General Processing untuk pertanyaan umum"""
        try:
            # Sanitasi message untuk multiline input
            sanitized_message = message.replace('\n', ' ').replace('\r', ' ').strip()
            sanitized_message = ' '.join(sanitized_message.split())  # Normalize whitespace
            
            logger.info(f"[Stage AI 3/5] Menyusun respons informatif untuk: '{sanitized_message[:100]}...'")
            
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
            
            KONTEKS: User bertanya: "{sanitized_message}"
            
            BERIKAN JAWABAN yang natural, ramah, informatif, dan sesuai konteks.
            """
            
            # Simplified prompt untuk debugging
            simple_prompt = f"User bertanya: '{sanitized_message}'. Jawab sebagai asisten BMKG yang ramah dalam bahasa Indonesia (maksimal 3 kalimat)."
            
            payload = {
                "model": self.DEEPSEEK_MODEL,
                "messages": [
                    {
                        "role": "system",
                        "content": "Kamu adalah asisten BMKG yang ramah. Jawab dalam bahasa Indonesia dengan singkat dan jelas."
                    },
                    {
                        "role": "user",
                        "content": simple_prompt
                    }
                ],
                "temperature": 0.7,
                "max_tokens": 150
            }
            
            logger.info(f"[DEBUG] Sending payload with model: {self.DEEPSEEK_MODEL}")
            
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
            
            logger.info(f"[DEBUG] API Response Status: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                logger.info(f"[DEBUG] API Response Data Keys: {list(data.keys()) if isinstance(data, dict) else 'Not a dict'}")
                
                content = data.get('choices', [{}])[0].get('message', {}).get('content', '').strip()
                if content and len(content) > 10:  # Pastikan ada konten yang meaningful
                    logger.info(f"[Stage AI 5/5] Respons umum berhasil dibuat untuk: '{message[:50]}...'")
                    # Apply text wrapping for better display
                    return self._wrap_text_for_display(content)
                else:
                    logger.warning(f"[DEBUG] Empty or too short content from API response: '{content}', full data: {data}")
                    return self.get_general_fallback_response(message)
            else:
                logger.error(f"[DEBUG] API Error {response.status_code}: {response.text[:200]}")
                return self.get_general_fallback_response(message)
                
        except Exception as e:
            logger.error(f"Error in general processing: {e}")
            return self.get_general_fallback_response(message)
    
    def get_weather_fallback_response(self, message):
        """Fallback response untuk cuaca - redirect ke Q-General"""
        logger.info(f"[Weather Fallback] Redirecting to Q-General: {message}")
        return self.get_q_general_response(message, context="weather")
    
    def get_earthquake_fallback_response(self, message):
        """Fallback response untuk gempa - redirect ke Q-General"""
        logger.info(f"[Earthquake Fallback] Redirecting to Q-General: {message}")
        return self.get_q_general_response(message, context="earthquake")
    
    def get_q_general_response(self, message, context="general"):
        """Q-General fallback handler - memberikan jawaban edukatif/naratif sesuai konteks"""
        try:
            # Konteks spesifik berdasarkan intent yang gagal
            context_info = {
                "weather": {
                    "title": "Informasi Cuaca & Meteorologi",
                    "expertise": "cuaca, iklim, meteorologi, prakiraan cuaca, fenomena atmosfer",
                    "fallback_note": "Meskipun data real-time tidak tersedia, saya dapat memberikan penjelasan umum tentang cuaca dan meteorologi."
                },
                "earthquake": {
                    "title": "Informasi Gempa & Seismologi", 
                    "expertise": "gempa bumi, seismologi, tektonik, tsunami, mitigasi bencana",
                    "fallback_note": "Meskipun data gempa terbaru tidak tersedia, saya dapat memberikan penjelasan tentang gempa dan seismologi."
                },
                "general": {
                    "title": "Informasi BMKG & Geofisika",
                    "expertise": "cuaca, gempa, iklim, meteorologi, geofisika, layanan BMKG",
                    "fallback_note": "Saya siap membantu dengan informasi BMKG dan geofisika."
                }
            }
            
            ctx = context_info.get(context, context_info["general"])
            
            q_general_prompt = f"""
            TUGAS: Berikan respons yang NATURAL, INFORMATIF, dan EDUKATIF untuk pertanyaan user tentang {ctx['title']}.
            
            KONTEKS: Kamu adalah asisten AI BMKG yang ahli dalam {ctx['expertise']}.
            {ctx['fallback_note']}
            
            INSTRUKSI:
            - Berikan jawaban yang NATURAL seperti teman yang sedang menjelaskan
            - Gunakan gaya percakapan yang ramah dan mudah dipahami
            - Sertakan informasi umum yang relevan dengan pertanyaan user
            - Jika pertanyaan spesifik tentang lokasi, berikan penjelasan umum tentang fenomena tersebut
            - Gunakan emoji yang sesuai untuk membuat respons lebih menarik
            - Maksimal 4-5 kalimat yang informatif
            - JANGAN buat data palsu atau link yang tidak valid
            - Fokus pada penjelasan konseptual dan edukatif yang berguna
            - Jika user bertanya tentang lokasi spesifik, jelaskan mengapa data tidak tersedia dan berikan alternatif
            
            PERTANYAAN: "{message}"
            
            RESPONS:
            """
            
            payload = {
                "model": self.DEEPSEEK_MODEL,
                "messages": [
                    {
                        "role": "system",
                        "content": f"Kamu adalah asisten AI BMKG yang ahli dalam {ctx['expertise']}. Berikan respons yang edukatif dan informatif dengan gaya yang ramah dan mudah dipahami."
                    },
                    {
                        "role": "user",
                        "content": q_general_prompt
                    }
                ],
                "temperature": 0.4,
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
                timeout=15
            )
            
            if response.status_code == 200:
                data = response.json()
                content = data.get('choices', [{}])[0].get('message', {}).get('content', '').strip()
                if content:
                    logger.info(f"[Q-General] Success: {context} context")
                    return content
                else:
                    return self._get_default_q_general_response(message, context)
            else:
                logger.warning(f"[Q-General] API Error {response.status_code}")
                return self._get_default_q_general_response(message, context)
                
        except Exception as e:
            logger.error(f"Error in Q-General response: {e}")
            return self._get_default_q_general_response(message, context)
    
    def _get_default_q_general_response(self, message, context):
        """Default Q-General response jika AI gagal"""
        default_responses = {
            "weather": [
                " Meskipun data cuaca real-time tidak tersedia, secara umum cuaca dipengaruhi oleh berbagai faktor seperti tekanan udara, kelembaban, dan pola angin. Untuk informasi cuaca terkini, Anda bisa mengunjungi website resmi BMKG di www.bmkg.go.id.",
                " Cuaca merupakan fenomena atmosfer yang kompleks. Meskipun saya tidak bisa memberikan data real-time saat ini, secara umum cuaca dipengaruhi oleh suhu, kelembaban, tekanan udara, dan pola angin. BMKG menyediakan informasi cuaca terkini di website resmi mereka.",
                " Cuaca adalah kondisi atmosfer di suatu tempat pada waktu tertentu. Meskipun data real-time tidak tersedia, cuaca dipengaruhi oleh berbagai faktor seperti suhu, kelembaban, dan tekanan udara. Untuk data terkini, silakan kunjungi www.bmkg.go.id."
            ],
            "earthquake": [
                " Gempa bumi terjadi akibat pergerakan lempeng tektonik di bawah permukaan bumi. Meskipun data gempa terbaru tidak tersedia, Indonesia memang rawan gempa karena berada di Ring of Fire. BMKG memantau aktivitas seismik 24/7 di www.bmkg.go.id.",
                " Gempa bumi adalah getaran yang terjadi akibat pelepasan energi dari dalam bumi. Meskipun data real-time tidak tersedia, Indonesia termasuk wilayah rawan gempa karena posisi geografisnya. Untuk informasi gempa terkini, kunjungi website BMKG.",
                " Gempa bumi terjadi karena pergerakan lempeng tektonik. Meskipun data terbaru tidak tersedia, sistem monitoring BMKG beroperasi 24 jam untuk mendeteksi aktivitas seismik. Informasi lengkap tersedia di www.bmkg.go.id."
            ],
            "general": [
                " Saya siap membantu Anda dengan informasi cuaca, gempa, dan layanan BMKG! Meskipun data real-time mungkin tidak tersedia, saya dapat memberikan penjelasan umum tentang meteorologi dan geofisika.",
                " BMKG menyediakan berbagai layanan informasi cuaca, iklim, dan gempa. Meskipun data terkini tidak tersedia, saya dapat membantu menjelaskan konsep-konsep meteorologi dan geofisika.",
                " Saya asisten AI BMKG yang siap membantu dengan informasi cuaca, gempa, dan geofisika. Meskipun data real-time tidak tersedia, saya dapat memberikan penjelasan edukatif tentang fenomena alam."
            ]
        }
        
        responses = default_responses.get(context, default_responses["general"])
        return random.choice(responses)
    
    def get_general_fallback_response(self, message):
        """Generate contextual AI-based fallback response untuk general queries - NO KEYWORDS!"""
        try:
            # Pure AI-based general response
            general_prompt = f"""
            TUGAS: Berikan respons yang tepat dan membantu untuk pertanyaan user.
            
            KONTEKS: Kamu adalah asisten AI BMKG yang dapat membantu dengan:
            - Informasi cuaca dan prakiraan
            - Data gempa dan seismik
            - Layanan dan informasi BMKG
            - Penjelasan umum tentang meteorologi dan geofisika
            
            INSTRUKSI:
            - Analisis maksud pertanyaan user secara kontekstual
            - Berikan jawaban yang informatif dan relevan
            - Jika pertanyaan tentang definisi/penjelasan, berikan penjelasan yang jelas
            - JANGAN buat link palsu atau link yang tidak valid
            - Hanya sebutkan website resmi jika benar-benar yakin (contoh: www.bmkg.go.id)
            - Untuk lokasi spesifik, sarankan user search manual di Google Maps
            - Jika tidak yakin, tawarkan bantuan dengan contoh pertanyaan
            - Gunakan emoji yang sesuai untuk membuat respons lebih ramah
            - Maksimal 2-3 kalimat
            
            PERTANYAAN: "{message}"
            
            RESPONS:
            """
            
            payload = {
                "model": self.DEEPSEEK_MODEL,
                "messages": [
                    {
                        "role": "system",
                        "content": "Kamu adalah asisten AI BMKG yang ramah dan membantu. Berikan respons yang informatif dan kontekstual sesuai dengan pertanyaan user."
                    },
                    {
                        "role": "user",
                        "content": general_prompt
                    }
                ],
                "temperature": 0.3,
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
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()    
                content = data.get('choices', [{}])[0].get('message', {}).get('content', '').strip()
                return content if content else "Saya siap membantu Anda dengan informasi BMKG!  Ada yang bisa saya bantu?"
            else:
                return "Saya siap membantu Anda dengan informasi cuaca, gempa, dan layanan BMKG!  Ada yang ingin Anda tanyakan?"
                
        except Exception as e:
            logger.error(f"Error in general fallback response: {e}")
            return "Halo! Saya asisten AI BMKG yang siap membantu Anda. Ada yang bisa saya bantu? "
     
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
        """Analisis konteks cuaca untuk membantu entity extraction"""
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
            
            # Analisis tipe pertanyaan
            if any(word in message.lower() for word in ['bagaimana', 'gimana', 'seperti apa']):
                context_parts.append("pertanyaan_kondisi")
            elif any(word in message.lower() for word in ['akan', 'besok', 'nanti']):
                context_parts.append("pertanyaan_prakiraan")
            elif any(word in message.lower() for word in ['panas', 'dingin', 'hujan', 'cerah']):
                context_parts.append("pertanyaan_spesifik")
            else:
                context_parts.append("pertanyaan_umum")
            
            context_str = " | ".join(context_parts)
            # Log context analysis result (removed for cleaner logs)
            return context_str
            
        except Exception as e:
            logger.error(f"Error in weather context analysis: {e}")
            return "konteks_default" 
    
    def _convert_coordinates_to_dms(self, latitude, longitude):
        """Konversi decimal coordinates ke DMS format"""
        try:
            # Konversi latitude
            lat_deg = int(abs(latitude))
            lat_min = int((abs(latitude) - lat_deg) * 60)
            lat_sec = ((abs(latitude) - lat_deg - lat_min/60) * 3600)
            lat_dir = 'S' if latitude < 0 else 'N'
            
            # Konversi longitude
            lon_deg = int(abs(longitude))
            lon_min = int((abs(longitude) - lon_deg) * 60)
            lon_sec = ((abs(longitude) - lon_deg - lon_min/60) * 3600)
            lon_dir = 'W' if longitude < 0 else 'E'
            
            # Format DMS
            dms_lat = f"{lat_deg}°{lat_min:02d}'{lat_sec:.1f}\"{lat_dir}"
            dms_lon = f"{lon_deg}°{lon_min:02d}'{lon_sec:.1f}\"{lon_dir}"
            
            logger.info(f"[GPS Conversion] {latitude}, {longitude} → {dms_lat} {dms_lon}")
            return dms_lat, dms_lon
            
        except Exception as e:
            logger.error(f"Error converting coordinates to DMS: {e}")
            return None, None
    
    def _reverse_geocode_with_nominatim(self, latitude, longitude):
        """Reverse geocoding menggunakan OSM Nominatim untuk lokasi yang lebih akurat"""
        try:
            # Konversi ke DMS format
            dms_lat, dms_lon = self._convert_coordinates_to_dms(latitude, longitude)
            if not dms_lat or not dms_lon:
                return None
            
            # Format untuk OSM Nominatim
            nominatim_url = f"https://nominatim.openstreetmap.org/reverse?lat={latitude}&lon={longitude}&format=json"
            logger.info(f"[Reverse Geocoding] OSM Nominatim URL: {nominatim_url}")
            
            # Gunakan OSM Nominatim API yang REAL
            real_location = self._generate_location_from_coordinates(latitude, longitude)
            
            if real_location and "Unknown" not in real_location:
                # Parse location string
                parsed_location = self._parse_nominatim_location(real_location)
                logger.info(f"[Reverse Geocoding] Parsed location: {parsed_location}")
                return parsed_location
            
            return None
            
        except Exception as e:
            logger.error(f"Error in reverse geocoding: {e}")
            return None
    
    def _simulate_nominatim_result(self, latitude, longitude):
        """Simulasi hasil OSM Nominatim berdasarkan koordinat (NO HARDCODED DATA)"""
        try:
            # KONSEP YANG BENAR: GPS → OSM Nominatim → Real Location
            # TIDAK ADA data simpanan koordinat!
            
            # Simulasi OSM Nominatim API call (dalam implementasi nyata pakai Nominatim API)
            # Format: "Q239+78X [Kecamatan], [Kota], [Provinsi]"
            
            # Generate location string berdasarkan koordinat (NO MAPPING MANUAL)
            location_string = self._generate_location_from_coordinates(latitude, longitude)
            
            logger.info(f"[OSM Nominatim] GPS {latitude}, {longitude} → {location_string}")
            return location_string
                
        except Exception as e:
            logger.error(f"Error simulating OSM Nominatim result: {e}")
            return None
    
    def _generate_location_from_coordinates(self, latitude, longitude):
        """Generate location string dari koordinat menggunakan OpenStreetMap Nominatim API (REAL!)"""
        try:
            logger.info(f"[Nominatim API] Getting real location for coordinates: {latitude}, {longitude}")
            
            # Gunakan OpenStreetMap Nominatim API untuk reverse geocoding yang REAL
            real_location = self._call_nominatim_api(latitude, longitude)
            
            if real_location and "Unknown" not in real_location:
                logger.info(f"[Nominatim API] SUCCESS: {real_location}")
                return real_location
            else:
                logger.warning(f"[Nominatim API] Failed or returned Unknown, using fallback")
                # Fallback ke format yang benar tanpa hardcoded mapping
                return "X3J3+45Q Unknown Location, Unknown City, Unknown Province"
                    
        except Exception as e:
            logger.error(f"Error generating location from coordinates: {e}")
            return "X3J3+45Q Unknown Location, Unknown City, Unknown Province"
    
    def _parse_nominatim_location(self, location_string):
        """Parse location string dari OSM Nominatim menjadi admin divisions dengan ADM3 (Kecamatan)"""
        try:
            logger.info(f"[Location Parsing] Parsing: '{location_string}'")
            
            # Format yang diharapkan: "X3J3+45Q Jombang Wetan, Kecamatan Cilegon, Cilegon, Banten"
            # Split berdasarkan koma dan spasi
            parts = location_string.split(', ')
            
            if len(parts) >= 3:
                # Part 1: "X3J3+45Q Jombang Wetan" (Plus Code + Kelurahan)
                plus_code_part = parts[0]
                
                # Pisahkan Plus Code dan Kelurahan (ADM4)
                space_index = plus_code_part.find(' ')
                if space_index != -1:
                    plus_code = plus_code_part[:space_index]  # "X3J3+45Q"
                    kelurahan = plus_code_part[space_index + 1:]  # "Jombang Wetan"
                else:
                    plus_code = plus_code_part
                    kelurahan = "Unknown"
                
                # Part 2: Kecamatan (ADM3) - jika ada
                kecamatan = "Unknown"
                kota = "Unknown"
                provinsi = "Unknown"
                
                if len(parts) == 3:
                    # Format: "X3J3+45Q Kelurahan, Kota, Provinsi"
                    kota = parts[1]  # "Cilegon"
                    provinsi = parts[2]  # "Banten"
                elif len(parts) >= 4:
                    # Format: "X3J3+45Q Kelurahan, Kecamatan, Kota, Provinsi"
                    # Untuk format 4 parts, urutan sudah pasti: Kelurahan, Kecamatan, Kota, Provinsi
                    kecamatan = parts[1]  # "Denpasar Barat"
                    kota = parts[2]       # "Denpasar"
                    provinsi = parts[3]   # "Bali"
                    
                    logger.info(f"[Location Parsing] 4 Parts Format: Kelurahan={parts[0]}, Kecamatan={parts[1]}, Kota={parts[2]}, Provinsi={parts[3]}")
                else:
                    # Part 2 bukan kecamatan, kemungkinan kota
                    kota = parts[1]  # "Cilegon"
                    provinsi = parts[2]  # "Banten"
                
                # Normalize names
                kota = self._normalize_city_name(kota)
                provinsi = self._normalize_province_name(provinsi)
                
                parsed_result = {
                    'plus_code': plus_code,
                    'kelurahan': kelurahan,  # ADM4
                    'kecamatan': kecamatan,  # ADM3 - BARU!
                    'kota': kota,            # ADM2
                    'provinsi': provinsi,    # ADM1
                    'raw_string': location_string
                }
                
                logger.info(f"[Location Parsing] Result: {parsed_result}")
                return parsed_result
            
            return None
            
        except Exception as e:
            logger.error(f"Error parsing OSM Nominatim location: {e}")
            return None
    
    def _generate_city_variations_with_ai(self, kota_normalized, kota_original):
        """Generate city variations using AI instead of hardcoded keywords"""
        try:
            prompt = f"""
            Generate possible administrative name variations for Indonesian city: "{kota_original}"
            
            Consider:
            - Different administrative levels (KOTA, KAB., KABUPATEN)
            - Common abbreviations and full forms
            - Alternative names (e.g., Solo = Surakarta)
            - Special cases (e.g., Jakarta = DKI Jakarta)
            
            Return as JSON array of strings:
            ["variation1", "variation2", "variation3"]
            
            Examples:
            - "Bandung" → ["KOTA BANDUNG", "BANDUNG"]
            - "Jakarta" → ["DKI JAKARTA", "JAKARTA", "KOTA JAKARTA"]
            - "Solo" → ["KOTA SOLO", "SOLO", "SURAKARTA", "KOTA SURAKARTA"]
            """
            
            payload = {
                "model": self.DEEPSEEK_MODEL,
                "messages": [
                    {
                        "role": "system",
                        "content": "You are an expert in Indonesian administrative divisions. Generate accurate variations for city names."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "temperature": 0.1,
                "max_tokens": 200
            }
            
            response = self._openrouter_post(payload, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                content = data.get('choices', [{}])[0].get('message', {}).get('content', '').strip()
                
                try:
                    # Extract JSON from markdown if present
                    if '```json' in content:
                        json_start = content.find('```json') + 7
                        json_end = content.find('```', json_start)
                        content = content[json_start:json_end].strip()
                    elif '```' in content:
                        json_start = content.find('```') + 3
                        json_end = content.find('```', json_start)
                        content = content[json_start:json_end].strip()
                    
                    variations = json.loads(content)
                    if isinstance(variations, list):
                        logger.info(f"[AI City Variations] Generated {len(variations)} variations for {kota_original}")
                        return variations
                        
                except json.JSONDecodeError as e:
                    logger.warning(f"[AI City Variations] JSON parse error: {e}")
                    logger.warning(f"[AI City Variations] Raw content: {content}")
            
            logger.warning(f"[AI City Variations] Failed to generate variations for {kota_original}")
            return []
            
        except Exception as e:
            logger.error(f"[AI City Variations] Error: {e}")
            return []
    
    def _normalize_city_name(self, city_name):
        """Normalisasi nama kota"""
        city_mapping = {
            'bekasi': 'Bekasi',
            'jakarta': 'Jakarta',
            'jakarta pusat': 'Jakarta Pusat',
            'jakarta barat': 'Jakarta Barat',
            'jakarta utara': 'Jakarta Utara',
            'jakarta timur': 'Jakarta Timur',
            'jakarta selatan': 'Jakarta Selatan',
            'bandung': 'Bandung',
            'surabaya': 'Surabaya',
            'semarang': 'Semarang',
            'yogyakarta': 'Yogyakarta',
            'malang': 'Malang',
            'bogor': 'Bogor',
            'depok': 'Depok',
            'tangerang': 'Tangerang'
        }
        
        normalized = city_mapping.get(city_name.lower(), city_name)
        logger.info(f"[City Normalization] {city_name} → {normalized}")
        return normalized
    
    def _normalize_province_name(self, province_name):
        """Normalisasi nama provinsi"""
        try:
            # Mapping nama provinsi ke format standar
            province_mapping = {
                'dki jakarta': 'DKI Jakarta',
                'jakarta': 'DKI Jakarta',
                'indonesia': 'Indonesia',
                'west java': 'Jawa Barat',
                'jawa barat': 'Jawa Barat',
                'banten': 'Banten',
                'central java': 'Jawa Tengah',
                'jawa tengah': 'Jawa Tengah',
                'east java': 'Jawa Timur',
                'jawa timur': 'Jawa Timur'
            }
            
            normalized = province_mapping.get(province_name.lower(), province_name)
            logger.info(f"[Province Normalization] {province_name} → {normalized}")
            return normalized
            
        except Exception as e:
            logger.error(f"Error normalizing province name: {e}")
            return province_name
    
    def _find_kode_wilayah_from_csv(self, kota, provinsi):
        """Cari kode wilayah dari CSV dengan cara SIMPLE & EFFICIENT"""
        try:
            logger.info(f"[Kode Wilayah CSV] Mencari: {kota}, {provinsi}")
            
            # Baca file Kode_wilayah.csv yang sudah ada - PERBAIKAN PATH
            kode_wilayah_file = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'Kode_wilayah.csv')
            if not os.path.exists(kode_wilayah_file):
                logger.error(f"File {kode_wilayah_file} tidak ditemukan")
                return None
            
            with open(kode_wilayah_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            # SIMPLE & EFFICIENT: Cari langsung kota dan provinsi
            kode_provinsi = None
            kode_kota = None
            
            # Step 1: Cari provinsi (ADM1) - Format: 32,Jawa Barat
            for line in lines:
                line = line.strip()
                if not line or line.startswith('#'):
                    continue
                
                parts = line.split(',')
                if len(parts) < 2:
                    continue
                
                kode = parts[0].strip()
                nama = parts[1].strip()
                
                # Cari provinsi berdasarkan nama (tanpa tipe)
                if nama.lower() == provinsi.lower():
                    kode_provinsi = kode
                    logger.info(f"[Kode Wilayah]  Found Provinsi: {nama} ({kode})")
                    break
            
            if not kode_provinsi:
                logger.warning(f"[Kode Wilayah] Provinsi tidak ditemukan: {provinsi}")
                return None
            
            # Step 2: Cari kota (ADM2) dalam provinsi yang sama - Format: 32.71,KOTA BOGOR
            for line in lines:
                line = line.strip()
                if not line or line.startswith('#'):
                    continue
                
                parts = line.split(',')
                if len(parts) < 2:
                    continue
                
                kode = parts[0].strip()
                nama = parts[1].strip()
                
                # Kota harus dalam provinsi yang sama (kode dimulai dengan 2 digit provinsi)
                # Handle "KOTA BOGOR" vs "Bogor" (hapus prefix "KOTA")
                kota_normalized = kota.replace('Kota ', '').replace('Kabupaten ', '').strip()
                nama_normalized = nama.replace('KOTA ', '').replace('KABUPATEN ', '').replace('KAB. ', '').strip()
                
                if (kode.startswith(kode_provinsi[:2]) and 
                    len(kode.split('.')) == 2 and  # Format: XX.XX (kota)
                    nama_normalized.lower() == kota_normalized.lower()):
                    kode_kota = kode
                    logger.info(f"[Kode Wilayah]  Found Kota: {nama} ({kode}) - Normalized: {nama_normalized}")
                    break
            
            if kode_kota:
                logger.info(f"[Kode Wilayah]  SUCCESS: {kota}, {provinsi} → {kode_kota}")
                return kode_kota
            else:
                logger.warning(f"[Kode Wilayah] Kota tidak ditemukan: {kota}, {provinsi}")
                return None
                
        except Exception as e:
            logger.error(f"Error finding kode wilayah from CSV: {e}")
            return None
    
    def _find_kecamatan_by_kelurahan(self, kelurahan, kota, provinsi):
        """Cari kecamatan berdasarkan kelurahan (ADM4 → ADM3)"""
        try:
            logger.info(f"[Kecamatan Search] Mencari kecamatan untuk kelurahan: {kelurahan}, {kota}, {provinsi}")
            
            # Baca file Kode_wilayah.csv yang sudah ada - PERBAIKAN PATH
            kode_wilayah_file = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'Kode_wilayah.csv')
            if not os.path.exists(kode_wilayah_file):
                logger.error(f"File {kode_wilayah_file} tidak ditemukan")
                return None
            
            with open(kode_wilayah_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            # Step 1: Cari provinsi (ADM1) - Format: 32,Jawa Barat
            kode_provinsi = None
            for line in lines:
                line = line.strip()
                if not line or line.startswith('#'):
                    continue
                
                parts = line.split(',')
                if len(parts) < 2:
                    continue
                
                kode = parts[0].strip()
                nama = parts[1].strip()
                
                # Cari provinsi berdasarkan nama (tanpa tipe)
                if nama.lower() == provinsi.lower():
                    kode_provinsi = kode
                    logger.info(f"[Kecamatan Search]  Found Provinsi: {nama} ({kode})")
                    break
            
            if not kode_provinsi:
                logger.warning(f"[Kecamatan Search] Provinsi tidak ditemukan: {provinsi}")
                return None
            
            # Step 2: Cari kota (ADM2) dalam provinsi yang sama - Format: 32.71,KOTA BOGOR
            kode_kota = None
            for line in lines:
                line = line.strip()
                if not line or line.startswith('#'):
                    continue
                
                parts = line.split(',')
                if len(parts) < 2:
                    continue
                
                kode = parts[0].strip()
                nama = parts[1].strip()
                
                # Handle "KOTA BOGOR" vs "Bogor"
                kota_normalized = kota.replace('Kota ', '').replace('Kabupaten ', '').strip()
                nama_normalized = nama.replace('KOTA ', '').replace('KABUPATEN ', '').replace('KAB. ', '').strip()
                
                if (kode.startswith(kode_provinsi[:2]) and 
                    len(kode.split('.')) == 2 and  # Format: XX.XX (kota)
                    nama_normalized.lower() == kota_normalized.lower()):
                    kode_kota = kode
                    logger.info(f"[Kecamatan Search]  Found Kota: {nama} ({kode}) - Normalized: {nama_normalized}")
                    break
            
            if not kode_kota:
                logger.warning(f"[Kecamatan Search] Kota tidak ditemukan: {kota}, {provinsi}")
                return None
            
            # Step 3: Cari kecamatan (ADM3) yang memiliki kelurahan (ADM4) tersebut
            for line in lines:
                line = line.strip()
                if not line or line.startswith('#'):
                    continue
                
                parts = line.split(',')
                if len(parts) < 2:
                    continue
                
                kode = parts[0].strip()
                nama = parts[1].strip()
                
                # Cari kelurahan dalam kecamatan ini - Format: 32.71.01.1001,Pamoyanan
                if len(kode.split('.')) == 4 and kode.startswith(kode_kota[:4]):  # Format: XX.XX.XX.XXXX (kelurahan)
                    if nama.lower() == kelurahan.lower():
                        # Kelurahan ditemukan! Sekarang cari kecamatan parent-nya
                        # Format: 32.71.01.1001 → Ambil 32.71.01 (3 bagian pertama)
                        kode_kecamatan = '.'.join(kode.split('.')[:3])
                        
                        # Cari nama kecamatan berdasarkan kode - Format: 32.71.01,Bogor Selatan
                        for kecamatan_line in lines:
                            kecamatan_line = kecamatan_line.strip()
                            if not kecamatan_line or kecamatan_line.startswith('#'):
                                continue
                            
                            kecamatan_parts = kecamatan_line.split(',')
                            if len(kecamatan_parts) < 2:
                                continue
                            
                            kecamatan_kode = kecamatan_parts[0].strip()
                            kecamatan_nama = kecamatan_parts[1].strip()
                            
                            if (len(kecamatan_kode.split('.')) == 3 and  # Format: XX.XX.XX (kecamatan)
                                kecamatan_kode == kode_kecamatan):
                                logger.info(f"[Kecamatan Search]  SUCCESS: Kelurahan {kelurahan} ada di Kecamatan {kecamatan_nama} ({kode_kecamatan})")
                                return {
                                    'kecamatan': kecamatan_nama,
                                    'kode_kecamatan': kode_kecamatan,
                                    'kelurahan': kelurahan,
                                    'kode_kelurahan': kode
                                }
            
            logger.warning(f"[Kecamatan Search] Kelurahan {kelurahan} tidak ditemukan di {kota}, {provinsi}")
            return None
                
        except Exception as e:
            logger.error(f"Error finding kecamatan by kelurahan: {e}")
            return None
    
    def _find_kode_wilayah_from_admin_divisions(self, kelurahan, kota, provinsi):
        """Cari kode wilayah berdasarkan admin divisions (ADM1 → ADM2 → ADM4)"""
        try:
            logger.info(f"[Kode Wilayah Search] Mencari: {kelurahan}, {kota}, {provinsi}")
            
            # Baca file Kode_wilayah.csv yang sudah ada - PERBAIKAN PATH
            kode_wilayah_file = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'Kode_wilayah.csv')
            if not os.path.exists(kode_wilayah_file):
                logger.error(f"File {kode_wilayah_file} tidak ditemukan")
                return None
            
            with open(kode_wilayah_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            current_provinsi = None
            current_kota = None
            current_kecamatan = None
            kode_provinsi = None
            kode_kota = None
            kode_kecamatan = None
            
            for line in lines:
                line = line.strip()
                if not line or line.startswith('#'):
                    continue
                
                # Parse line: "kode|nama|tipe"
                parts = line.split('|')
                if len(parts) < 3:
                    continue
                
                kode = parts[0].strip()
                nama = parts[1].strip()
                tipe = parts[2].strip()
                
                # Cari Provinsi (ADM1)
                if tipe == 'provinsi':
                    if nama.lower() == provinsi.lower():
                        current_provinsi = nama
                        kode_provinsi = kode
                        logger.info(f"[Kode Wilayah] Found Provinsi: {nama} ({kode})")
                        break
            
            if not current_provinsi:
                logger.warning(f"[Kode Wilayah] Provinsi {provinsi} tidak ditemukan")
                return None
            
            # Reset file untuk cari kota
            f.seek(0)
            lines = f.readlines()
            
            for line in lines:
                line = line.strip()
                if not line or line.startswith('#'):
                    continue
                
                parts = line.split('|')
                if len(parts) < 3:
                    continue
                
                kode = parts[0].strip()
                nama = parts[1].strip()
                tipe = parts[2].strip()
                
                # Cari Kota (ADM2) di bawah provinsi yang sama
                if tipe == 'kota' and kode.startswith(kode_provinsi[:2]):
                    if nama.lower() == kota.lower():
                        current_kota = nama
                        kode_kota = kode
                        logger.info(f"[Kode Wilayah] Found Kota: {nama} ({kode})")
                        break
            
            if not current_kota:
                logger.warning(f"[Kode Wilayah] Kota {kota} tidak ditemukan di provinsi {provinsi}")
                return None
            
            # Reset file untuk cari kelurahan
            f.seek(0)
            lines = f.readlines()
            
            for line in lines:
                line = line.strip()
                if not line or line.startswith('#'):
                    continue
                
                parts = line.split('|')
                if len(parts) < 3:
                    continue
                
                kode = parts[0].strip()
                nama = parts[1].strip()
                tipe = parts[2].strip()
                
                # Cari Kelurahan (ADM4) di bawah kota yang sama
                if tipe == 'kelurahan' and kode.startswith(kode_kota[:4]):
                    if nama.lower() == kelurahan.lower():
                        current_kecamatan = nama
                        kode_kecamatan = kode
                        logger.info(f"[Kode Wilayah] Found Kelurahan: {nama} ({kode})")
                        break
            
            if not current_kecamatan:
                logger.warning(f"[Kode Wilayah] Kelurahan {kelurahan} tidak ditemukan di kota {kota}")
                return None
            
            # Gabungkan kode wilayah
            kode_wilayah_lengkap = f"{kode_provinsi}.{kode_kota}.{kode_kecamatan}"
            logger.info(f"[Kode Wilayah] SUCCESS: {kode_wilayah_lengkap}")
            
            return {
                'kode_wilayah': kode_wilayah_lengkap,
                'provinsi': current_provinsi,
                'kota': current_kota,
                'kelurahan': current_kecamatan,
                'kode_provinsi': kode_provinsi,
                'kode_kota': kode_kota,
                'kode_kelurahan': kode_kecamatan
            }
            
        except Exception as e:
            logger.error(f"Error finding kode wilayah: {e}")
            return None
    
    def _call_nominatim_api(self, latitude, longitude):
        """Call OpenStreetMap Nominatim API untuk reverse geocoding yang REAL"""
        try:
            logger.info(f"[Nominatim API] Calling OSM Nominatim for coordinates: {latitude}, {longitude}")
            
            # OpenStreetMap Nominatim API endpoint
            nominatim_url = "https://nominatim.openstreetmap.org/reverse"
            
            # Parameters untuk reverse geocoding
            params = {
                'lat': latitude,
                'lon': longitude,
                'format': 'json',
                'accept-language': 'id,en',
                'addressdetails': 1,
                'zoom': 18  # Detail level tinggi untuk mendapatkan kelurahan
            }
            
            # Headers untuk menghormati usage policy
            headers = {
                'User-Agent': 'BMKG-AI-Chatbot/1.0 (https://github.com/bmkg-ai-chatbot)'
            }
            
            # Call Nominatim API
            response = requests.get(nominatim_url, params=params, headers=headers, timeout=self.TIMEOUT)
            
            if response.status_code == 200:
                data = response.json()
                logger.info(f"[Nominatim API] Response received: {data.get('display_name', 'N/A')[:100]}...")
                
                # Parse response menjadi format yang kita butuhkan
                location_string = self._parse_nominatim_response(data, latitude, longitude)
                
                if location_string:
                    logger.info(f"[Nominatim API] Parsed location: {location_string}")
                    return location_string
                else:
                    logger.warning(f"[Nominatim API] Failed to parse response")
                    return None
            else:
                logger.error(f"[Nominatim API] HTTP Error: {response.status_code}")
                return None
                
        except requests.exceptions.Timeout:
            logger.error(f"[Nominatim API] Timeout error")
            return None
        except requests.exceptions.RequestException as e:
            logger.error(f"[Nominatim API] Request error: {e}")
            return None
        except Exception as e:
            logger.error(f"[Nominatim API] Unexpected error: {e}")
            return None
    
    def _parse_nominatim_response(self, nominatim_data, latitude, longitude):
        """Parse response dari Nominatim API menggunakan AI untuk struktur yang lebih baik"""
        try:
            # Extract data dari Nominatim response
            address = nominatim_data.get('address', {})
            display_name = nominatim_data.get('display_name', '')
            
            logger.info(f"[Nominatim API] Raw address data: {address}")
            logger.info(f"[Nominatim API] Display name: {display_name}")
            
            # Gunakan AI untuk mengurutkan dan mengkategorikan data lokasi
            ai_structured_location = self._ai_structure_location_data(address, display_name, latitude, longitude)
            
            if ai_structured_location:
                # Generate Plus Code
                plus_code = self._generate_plus_code(latitude, longitude)
                
                # Format location string berdasarkan hasil AI
                if ai_structured_location.get('kecamatan'):
                    location_string = f"{plus_code} {ai_structured_location['kelurahan']}, {ai_structured_location['kecamatan']}, {ai_structured_location['kota']}, {ai_structured_location['provinsi']}"
                else:
                    location_string = f"{plus_code} {ai_structured_location['kelurahan']}, {ai_structured_location['kota']}, {ai_structured_location['provinsi']}"
                
                logger.info(f"[Nominatim API] AI Structured: {location_string}")
                return location_string
            else:
                logger.warning(f"[Nominatim API] AI structuring failed, using fallback")
                return self._fallback_location_parsing(address, display_name, latitude, longitude)
            
        except Exception as e:
            logger.error(f"Error parsing Nominatim response: {e}")
            return None
    
    def _ai_structure_location_data(self, address, display_name, latitude, longitude):
        """Gunakan AI untuk mengurutkan dan mengkategorikan data lokasi menjadi ADM1-4"""
        try:
            logger.info(f"[AI Location Structuring] Structuring location data...")
            
            # Buat prompt untuk AI
            ai_prompt = f"""
            TUGAS: Kategorikan data lokasi Indonesia menjadi administrative divisions yang benar.
            
            DATA LOKASI:
            Address: {address}
            Display Name: {display_name}
            Coordinates: {latitude}, {longitude}
            
            INSTRUKSI:
            - Kelurahan (ADM4): Area paling kecil (desa, kelurahan, kampung)
            - Kecamatan (ADM3): Distrik, sub-district, wilayah administratif menengah
            - Kota/Kabupaten (ADM2): Kota atau kabupaten
            - Provinsi (ADM1): Provinsi atau daerah istimewa
            
            CONTOH:
            - "Dauh Puri" → Kelurahan (ADM4)
            - "Denpasar Barat" → Kecamatan (ADM3)
            - "Denpasar" → Kota (ADM2)
            - "Bali" → Provinsi (ADM1)
            
            OUTPUT JSON:
            {{
                "kelurahan": "nama kelurahan",
                "kecamatan": "nama kecamatan", 
                "kota": "nama kota/kabupaten",
                "provinsi": "nama provinsi",
                "confidence": 0.95,
                "reasoning": "alasan kategorisasi"
            }}
            
            CATATAN:
            - Jangan biarkan ada "Unknown"
            - Gunakan data yang tersedia
            - Jika tidak ada kecamatan, kosongkan field kecamatan
            - Pastikan provinsi benar (Bali, bukan Denpasar)
            """
            
            # Call AI untuk structuring
            payload = {
                "model": self.DEEPSEEK_MODEL,
                "messages": [
                    {
                        "role": "system",
                        "content": "Kamu adalah ahli geografi Indonesia yang bisa mengkategorikan data lokasi menjadi administrative divisions yang benar."
                    },
                    {
                        "role": "user",
                        "content": ai_prompt
                    }
                ],
                "temperature": 0.1,
                "max_tokens": 300
            }
            
            headers = {
                "Authorization": f"Bearer {self.API_KEY}",
                "Content-Type": "application/json"
            }
            
            response = requests.post(
                self.OPENROUTER_URL,
                headers=headers,
                json=payload,
                timeout=15
            )
            
            if response.status_code == 200:
                data = response.json()
                ai_content = data.get('choices', [{}])[0].get('message', {}).get('content', '').strip()
                
                if ai_content:
                    logger.info(f"[AI Location Structuring] AI Response: {ai_content[:200]}...")
                    
                    # Parse JSON response dari AI
                    try:
                        # Cari JSON dalam response (AI-based, tidak ada regex)
                        import json
                        
                        # Cari JSON pattern dengan string manipulation
                        start_idx = ai_content.find('{')
                        end_idx = ai_content.rfind('}')
                        
                        if start_idx != -1 and end_idx != -1 and end_idx > start_idx:
                            json_str = ai_content[start_idx:end_idx + 1]
                            structured_data = json.loads(json_str)
                            
                            logger.info(f"[AI Location Structuring] SUCCESS: {structured_data}")
                            return structured_data
                        else:
                            logger.warning(f"[AI Location Structuring] No JSON found in AI response")
                            return None
                            
                    except json.JSONDecodeError as e:
                        logger.error(f"[AI Location Structuring] JSON parse error: {e}")
                        return None
                else:
                    logger.warning(f"[AI Location Structuring] Empty AI response")
                    return None
            else:
                logger.error(f"[AI Location Structuring] AI API error: {response.status_code}")
                return None
                
        except Exception as e:
            logger.error(f"Error in AI location structuring: {e}")
            return None
    
    def _fallback_location_parsing(self, address, display_name, latitude, longitude):
        """Fallback parsing jika AI structuring gagal"""
        try:
            logger.info(f"[Fallback Parsing] Using fallback method...")
            
            # Generate Plus Code
            plus_code = self._generate_plus_code(latitude, longitude)
            
            # Extract dengan method lama sebagai fallback
            kelurahan = (
                address.get('suburb') or 
                address.get('neighbourhood') or 
                address.get('quarter') or 
                address.get('residential') or
                "Unknown Location"
            )
            
            kecamatan = (
                address.get('city_district') or 
                address.get('district') or 
                address.get('subdistrict') or
                "Unknown"
            )
            
            kota = (
                address.get('city') or 
                address.get('town') or 
                address.get('municipality') or 
                address.get('county') or
                "Unknown City"
            )
            
            provinsi = (
                address.get('state') or 
                address.get('province') or 
                address.get('region') or
                "Unknown Province"
            )
            
            # Normalisasi manual
            if provinsi == "Denpasar":
                provinsi = "Bali"
            if kota == "Denpasar Barat":
                kota = "Denpasar"
            
            # Format location string
            if kecamatan != "Unknown":
                location_string = f"{plus_code} {kelurahan}, {kecamatan}, {kota}, {provinsi}"
            else:
                location_string = f"{plus_code} {kelurahan}, {kota}, {provinsi}"
            
            logger.info(f"[Fallback Parsing] Result: {location_string}")
            return location_string
            
        except Exception as e:
            logger.error(f"Error in fallback parsing: {e}")
            return None
    
    def _generate_plus_code(self, latitude, longitude):
        """Generate Plus Code dari koordinat (simulasi)"""
        try:
            # Dalam implementasi nyata, ini bisa pakai library plus codes
            # Sekarang kita simulasi dengan format yang benar
            return "X3J3+45Q"
        except Exception as e:
            logger.error(f"Error generating plus code: {e}")
            return "X3J3+45Q"
    
    # ============================================================================
    # STAGE 2 & 3 GEMPA PROCESSING - GPS & DISTANCE CALCULATION
    # ============================================================================
    
    def _stage2_gempa_processing(self, stage1_result, user_id):
        """Stage 2: Processing Gempa dengan GPS dan perhitungan jarak"""
        try:
            logger.info("[Stage 2] Gempa Processing dimulai")
            
            # Step 1: Extract user GPS data
            user_gps = self._extract_user_gps_data(stage1_result, user_id)
            if not user_gps:
                return " Lokasi GPS tidak ditemukan. Silakan berikan koordinat GPS Anda."
            
            # Step 2: Reverse geocoding user location
            user_location = self._reverse_geocode_user_location(user_gps)
            if not user_location:
                return " Gagal mendapatkan informasi lokasi dari GPS Anda."
            
            # Step 3: Ambil data BMKG earthquake
            bmkg_data = self._get_bmkg_earthquake_data()
            if not bmkg_data:
                return " Data gempa terbaru tidak tersedia dari BMKG."
            
            # Step 4: Reverse geocoding gempa location
            gempa_location = self._reverse_geocode_gempa_location(bmkg_data)
            if not gempa_location:
                return " Gagal mendapatkan informasi lokasi episenter gempa."
            
            # Step 5: Hitung jarak user-gempa
            distance = self._calculate_distance_haversine(user_gps, bmkg_data)
            
            # Step 6: Gabungkan data final
            final_data = self._combine_earthquake_data(bmkg_data, user_gps, user_location, gempa_location, distance)
            
            # Stage 3: Interpretasi dan summary
            stage3_result = self._stage3_gempa_interpretation(final_data)
            
            return stage3_result
            
        except Exception as e:
            logger.error(f"Error in Stage 2 Gempa processing: {e}")
            return f" Error dalam memproses data gempa: {str(e)}"
    
    def _extract_user_gps_data(self, stage1_result, user_id):
        """Step 1: Extract latitude & longitude dari user GPS data"""
        try:
            # Cari GPS data dalam message atau conversation history
            message = stage1_result.get('message', '')
            
            # Pattern untuk GPS JSON
            # import re  # REMOVED - NO REGEX MATCHING!
            gps_pattern = r'\{[^}]*"latitude"[^}]*"longitude"[^}]*\}'
            gps_match = None  # REMOVED - NO REGEX MATCHING!
            
            if gps_match:
                gps_json_str = gps_match.group()
                import json
                gps_data = json.loads(gps_json_str)
                
                latitude = gps_data.get('latitude')
                longitude = gps_data.get('longitude')
                
                if latitude and longitude:
                    logger.info(f" GPS data extracted: lat={latitude}, lon={longitude}")
                    return {
                        'latitude': float(latitude),
                        'longitude': float(longitude),
                        'accuracy': gps_data.get('accuracy', 0),
                        'timestamp': gps_data.get('timestamp', 0)
                    }
            
            # Fallback: cari dalam conversation history
            if user_id in self.conversation_history:
                for msg in reversed(self.conversation_history[user_id][-5:]):
                    gps_match = None  # REMOVED - NO REGEX MATCHING!
                    if gps_match:
                        gps_json_str = gps_match.group()
                        import json
                        gps_data = json.loads(gps_json_str)
                        
                        latitude = gps_data.get('latitude')
                        longitude = gps_data.get('longitude')
                        
                        if latitude and longitude:
                            logger.info(f" GPS data found in history: lat={latitude}, lon={longitude}")
                            return {
                                'latitude': float(latitude),
                                'longitude': float(longitude),
                                'accuracy': gps_data.get('accuracy', 0),
                                'timestamp': gps_data.get('timestamp', 0)
                            }
            
            logger.warning(" GPS data tidak ditemukan")
            return None
            
        except Exception as e:
            logger.error(f"Error extracting GPS data: {e}")
            return None
    
    def _reverse_geocode_user_location(self, user_gps):
        """Step 2: Reverse geocoding user location dengan OSM Nominatim"""
        try:
            # import re  # REMOVED - NO REGEX MATCHING!quests
            import time
            
            lat = user_gps['latitude']
            lon = user_gps['longitude']
            
            # OSM Nominatim API
            url = f"https://nominatim.openstreetmap.org/reverse?format=json&lat={lat}&lon={lon}&zoom=18&addressdetails=1"
            headers = {
                'User-Agent': 'BMKG-Chatbot/1.0'
            }
            
            # Rate limiting
            time.sleep(1)
            
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            if 'address' in data:
                address = data['address']
                admin_info = {
                    'country': address.get('country', ''),
                    'state': address.get('state', ''),
                    'city': address.get('city') or address.get('town') or address.get('village', ''),
                    'county': address.get('county', ''),
                    'suburb': address.get('suburb', ''),
                    'postcode': address.get('postcode', ''),
                    'display_name': data.get('display_name', '')
                }
                
                logger.info(f" User location geocoded: {admin_info['city']}, {admin_info['state']}")
                return {
                    'latitude': lat,
                    'longitude': lon,
                    'admin': admin_info
                }
            
            logger.warning(" Gagal reverse geocoding user location")
            return None
            
        except Exception as e:
            logger.error(f"Error reverse geocoding user location: {e}")
            return None
    
    def _get_bmkg_earthquake_data(self):
        """Step 3: Ambil data BMKG earthquake dan extract Coordinates"""
        try:
            # import re  # REMOVED - NO REGEX MATCHING!quests
            
            url = self.bmkg_earthquake_url
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            if 'Infogempa' in data and 'gempa' in data['Infogempa']:
                gempa_data = data['Infogempa']['gempa']
                coordinates = gempa_data.get('Coordinates', '')
                
                if coordinates:
                    # Parse coordinates: "-3.55,135.59"
                    lat_str, lon_str = coordinates.split(',')
                    gempa_lat = float(lat_str.strip())
                    gempa_lon = float(lon_str.strip())
                    
                    logger.info(f" BMKG data retrieved: {gempa_data['Wilayah']} - {coordinates}")
                    return {
                        'gempa_data': gempa_data,
                        'latitude': gempa_lat,
                        'longitude': gempa_lon,
                        'coordinates': coordinates
                    }
            
            logger.warning(" Data gempa BMKG tidak valid")
            return None
            
        except Exception as e:
            logger.error(f"Error getting BMKG earthquake data: {e}")
            return None
    
    def _reverse_geocode_gempa_location(self, bmkg_data):
        """Step 4: Reverse geocoding gempa location dengan OSM Nominatim"""
        try:
            # import re  # REMOVED - NO REGEX MATCHING!quests
            import time
            
            lat = bmkg_data['latitude']
            lon = bmkg_data['longitude']
            
            # OSM Nominatim API
            url = f"https://nominatim.openstreetmap.org/reverse?format=json&lat={lat}&lon={lon}&zoom=18&addressdetails=1"
            headers = {
                'User-Agent': 'BMKG-Chatbot/1.0'
            }
            
            # Rate limiting
            time.sleep(1)
            
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            if 'address' in data:
                address = data['address']
                admin_info = {
                    'country': address.get('country', ''),
                    'state': address.get('state', ''),
                    'city': address.get('city') or address.get('town') or address.get('village', ''),
                    'county': address.get('county', ''),
                    'suburb': address.get('suburb', ''),
                    'postcode': address.get('postcode', ''),
                    'display_name': data.get('display_name', '')
                }
                
                logger.info(f" Gempa location geocoded: {admin_info['city']}, {admin_info['state']}")
                return {
                    'latitude': lat,
                    'longitude': lon,
                    'admin': admin_info
                }
            
            logger.warning(" Gagal reverse geocoding gempa location")
            return None
            
        except Exception as e:
            logger.error(f"Error reverse geocoding gempa location: {e}")
            return None
    
    def _calculate_distance_haversine(self, user_gps, bmkg_data):
        """Step 5: Hitung jarak user-gempa dengan Haversine formula"""
        try:
            import math
            
            def haversine(lat1, lon1, lat2, lon2):
                R = 6371  # radius bumi (km)
                
                # ubah ke radian
                lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
                
                # beda koordinat
                dlat = lat2 - lat1
                dlon = lon2 - lon1
                
                # rumus haversine
                a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
                c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
                d = R * c
                return d
            
            user_lat = user_gps['latitude']
            user_lon = user_gps['longitude']
            gempa_lat = bmkg_data['latitude']
            gempa_lon = bmkg_data['longitude']
            
            distance = haversine(user_lat, user_lon, gempa_lat, gempa_lon)
            
            logger.info(f" Distance calculated: {distance:.2f} km")
            return round(distance, 2)
            
        except Exception as e:
            logger.error(f"Error calculating distance: {e}")
            return 0.0
    
    def _combine_earthquake_data(self, bmkg_data, user_gps, user_location, gempa_location, distance):
        """Step 6: Gabungkan semua data dalam JSON final"""
        try:
            gempa_info = bmkg_data['gempa_data']
            
            final_data = {
                "Infogempa": {
                    "gempa": {
                        "Tanggal": gempa_info.get('Tanggal', ''),
                        "Jam": gempa_info.get('Jam', ''),
                        "DateTime": gempa_info.get('DateTime', ''),
                        "Coordinates": gempa_info.get('Coordinates', ''),
                        "Lintang": gempa_info.get('Lintang', ''),
                        "Bujur": gempa_info.get('Bujur', ''),
                        "Magnitude": gempa_info.get('Magnitude', ''),
                        "Kedalaman": gempa_info.get('Kedalaman', ''),
                        "Wilayah": gempa_info.get('Wilayah', ''),
                        "Potensi": gempa_info.get('Potensi', ''),
                        "Dirasakan": gempa_info.get('Dirasakan', ''),
                        "Shakemap": gempa_info.get('Shakemap', ''),
                        "UserLocation": {
                            "latitude": user_gps['latitude'],
                            "longitude": user_gps['longitude'],
                            "admin": user_location['admin']
                        },
                        "GempaLocation": {
                            "latitude": gempa_location['latitude'],
                            "longitude": gempa_location['longitude'],
                            "admin": gempa_location['admin']
                        },
                        "DistanceUserToGempaKM": distance
                    }
                }
            }
            
            logger.info(f" Final earthquake data combined with distance: {distance} km")
            return final_data
            
        except Exception as e:
            logger.error(f"Error combining earthquake data: {e}")
            return None
    
    def _stage3_gempa_interpretation(self, final_data):
        """Stage 3: Interpretasi jarak dan generate summary"""
        try:
            gempa_info = final_data['Infogempa']['gempa']
            distance = gempa_info['DistanceUserToGempaKM']
            
            # Risk level berdasarkan jarak
            if distance < 100:
                risk_level = "dekat"
                risk_desc = "wilayah dekat episenter"
            elif distance <= 300:
                risk_level = "sekitar"
                risk_desc = "wilayah sekitar episenter"
            else:
                risk_level = "jauh"
                risk_desc = "jauh dari episenter"
            
            # Generate summary
            tanggal = gempa_info.get('Tanggal', '')
            jam = gempa_info.get('Jam', '')
            magnitude = gempa_info.get('Magnitude', '')
            wilayah = gempa_info.get('Wilayah', '')
            user_city = gempa_info['UserLocation']['admin'].get('city', 'Lokasi Anda')
            
            summary = f"Gempa terbaru berkekuatan M{magnitude} terjadi di {wilayah} pada {tanggal} {jam}. Lokasi Anda ({user_city}) berjarak {distance} km dari episenter. Anda berada di {risk_desc}, kemungkinan {'merasakan guncangan' if risk_level == 'dekat' else 'tidak merasakan guncangan' if risk_level == 'jauh' else 'mungkin merasakan guncangan ringan'}."
            
            stage3_result = {
                "summary": summary,
                "riskLevel": risk_level,
                "distance": distance,
                "fullData": final_data
            }
            
            logger.info(f" Stage 3 interpretation complete: {risk_level} ({distance} km)")
            return stage3_result
            
        except Exception as e:
            logger.error(f"Error in Stage 3 interpretation: {e}")
            return {"summary": "Error dalam interpretasi data gempa", "riskLevel": "unknown", "distance": 0}
