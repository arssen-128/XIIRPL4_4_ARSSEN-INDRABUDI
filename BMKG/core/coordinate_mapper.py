#!/usr/bin/env python3
"""
Coordinate Mapper - Direct mapping koordinat GPS ke kode wilayah
Menggunakan database Kode_wilayah.csv untuk akurasi maksimal
"""

import logging
import math
import json
from typing import Dict, Optional, List, Tuple

logger = logging.getLogger(__name__)

class CoordinateMapper:
    """Direct mapping koordinat GPS ke kode wilayah dari database lokal"""
    
    def __init__(self, kode_wilayah_file="Kode_wilayah.csv"):
        self.kode_wilayah_file = kode_wilayah_file
        self.wilayah_database = {}
        self.coordinate_mapping = {}
        self.load_wilayah_database()
        self.create_coordinate_mapping()
    
    def load_wilayah_database(self):
        """Load database kode wilayah dari file txt"""
        try:
            with open(self.kode_wilayah_file, 'r', encoding='utf-8') as f:
                for line_num, line in enumerate(f, 1):
                    line = line.strip()
                    if line and ',' in line:
                        parts = line.split(',', 1)
                        if len(parts) >= 2:
                            kode = parts[0].strip()
                            nama = parts[1].strip()
                            
                            # Parse hierarki wilayah
                            kode_parts = kode.split('.')
                            level = len(kode_parts)
                            
                            self.wilayah_database[kode] = {
                                'kode': kode,
                                'nama': nama,
                                'level': level,
                                'provinsi': None,
                                'kabupaten': None,
                                'kecamatan': None,
                                'kelurahan': None
                            }
                            
                            # Set hierarki berdasarkan level
                            if level == 1:  # Provinsi
                                self.wilayah_database[kode]['provinsi'] = nama
                            elif level == 2:  # Kabupaten
                                self.wilayah_database[kode]['kabupaten'] = nama
                                # Cari provinsi parent
                                prov_kode = kode_parts[0]
                                if prov_kode in self.wilayah_database:
                                    self.wilayah_database[kode]['provinsi'] = self.wilayah_database[prov_kode]['nama']
                            elif level == 3:  # Kecamatan
                                self.wilayah_database[kode]['kecamatan'] = nama
                                # Cari parent
                                prov_kode = kode_parts[0]
                                kab_kode = f"{kode_parts[0]}.{kode_parts[1]}"
                                if prov_kode in self.wilayah_database:
                                    self.wilayah_database[kode]['provinsi'] = self.wilayah_database[prov_kode]['nama']
                                if kab_kode in self.wilayah_database:
                                    self.wilayah_database[kode]['kabupaten'] = self.wilayah_database[kab_kode]['nama']
                            elif level == 4:  # Kelurahan/Desa
                                self.wilayah_database[kode]['kelurahan'] = nama
                                # Cari parent
                                prov_kode = kode_parts[0]
                                kab_kode = f"{kode_parts[0]}.{kode_parts[1]}"
                                kec_kode = f"{kode_parts[0]}.{kode_parts[1]}.{kode_parts[2]}"
                                if prov_kode in self.wilayah_database:
                                    self.wilayah_database[kode]['provinsi'] = self.wilayah_database[prov_kode]['nama']
                                if kab_kode in self.wilayah_database:
                                    self.wilayah_database[kode]['kabupaten'] = self.wilayah_database[kab_kode]['nama']
                                if kec_kode in self.wilayah_database:
                                    self.wilayah_database[kode]['kecamatan'] = self.wilayah_database[kec_kode]['nama']
            
            logger.info(f"Loaded {len(self.wilayah_database)} kode wilayah from database")
            
        except Exception as e:
            logger.error(f"Error loading wilayah database: {e}")
    
    def create_coordinate_mapping(self):
        """Buat mapping koordinat untuk area-area utama Indonesia"""
        try:
            # Mapping koordinat berdasarkan area geografis Indonesia
            # Data ini diambil dari koordinat pusat kota/kabupaten utama
            self.coordinate_mapping = {
                # DKI Jakarta
                "jakarta": {
                    "bounds": {"lat_min": -6.35, "lat_max": -6.05, "lng_min": 106.7, "lng_max": 107.0},
                    "kode_candidates": [
                        "31.71.03.1005",  # Gunung Sahari Selatan (prioritize - more accurate)
                        "31.71.02.1004",  # Gunung Sahari Utara
                        "31.71.01.1001",  # Gambir
                        "31.71.02.1001",  # Tanah Abang  
                        "31.72.01.1001",  # Sawah Besar
                        "31.73.01.1001",  # Menteng
                        "31.74.01.1001",  # Senen
                    ]
                },
                
                # Bekasi
                "bekasi": {
                    "bounds": {"lat_min": -6.35, "lat_max": -6.15, "lng_min": 107.0, "lng_max": 107.3},
                    "kode_candidates": [
                        "32.75.01.1001",  # Bekasijaya (Bekasi Timur)
                        "32.75.02.1001",  # Bintara (Bekasi Barat)
                        "32.75.03.1001",  # Bekasi Utara
                        "32.75.04.1001",  # Bekasi Selatan
                    ]
                },
                
                # Bandung
                "bandung": {
                    "bounds": {"lat_min": -7.0, "lat_max": -6.8, "lng_min": 107.5, "lng_max": 107.8},
                    "kode_candidates": [
                        "32.73.01.1001",  # Cibeunying Kaler
                        "32.73.02.1001",  # Cibeunying Kidul
                        "32.73.03.1001",  # Coblong
                        "32.73.04.1001",  # Andir
                    ]
                },
                
                # Bogor
                "bogor": {
                    "bounds": {"lat_min": -6.7, "lat_max": -6.5, "lng_min": 106.7, "lng_max": 107.0},
                    "kode_candidates": [
                        "32.71.01.1001",  # Bogor Tengah
                        "32.71.02.1001",  # Bogor Utara
                        "32.71.03.1001",  # Bogor Selatan
                    ]
                },
                
                # Depok
                "depok": {
                    "bounds": {"lat_min": -6.5, "lat_max": -6.3, "lng_min": 106.7, "lng_max": 106.9},
                    "kode_candidates": [
                        "32.76.01.1001",  # Pancoran Mas
                        "32.76.02.1001",  # Cimanggis
                        "32.76.03.1001",  # Sawangan
                    ]
                },
                
                # Surabaya
                "surabaya": {
                    "bounds": {"lat_min": -7.4, "lat_max": -7.1, "lng_min": 112.6, "lng_max": 112.9},
                    "kode_candidates": [
                        "35.78.01.1001",  # Karang Pilang
                        "35.78.02.1001",  # Wonocolo
                        "35.78.03.1001",  # Rungkut
                        "35.78.04.1001",  # Wonokromo
                    ]
                },
                
                # Semarang
                "semarang": {
                    "bounds": {"lat_min": -7.1, "lat_max": -6.9, "lng_min": 110.3, "lng_max": 110.5},
                    "kode_candidates": [
                        "33.74.01.1001",  # Semarang Tengah
                        "33.74.02.1001",  # Semarang Utara
                        "33.74.03.1001",  # Semarang Timur
                    ]
                },
                
                # Yogyakarta
                "yogyakarta": {
                    "bounds": {"lat_min": -8.0, "lat_max": -7.7, "lng_min": 110.3, "lng_max": 110.5},
                    "kode_candidates": [
                        "34.71.01.1001",  # Danurejan
                        "34.71.02.1001",  # Gedongtengen
                        "34.71.03.1001",  # Gondomanan
                    ]
                },
                
                # Default fallback untuk area lain
                "default": {
                    "bounds": {"lat_min": -90, "lat_max": 90, "lng_min": -180, "lng_max": 180},
                    "kode_candidates": [
                        "32.75.01.1001",  # Bekasi sebagai default (lebih umum untuk Jabodetabek)
                    ]
                }
            }
            
            logger.info(f"Created coordinate mapping for {len(self.coordinate_mapping)} areas")
            
        except Exception as e:
            logger.error(f"Error creating coordinate mapping: {e}")
    
    def find_kode_wilayah_by_coordinates(self, latitude: float, longitude: float) -> Optional[Dict]:
        """Cari kode wilayah berdasarkan koordinat GPS"""
        try:
            logger.info(f"[CoordinateMapper] Finding kode wilayah for coordinates: {latitude}, {longitude}")
            
            # Cari area yang cocok dengan koordinat
            for area_name, area_data in self.coordinate_mapping.items():
                bounds = area_data["bounds"]
                
                if (bounds["lat_min"] <= latitude <= bounds["lat_max"] and 
                    bounds["lng_min"] <= longitude <= bounds["lng_max"]):
                    
                    # Ambil kode wilayah pertama yang valid
                    for kode_candidate in area_data["kode_candidates"]:
                        if kode_candidate in self.wilayah_database:
                            wilayah_info = self.wilayah_database[kode_candidate]
                            
                            result = {
                                "kode_wilayah": kode_candidate,
                                "nama_wilayah": wilayah_info.get('kelurahan') or wilayah_info.get('nama'),
                                "provinsi": wilayah_info.get('provinsi'),
                                "kabupaten": wilayah_info.get('kabupaten'), 
                                "kecamatan": wilayah_info.get('kecamatan'),
                                "kelurahan": wilayah_info.get('kelurahan'),
                                "area_detected": area_name,
                                "confidence": 0.9,
                                "source": "coordinate_mapper",
                                "reasoning": f"Direct mapping untuk area {area_name}"
                            }
                            
                            logger.info(f"[CoordinateMapper] Found match: {area_name} -> {kode_candidate}")
                            return result
            
            # Jika tidak ada yang cocok, pakai default
            default_kode = self.coordinate_mapping["default"]["kode_candidates"][0]
            if default_kode in self.wilayah_database:
                wilayah_info = self.wilayah_database[default_kode]
                
                result = {
                    "kode_wilayah": default_kode,
                    "nama_wilayah": wilayah_info.get('kelurahan') or wilayah_info.get('nama'),
                    "provinsi": wilayah_info.get('provinsi'),
                    "kabupaten": wilayah_info.get('kabupaten'),
                    "kecamatan": wilayah_info.get('kecamatan'),
                    "kelurahan": wilayah_info.get('kelurahan'),
                    "area_detected": "default",
                    "confidence": 0.7,
                    "source": "coordinate_mapper",
                    "reasoning": f"Default fallback untuk koordinat {latitude}, {longitude}"
                }
                
                logger.info(f"[CoordinateMapper] Using default: {default_kode}")
                return result
            
            return None
            
        except Exception as e:
            logger.error(f"Error finding kode wilayah by coordinates: {e}")
            return None
    
    def search_kode_by_name(self, location_name: str) -> Optional[Dict]:
        """Cari kode wilayah berdasarkan nama lokasi"""
        try:
            location_name_lower = location_name.lower().strip()
            
            # ENHANCED: Smart fuzzy matching untuk kota-kota besar
            fuzzy_city_mapping = {
                # Jakarta variations
                "jakarta": ["jakarta", "dki jakarta", "kota adm. jakarta"],
                "jakarta pusat": ["jakarta pusat", "kota adm. jakarta pusat", "jakpus"],
                "jakarta selatan": ["jakarta selatan", "kota adm. jakarta selatan", "jaksel"],
                "jakarta timur": ["jakarta timur", "kota adm. jakarta timur", "jaktim"],
                "jakarta barat": ["jakarta barat", "kota adm. jakarta barat", "jakbar"],
                "jakarta utara": ["jakarta utara", "kota adm. jakarta utara", "jakut"],
                
                # Bekasi variations
                "bekasi": ["bekasi", "kota bekasi", "kabupaten bekasi"],
                "bekasi timur": ["bekasi timur"],
                "bekasi barat": ["bekasi barat"],
                "bekasi selatan": ["bekasi selatan"],
                "bekasi utara": ["bekasi utara"],
                
                # Bandung variations
                "bandung": ["bandung", "kota bandung", "kabupaten bandung"],
                
                # Surabaya variations  
                "surabaya": ["surabaya", "kota surabaya"],
                
                # Semarang variations
                "semarang": ["semarang", "kota semarang"],
                
                # Yogyakarta variations
                "yogyakarta": ["yogyakarta", "kota yogyakarta", "jogja", "yogya"],
                
                # Banten variations
                "serang": ["serang", "kota serang"],
                "tangerang": ["tangerang", "kota tangerang"],
                "cilegon": ["cilegon", "kota cilegon"],
                
                # Jawa Barat variations
                "sumedang": ["sumedang", "kabupaten sumedang", "kab sumedang"],
                "tasikmalaya": ["tasikmalaya", "kota tasikmalaya", "kabupaten tasikmalaya"],
                "cirebon": ["cirebon", "kota cirebon", "kabupaten cirebon"],
                "bogor": ["bogor", "kota bogor", "kabupaten bogor"],
                "depok": ["depok", "kota depok"],
                
                # Jawa Tengah variations
                "solo": ["solo", "surakarta", "kota surakarta"],
                "magelang": ["magelang", "kota magelang", "kabupaten magelang"],
                
                # Jawa Timur variations
                "malang": ["malang", "kota malang", "kabupaten malang"],
                "kediri": ["kediri", "kota kediri", "kabupaten kediri"]
            }
            
            # Try fuzzy matching first - COLLECT ALL MATCHES, THEN PRIORITIZE
            for canonical_name, variations in fuzzy_city_mapping.items():
                if any(var in location_name_lower for var in variations):
                    logger.info(f"[CoordinateMapper] Fuzzy match: '{location_name}' → '{canonical_name}'")
                    
                    # COLLECT all potential matches first
                    exact_city_matches = []
                    kelurahan_matches = []
                    
                    # Search for this canonical name in database
                    for kode, info in self.wilayah_database.items():
                        nama_lower = info['nama'].lower()
                        
                        # Enhanced matching for canonical name
                        if canonical_name in nama_lower or any(var in nama_lower for var in variations):
                            
                            # COLLECT PRIORITY 1: Exact match dengan kota/kabupaten besar (ADM2/ADM3)
                            if (info['level'] in [2, 3] and 
                                (nama_lower == f"kota {canonical_name}" or 
                                 nama_lower == f"kab. {canonical_name}" or
                                 nama_lower == f"kabupaten {canonical_name}")):
                                
                                # PRIORITIZE "KOTA" over "KAB/KABUPATEN"
                                priority_score = 1.0 if nama_lower.startswith("kota") else 0.9
                                
                                exact_city_matches.append({
                                    "kode_wilayah": kode,
                                    "nama_wilayah": info.get('nama'),
                                    "provinsi": info.get('provinsi'),
                                    "kabupaten": info.get('kabupaten'),
                                    "kecamatan": info.get('kecamatan'),
                                    "kelurahan": info.get('kelurahan'),
                                    "confidence": 0.95,
                                    "source": "fuzzy_city_exact_match",
                                    "reasoning": f"Exact city match: '{location_name}' → {info.get('nama')}",
                                    "priority_score": priority_score
                                })
                            
                            # COLLECT PRIORITY 2: ADM4 level (kelurahan/desa) - dengan geographic filtering
                            elif info['level'] == 4:
                                # Filter: Hindari kelurahan dengan nama kota besar di provinsi yang salah
                                provinsi_lower = info.get('provinsi', '').lower()
                                
                                # Geographic validation untuk kota-kota besar
                                city_province_mapping = {
                                    'bandung': ['jawa barat', 'jabar'],
                                    'jakarta': ['dki jakarta', 'jakarta'],
                                    'surabaya': ['jawa timur', 'jatim'],
                                    'semarang': ['jawa tengah', 'jateng'],
                                    'yogyakarta': ['di yogyakarta', 'yogya', 'jogja'],
                                    'bekasi': ['jawa barat', 'jabar'],
                                    
                                    # Banten
                                    'serang': ['banten'],
                                    'tangerang': ['banten'],
                                    'cilegon': ['banten'],
                                    
                                    # Jawa Barat
                                    'sumedang': ['jawa barat', 'jabar'],
                                    'tasikmalaya': ['jawa barat', 'jabar'],
                                    'cirebon': ['jawa barat', 'jabar'],
                                    'bogor': ['jawa barat', 'jabar'],
                                    'depok': ['jawa barat', 'jabar'],
                                    
                                    # Jawa Tengah
                                    'solo': ['jawa tengah', 'jateng'],
                                    'magelang': ['jawa tengah', 'jateng'],
                                    
                                    # Jawa Timur
                                    'malang': ['jawa timur', 'jatim'],
                                    'kediri': ['jawa timur', 'jatim']
                                }
                                
                                expected_provinces = city_province_mapping.get(canonical_name, [])
                                if expected_provinces and not any(prov in provinsi_lower for prov in expected_provinces):
                                    logger.warning(f"[CoordinateMapper] Skipping {canonical_name} match in wrong province: {info.get('provinsi')}")
                                    continue  # Skip this match, wrong province
                                
                                # City-specific kabupaten validation
                                kabupaten_lower = info.get('kabupaten', '').lower()
                                city_kabupaten_mapping = {
                                    'bandung': ['kota bandung'],
                                    'jakarta': ['kota adm. jakarta', 'jakarta'],
                                    'surabaya': ['kota surabaya', 'surabaya'],
                                    'bekasi': ['kota bekasi', 'bekasi'],
                                    'bogor': ['kota bogor', 'bogor'],
                                    'depok': ['kota depok', 'depok'],
                                    'tangerang': ['kota tangerang', 'tangerang'],
                                    'semarang': ['kota semarang', 'semarang']
                                }
                                
                                expected_kabupatens = city_kabupaten_mapping.get(canonical_name, [])
                                # Skip if wrong kabupaten for major cities
                                if expected_kabupatens and not any(exp_kab in kabupaten_lower for exp_kab in expected_kabupatens):
                                    logger.warning(f"[CoordinateMapper] Skipping {canonical_name} match in wrong kabupaten: {info.get('kabupaten', 'N/A')}")
                                    continue
                                
                                kelurahan_matches.append({
                                    "kode_wilayah": kode,
                                    "nama_wilayah": info.get('kelurahan') or info.get('nama'),
                                    "provinsi": info.get('provinsi'),
                                    "kabupaten": info.get('kabupaten'),
                                    "kecamatan": info.get('kecamatan'),
                                    "kelurahan": info.get('kelurahan'),
                                    "confidence": 0.85,
                                    "source": "fuzzy_kelurahan_match",
                                    "reasoning": f"Kelurahan match: '{location_name}' → '{canonical_name}' → {info.get('nama')}"
                                })
                    
                    # PRIORITIZE: Sort by priority_score, return best match
                    # PRIORITIZE ADM4 FOR BMKG API COMPATIBILITY
                    if kelurahan_matches:
                        # PRIORITY 1: ADM4 (kelurahan/desa) - Required for BMKG API
                        best_match = kelurahan_matches[0]  # Take first kelurahan match
                        logger.info(f"[CoordinateMapper] ADM4 match selected (BMKG API compatible): '{location_name}' → '{best_match.get('nama_wilayah')}'")
                        return best_match
                    elif exact_city_matches:
                        # PRIORITY 2: Convert ADM2/ADM3 city matches to ADM4 for BMKG API
                        exact_city_matches.sort(key=lambda x: x.get('priority_score', 0), reverse=True)
                        best_city_match = exact_city_matches[0]
                        
                        # Try to convert to ADM4 by finding first kelurahan in this city
                        city_kode = best_city_match.get('kode_wilayah')
                        city_name = best_city_match.get('nama_wilayah')
                        
                        # Find first ADM4 in this city
                        for kode, info in self.wilayah_database.items():
                            if info.get('level') == 4 and kode.startswith(city_kode):
                                logger.info(f"[CoordinateMapper] Converting ADM2/ADM3 to ADM4: '{city_name}' → '{info.get('nama')}' (BMKG API compatible)")
                                return {
                                    "kode_wilayah": kode,
                                    "nama_wilayah": info.get('nama'),
                                    "provinsi": info.get('provinsi'),
                                    "kabupaten": info.get('kabupaten'),
                                    "kecamatan": info.get('kecamatan'),
                                    "kelurahan": info.get('kelurahan'),
                                    "confidence": 0.9,
                                    "source": "city_to_adm4_conversion",
                                    "reasoning": f"Converted '{location_name}' → '{city_name}' → '{info.get('nama')}' for BMKG API compatibility"
                                }
                        
                        # Fallback: return original ADM2/ADM3 if no ADM4 found
                        logger.warning(f"[CoordinateMapper] ADM2/ADM3 match (may cause BMKG API 404): '{location_name}' → '{city_name}' (priority: {best_city_match.get('priority_score')})")
                        return best_city_match
            
            # General matching
            for kode, info in self.wilayah_database.items():
                nama_lower = info['nama'].lower()
                
                # Exact match
                if location_name_lower == nama_lower:
                    
                    # Prioritaskan level 4 (kelurahan/desa)
                    if info['level'] == 4:
                        return {
                            "kode_wilayah": kode,
                            "nama_wilayah": info.get('kelurahan') or info.get('nama'),
                            "provinsi": info.get('provinsi'),
                            "kabupaten": info.get('kabupaten'),
                            "kecamatan": info.get('kecamatan'),
                            "kelurahan": info.get('kelurahan'),
                            "confidence": 0.8,
                            "source": "name_search",
                            "reasoning": f"Name match untuk '{location_name}'"
                        }
            
            return None
            
        except Exception as e:
            logger.error(f"Error searching kode by name: {e}")
            return None
    
    def get_wilayah_info(self, kode_wilayah: str) -> Optional[Dict]:
        """Get informasi lengkap wilayah berdasarkan kode"""
        try:
            if kode_wilayah in self.wilayah_database:
                return self.wilayah_database[kode_wilayah]
            return None
        except Exception as e:
            logger.error(f"Error getting wilayah info: {e}")
            return None
