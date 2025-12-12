#!/usr/bin/env python3
"""Smart Location Handler untuk deteksi lokasi user hingga tingkat kecamatan"""

import requests
import json
import logging
# import re  # REMOVED - NO REGEX MATCHING!
import time
from typing import Dict, Optional, List, Tuple
from datetime import datetime

logger = logging.getLogger(__name__)

class SmartLocationHandler:
    """Handler canggih untuk deteksi lokasi user hingga tingkat kecamatan"""
    
    def __init__(self):
        self.geocoding_api_url = "https://nominatim.openstreetmap.org/reverse"
        self.forward_geocoding_url = "https://nominatim.openstreetmap.org/search"
        self.bmkg_api_url = "https://api.bmkg.go.id/publik/prakiraan-cuaca"
        self.kode_wilayah_file = "Kode_wilayah.csv"
        self.kode_wilayah_cache = {}
        self.location_cache = {}
        self.load_kode_wilayah()
    
    def load_kode_wilayah(self):
        """Load kode wilayah dari file dengan format yang benar"""
        try:
            with open(self.kode_wilayah_file, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#'):
                        # Format: kode_wilayah, nama_wilayah, provinsi, kabupaten, kecamatan
                        parts = line.split('\t')
                        if len(parts) >= 5:
                            kode = parts[0].strip()
                            nama = parts[1].strip()
                            provinsi = parts[2].strip()
                            kabupaten = parts[3].strip()
                            kecamatan = parts[4].strip()
                            
                            # Simpan dengan multiple keys untuk pencarian yang fleksibel
                            self.kode_wilayah_cache[nama.lower()] = {
                                'kode': kode,
                                'nama': nama,
                                'provinsi': provinsi,
                                'kabupaten': kabupaten,
                                'kecamatan': kecamatan
                            }
                            
                            # Simpan juga dengan nama provinsi, kabupaten, kecamatan
                            if provinsi:
                                self.kode_wilayah_cache[provinsi.lower()] = {
                                    'kode': kode,
                                    'nama': nama,
                                    'provinsi': provinsi,
                                    'kabupaten': kabupaten,
                                    'kecamatan': kecamatan
                                }
                            
                            if kabupaten:
                                self.kode_wilayah_cache[kabupaten.lower()] = {
                                    'kode': kode,
                                    'nama': nama,
                                    'provinsi': provinsi,
                                    'kabupaten': kabupaten,
                                    'kecamatan': kecamatan
                                }
                            
                            if kecamatan:
                                self.kode_wilayah_cache[kecamatan.lower()] = {
                                    'kode': kode,
                                    'nama': nama,
                                    'provinsi': provinsi,
                                    'kabupaten': kabupaten,
                                    'kecamatan': kecamatan
                                }
            
            logger.info(f"Loaded {len(self.kode_wilayah_cache)} kode wilayah entries")
            
        except Exception as e:
            logger.error(f"Error loading kode wilayah: {e}")
    
    def get_user_location_from_coordinates(self, latitude: float, longitude: float, accuracy: Optional[float] = None) -> Dict:
        """Dapatkan lokasi user dari koordinat GPS hingga tingkat kecamatan"""
        try:
            # Check cache first
            cache_key = f"{latitude:.4f}_{longitude:.4f}"
            if cache_key in self.location_cache:
                logger.info(f"Using cached location for coordinates: {latitude}, {longitude}")
                return self.location_cache[cache_key]
            
            logger.info(f"Getting location from coordinates: {latitude}, {longitude}")
            
            # Reverse geocoding dengan Nominatim
            params = {
                'lat': latitude,
                'lon': longitude,
                'format': 'json',
                'accept-language': 'id',
                'addressdetails': 1,
                'zoom': 10  # Level detail yang lebih tinggi
            }
            
            headers = {
                'User-Agent': 'BMKG-Chatbot/1.0'
            }
            
            response = requests.get(
                self.geocoding_api_url,
                params=params,
                headers=headers,
                timeout=15
            )
            
            if response.status_code == 200:
                data = response.json()
                address = data.get('address', {})
                
                # Extract informasi lokasi dengan prioritas
                location_info = self._extract_location_details(address, data.get('display_name', ''))
                
                # Tambahkan koordinat dan accuracy
                location_info.update({
                    'latitude': latitude,
                    'longitude': longitude,
                    'accuracy': accuracy,
                    'source': 'gps_reverse_geocoding',
                    'timestamp': datetime.now().isoformat()
                })
                
                # Cache hasil
                self.location_cache[cache_key] = location_info
                
                logger.info(f"Location extracted: {location_info.get('kecamatan', 'N/A')}, {location_info.get('kabupaten', 'N/A')}, {location_info.get('provinsi', 'N/A')}")
                return location_info
            else:
                logger.warning(f"Reverse geocoding failed: HTTP {response.status_code}")
                return self._get_fallback_location(latitude, longitude, accuracy)
                
        except Exception as e:
            logger.error(f"Error getting user location from coordinates: {e}")
            return self._get_fallback_location(latitude, longitude, accuracy)
    
    def _extract_location_details(self, address: Dict, display_name: str) -> Dict:
        """Extract detail lokasi dari response Nominatim"""
        try:
            # Mapping field Nominatim ke field yang kita butuhkan
            field_mapping = {
                'state': 'provinsi',
                'province': 'provinsi',
                'county': 'kabupaten',
                'city': 'kabupaten',
                'municipality': 'kabupaten',
                'city_district': 'kecamatan',
                'suburb': 'kecamatan',
                'district': 'kecamatan',
                'village': 'kecamatan',
                'neighbourhood': 'kecamatan',
                'town': 'kabupaten',
                'hamlet': 'kecamatan'
            }
            
            location_info = {
                'provinsi': None,
                'kabupaten': None,
                'kecamatan': None,
                'kelurahan': None,
                'full_address': display_name
            }
            
            # Extract berdasarkan field mapping
            for nominatim_field, our_field in field_mapping.items():
                if nominatim_field in address and address[nominatim_field]:
                    value = address[nominatim_field].strip()
                    if value and value not in ['Indonesia', 'ID']:
                        location_info[our_field] = value
            
            # Jika ada field yang kosong, coba extract dari display_name
            if not location_info['provinsi'] or not location_info['kabupaten']:
                self._extract_from_display_name(display_name, location_info)
            
            # Normalisasi nama lokasi
            for field in ['provinsi', 'kabupaten', 'kecamatan', 'kelurahan']:
                if location_info[field]:
                    location_info[field] = self._normalize_location_name(location_info[field])
            
            return location_info
            
        except Exception as e:
            logger.error(f"Error extracting location details: {e}")
            return {
                'provinsi': 'Tidak diketahui',
                'kabupaten': 'Tidak diketahui',
                'kecamatan': 'Tidak diketahui',
                'kelurahan': 'Tidak diketahui',
                'full_address': display_name
            }
    
    def _extract_from_display_name(self, display_name: str, location_info: Dict):
        """Extract lokasi dari display_name jika field address kosong"""
        try:
            # Split display_name dan cari bagian yang relevan
            parts = display_name.split(', ')
            
            for part in parts:
                part = part.strip()
                if not part or part in ['Indonesia', 'ID']:
                    continue
                
                # Coba tentukan level berdasarkan konteks
                if 'Provinsi' in part or 'provinsi' in part.lower():
                    if not location_info['provinsi']:
                        location_info['provinsi'] = part.replace('Provinsi ', '').replace('provinsi ', '')
                elif 'Kabupaten' in part or 'kabupaten' in part.lower():
                    if not location_info['kabupaten']:
                        location_info['kabupaten'] = part.replace('Kabupaten ', '').replace('kabupaten ', '')
                elif 'Kota' in part or 'kota' in part.lower():
                    if not location_info['kabupaten']:
                        location_info['kabupaten'] = part.replace('Kota ', '').replace('kota ', '')
                elif 'Kecamatan' in part or 'kecamatan' in part.lower():
                    if not location_info['kecamatan']:
                        location_info['kecamatan'] = part.replace('Kecamatan ', '').replace('kecamatan ', '')
                elif 'Kelurahan' in part or 'kelurahan' in part.lower():
                    if not location_info['kelurahan']:
                        location_info['kelurahan'] = part.replace('Kelurahan ', '').replace('kelurahan ', '')
                elif 'Desa' in part or 'desa' in part.lower():
                    if not location_info['kelurahan']:
                        location_info['kelurahan'] = part.replace('Desa ', '').replace('desa ', '')
            
        except Exception as e:
            logger.error(f"Error extracting from display name: {e}")
    
    def _normalize_location_name(self, name: str) -> str:
        """Normalisasi nama lokasi"""
        if not name:
            return name
        
        # Hapus kata-kata umum
        common_words = ['Provinsi', 'provinsi', 'Kabupaten', 'kabupaten', 'Kota', 'kota', 
                       'Kecamatan', 'kecamatan', 'Kelurahan', 'kelurahan', 'Desa', 'desa']
        
        normalized = name
        for word in common_words:
            normalized = normalized.replace(word, '').strip()
        
        return normalized
    
    def _get_fallback_location(self, latitude: float, longitude: float, accuracy: Optional[float]) -> Dict:
        """Fallback location jika reverse geocoding gagal"""
        return {
            'provinsi': 'Tidak diketahui',
            'kabupaten': 'Tidak diketahui',
            'kecamatan': 'Tidak diketahui',
            'kelurahan': 'Tidak diketahui',
            'latitude': latitude,
            'longitude': longitude,
            'accuracy': accuracy,
            'source': 'fallback',
            'timestamp': datetime.now().isoformat(),
            'full_address': f"Koordinat: {latitude}, {longitude}"
        }
    
    def find_kode_wilayah(self, location_name: str) -> Optional[Dict]:
        """Cari kode wilayah berdasarkan nama lokasi"""
        try:
            if not location_name:
                return None
            
            # Normalisasi nama lokasi
            normalized_name = self._normalize_location_name(location_name).lower()
            
            # Cari exact match
            if normalized_name in self.kode_wilayah_cache:
                return self.kode_wilayah_cache[normalized_name]
            
            # Cari partial match
            for key, value in self.kode_wilayah_cache.items():
                if (normalized_name in key or key in normalized_name or
                    any(word in key for word in normalized_name.split()) or
                    any(word in normalized_name for word in key.split())):
                    logger.info(f"Found kode wilayah by partial match: {key} -> {value['kode']}")
                    return value
            
            # Cari berdasarkan nama yang mirip
            for key, value in self.kode_wilayah_cache.items():
                if self._calculate_similarity(normalized_name, key) > 0.7:
                    logger.info(f"Found kode wilayah by similarity: {key} -> {value['kode']}")
                    return value
            
            return None
            
        except Exception as e:
            logger.error(f"Error finding kode wilayah: {e}")
            return None
    
    def _calculate_similarity(self, str1: str, str2: str) -> float:
        """Hitung similarity antara dua string"""
        try:
            if not str1 or not str2:
                return 0.0
            
            # Simple similarity calculation
            str1_words = set(str1.split())
            str2_words = set(str2.split())
            
            if not str1_words or not str2_words:
                return 0.0
            
            intersection = len(str1_words.intersection(str2_words))
            union = len(str1_words.union(str2_words))
            
            return intersection / union if union > 0 else 0.0
            
        except Exception as e:
            logger.error(f"Error calculating similarity: {e}")
            return 0.0
    
    def get_location_code(self, location_name: str) -> Dict:
        """Dapatkan kode wilayah BMKG berdasarkan nama lokasi"""
        try:
            # Cari kode wilayah
            kode_data = self.find_kode_wilayah(location_name)
            
            if kode_data:
                return {
                    'kode_wilayah': kode_data['kode'],
                    'nama_wilayah': kode_data['nama'],
                    'provinsi': kode_data['provinsi'],
                    'kabupaten': kode_data['kabupaten'],
                    'kecamatan': kode_data['kecamatan']
                }
            else:
                # Jika tidak ditemukan, coba dengan AI-based search
                ai_location = self._ai_based_location_search(location_name)
                if ai_location:
                    return ai_location
                
                return {
                    'kode_wilayah': None,
                    'nama_wilayah': location_name,
                    'provinsi': None,
                    'kabupaten': None,
                    'kecamatan': None
                }
                
        except Exception as e:
            logger.error(f"Error getting location code: {e}")
            return {
                'kode_wilayah': None,
                'nama_wilayah': location_name,
                'provinsi': None,
                'kabupaten': None,
                'kecamatan': None
            }
    
    def _ai_based_location_search(self, location_name: str) -> Optional[Dict]:
        """AI-based location search untuk lokasi yang tidak ada di database"""
        try:
            # Implementasi AI search bisa ditambahkan di sini
            # Untuk sementara, return None
            return None
        except Exception as e:
            logger.error(f"AI-based location search failed: {e}")
            return None
    
    def get_weather_by_location(self, location_name: str, user_coordinates: Optional[Dict] = None) -> Dict:
        """Dapatkan cuaca berdasarkan nama lokasi atau koordinat"""
        try:
            if user_coordinates and user_coordinates.get('latitude') and user_coordinates.get('longitude'):
                # Gunakan koordinat GPS
                location_info = self.get_user_location_from_coordinates(
                    user_coordinates['latitude'],
                    user_coordinates['longitude'],
                    user_coordinates.get('accuracy')
                )
                
                # Cari kode wilayah berdasarkan info lokasi
                kode_data = self.find_kode_wilayah(location_info.get('kabupaten') or location_info.get('kecamatan'))
                
                if kode_data:
                    return {
                        'success': True,
                        'location_info': location_info,
                        'kode_wilayah': kode_data['kode'],
                        'source': 'gps_coordinates'
                    }
            
            # Jika tidak ada koordinat atau gagal, gunakan nama lokasi
            kode_data = self.find_kode_wilayah(location_name)
            
            if kode_data:
                return {
                    'success': True,
                    'location_info': {
                        'provinsi': kode_data['provinsi'],
                        'kabupaten': kode_data['kabupaten'],
                        'kecamatan': kode_data['kecamatan']
                    },
                    'kode_wilayah': kode_data['kode'],
                    'source': 'location_name'
                }
            
            return {
                'success': False,
                'error': f'Lokasi "{location_name}" tidak ditemukan dalam database BMKG'
            }
            
        except Exception as e:
            logger.error(f"Error getting weather by location: {e}")
            return {
                'success': False,
                'error': f'Terjadi kesalahan: {str(e)}'
            }
