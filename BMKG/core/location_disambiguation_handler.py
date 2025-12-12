#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Location Disambiguation System untuk Multiple Locations
"""

import json
import time
import requests
from typing import List, Dict, Any, Optional

class LocationDisambiguationSystem:
    """Sistem untuk menangani multiple locations dengan nama yang sama"""
    
    def __init__(self):
        self.multiple_locations_db = self._load_multiple_locations_db()
        self.valid_codes_cache = {}  # Cache untuk kode wilayah yang valid
    
    def validate_bmkg_code(self, code: str) -> bool:
        """Validasi kode wilayah BMKG dengan API call"""
        if not code or code in self.valid_codes_cache:
            return self.valid_codes_cache.get(code, False)
        
        try:
            # Test BMKG API dengan kode wilayah
            url = f"https://data.bmkg.go.id/DataMKG/MEWS/DigitalForecast/DigitalForecast-{code}.xml"
            response = requests.get(url, timeout=5)
            
            is_valid = response.status_code == 200
            self.valid_codes_cache[code] = is_valid
            
            if is_valid:
                print(f"✅ Kode wilayah {code} VALID")
            else:
                print(f"❌ Kode wilayah {code} TIDAK VALID (HTTP {response.status_code})")
            
            return is_valid
            
        except Exception as e:
            print(f"❌ Error validasi kode {code}: {e}")
            self.valid_codes_cache[code] = False
            return False
    
    def filter_valid_locations(self, locations: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Filter lokasi yang memiliki kode wilayah yang valid"""
        valid_locations = []
        
        for location in locations:
            code = location.get('code')
            if code and self.validate_bmkg_code(code):
                valid_locations.append(location)
            else:
                print(f"⚠️  Menghapus lokasi {location.get('name')} - kode {code} tidak valid")
        
        return valid_locations
    
    def _load_multiple_locations_db(self) -> Dict[str, List[Dict[str, Any]]]:
        """Database multiple locations dengan nama yang sama"""
        return {
            "tuban": [
                {
                    "id": "tuban_jatim",
                    "name": "Tuban, Jawa Timur",
                    "code": "35.23.16.1003",
                    "province": "Jawa Timur",
                    "description": "Kota Tuban di Jawa Timur, terkenal dengan pantai dan wisata sejarah",
                    "priority": 1
                },
                {
                    "id": "tuban_bali",
                    "name": "Tuban, Bali",
                    "code": "51.03.01.1001",
                    "province": "Bali",
                    "description": "Desa Tuban di Kecamatan Kuta, Badung, Bali",
                    "priority": 2
                },
                {
                    "id": "tuban_jateng_rembang",
                    "name": "Tuban, Rembang, Jawa Tengah",
                    "code": "33.13.13.2012",
                    "province": "Jawa Tengah",
                    "description": "Desa Tuban di Kecamatan Kragan, Rembang",
                    "priority": 3
                },
                {
                    "id": "tuban_jateng_jepara",
                    "name": "Tuban, Jepara, Jawa Tengah",
                    "code": "33.20.14.2009",
                    "province": "Jawa Tengah",
                    "description": "Desa Tuban di Kecamatan Bangsri, Jepara",
                    "priority": 4
                },
                {
                    "id": "tuban_papua",
                    "name": "Tuban, Supiori, Papua",
                    "code": "91.19.01.2003",  # Valid ADM4 code for Fanindi, Supiori Selatan
                    "province": "Papua",
                    "description": "Desa Fanindi di Kecamatan Supiori Selatan, Papua",
                    "priority": 5
                }
            ],
            "bandung": [
                {
                    "id": "bandung_kota",
                    "name": "Bandung, Jawa Barat",
                    "code": "32.73.01.1001",
                    "province": "Jawa Barat",
                    "description": "Kota Bandung, ibu kota Jawa Barat",
                    "priority": 1
                },
                {
                    "id": "bandung_kabupaten",
                    "name": "Kabupaten Bandung, Jawa Barat",
                    "code": "32.04.01.1001",
                    "province": "Jawa Barat",
                    "description": "Kabupaten Bandung, Jawa Barat",
                    "priority": 2
                }
            ],
            "surabaya": [
                {
                    "id": "surabaya_kota",
                    "name": "Surabaya, Jawa Timur",
                    "code": "35.78.01.1001",
                    "province": "Jawa Timur",
                    "description": "Kota Surabaya, ibu kota Jawa Timur",
                    "priority": 1
                },
                {
                    "id": "surabaya_kabupaten",
                    "name": "Kabupaten Surabaya, Jawa Timur",
                    "code": "35.78.02.1001",
                    "province": "Jawa Timur",
                    "description": "Kabupaten Surabaya, Jawa Timur",
                    "priority": 2
                }
            ],
            # Jakarta tidak perlu disambiguation karena sudah ada di city_default_codes.json
            # "jakarta": [...] # Removed to avoid disambiguation for Jakarta
        }
    
    def detect_multiple_locations(self, location_name: str) -> List[Dict[str, Any]]:
        """Detect apakah ada multiple locations dengan nama yang sama"""
        location_lower = location_name.lower().strip()
        
        if location_lower in self.multiple_locations_db:
            locations = self.multiple_locations_db[location_lower]
            
            # Filter hanya lokasi yang memiliki kode wilayah valid
            valid_locations = self.filter_valid_locations(locations)
            
            # Sort by priority (priority 1 = tertinggi)
            return sorted(valid_locations, key=lambda x: x['priority'])
        
        return []
    
    def generate_disambiguation_response(self, location_name: str, intent: str = "cuaca") -> Dict[str, Any]:
        """Generate response untuk disambiguation dengan ComboBox"""
        multiple_locations = self.detect_multiple_locations(location_name)
        
        if not multiple_locations:
            return None
        
        # VALIDASI: Filter hanya lokasi dengan kode wilayah yang valid
        print(f"🔍 Memvalidasi {len(multiple_locations)} lokasi untuk '{location_name}'...")
        valid_locations = self.filter_valid_locations(multiple_locations)
        
        if not valid_locations:
            print(f"❌ Tidak ada lokasi valid untuk '{location_name}' - semua kode wilayah tidak valid")
            return None
        
        print(f"✅ {len(valid_locations)} lokasi valid untuk '{location_name}'")
        
        # Generate ComboBox options HANYA untuk lokasi yang valid
        combobox_options = []
        for i, location in enumerate(valid_locations, 1):
            combobox_options.append({
                "id": location['id'],
                "label": f"{i}. {location['name']}",
                "value": location['code'],
                "description": location['description']
            })
        
        # Generate response text
        response_text = f"Ada beberapa tempat bernama '{location_name.title()}'. Mana yang Anda maksud?"
        
        return {
            "type": "disambiguation",
            "message": response_text,
            "location_name": location_name,
            "intent": intent,
            "combobox": {
                "type": "location_selector",
                "options": combobox_options,
                "placeholder": f"Pilih {location_name.title()} yang dimaksud"
            },
            "session_data": {
                "pending_location": location_name,
                "pending_intent": intent,
                "multiple_locations": valid_locations  # Gunakan lokasi yang sudah divalidasi
            }
        }
    
    def process_selected_location(self, selected_id: str, session_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process location yang dipilih user dari ComboBox"""
        if not session_data or 'multiple_locations' not in session_data:
            return None
        
        multiple_locations = session_data['multiple_locations']
        
        # Find selected location
        selected_location = None
        for location in multiple_locations:
            if location['id'] == selected_id:
                selected_location = location
                break
        
        if not selected_location:
            return None
        
        return {
            "type": "location_selected",
            "selected_location": selected_location,
            "location_code": selected_location['code'],
            "location_name": selected_location['name'],
            "intent": session_data.get('pending_intent', 'cuaca'),
            "message": f"Baik, saya akan memberikan informasi {session_data.get('pending_intent', 'cuaca')} untuk {selected_location['name']}"
        }
    
    def get_location_by_id(self, location_id: str) -> Optional[Dict[str, Any]]:
        """Get location data by ID"""
        for location_name, locations in self.multiple_locations_db.items():
            for location in locations:
                if location['id'] == location_id:
                    return location
        return None
    
    def validate_bmkg_code(self, kode_wilayah: str) -> bool:
        """Validate if kode wilayah is valid for BMKG API"""
        if kode_wilayah in self.valid_codes_cache:
            return self.valid_codes_cache[kode_wilayah]
        
        try:
            # Test BMKG API call dengan timeout pendek
            url = f"https://data.bmkg.go.id/DataMKG/MEWS/DigitalForecast/DigitalForecast-{kode_wilayah}.xml"
            response = requests.get(url, timeout=5)
            
            is_valid = response.status_code == 200
            self.valid_codes_cache[kode_wilayah] = is_valid
            
            return is_valid
        except Exception:
            # Jika error, anggap tidak valid
            self.valid_codes_cache[kode_wilayah] = False
            return False
    
    def filter_valid_locations(self, locations: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Filter locations yang memiliki kode wilayah valid untuk BMKG"""
        valid_locations = []
        
        for location in locations:
            if self.validate_bmkg_code(location['code']):
                valid_locations.append(location)
            else:
                # Log untuk debugging
                print(f"[Disambiguation] Invalid BMKG code for {location['name']}: {location['code']}")
        
        return valid_locations
