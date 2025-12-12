#!/usr/bin/env python3
"""
City Default Handler - Menggunakan kode wilayah default untuk kota besar
"""

import json
import os
# import re  # REMOVED - NO REGEX MATCHING!
from typing import Optional, Dict, Any
from .typo_handler import TypoHandler

class CityDefaultHandler:
    """Handler untuk menggunakan kode wilayah default kota besar"""
    
    def __init__(self):
        self.city_codes = self._load_city_codes()
        self.typo_handler = TypoHandler()
        
    def _load_city_codes(self) -> Dict[str, str]:
        """Load mapping kota ke kode wilayah default"""
        try:
            current_dir = os.path.dirname(os.path.abspath(__file__))
            json_path = os.path.join(current_dir, 'city_default_codes.json')
            
            with open(json_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"❌ Error loading city codes: {e}")
            return {}
    
    def find_city_in_query(self, query: str) -> Optional[str]:
        """Cari nama kota dalam query user"""
        if not query or not isinstance(query, str):
            return None
            
        query_lower = query.lower().strip()
        
        # Sort by length (longest first) untuk prioritas match yang lebih spesifik
        sorted_cities = sorted(self.city_codes.items(), key=lambda x: len(x[0]), reverse=True)
        
        # Cari exact match dulu (prioritas yang lebih panjang)
        for city, code in sorted_cities:
            if city in query_lower:
                return city
                
        return None
    
    def get_default_code(self, city: str) -> Optional[str]:
        """Ambil kode wilayah default untuk kota"""
        if not city:
            return None
            
        city_lower = city.lower().strip()
        return self.city_codes.get(city_lower)
    
    def process_city_query(self, query: str) -> Optional[Dict[str, Any]]:
        """Process query untuk mencari kota dan return kode wilayah"""
        # First try exact match
        city = self.find_city_in_query(query)
        if city:
            code = self.get_default_code(city)
            if code:
                return {
                    "city": city,
                    "code": code,
                    "method": "city_default",
                    "confidence": 0.95
                }
        
        # If no exact match, try typo correction
        typo_result = self.typo_handler.process_typo_query(query)
        if typo_result:
            return typo_result
            
        return None
    
    def is_city_query(self, query: str) -> bool:
        """Cek apakah query mengandung nama kota"""
        return self.find_city_in_query(query) is not None
    
    def get_city_info(self, city: str) -> Optional[Dict[str, Any]]:
        """Get info lengkap tentang kota"""
        city_lower = city.lower().strip()
        code = self.city_codes.get(city_lower)
        
        if not code:
            return None
            
        return {
            "city": city,
            "code": code,
            "method": "city_default",
            "confidence": 0.95,
            "description": f"Kode wilayah default untuk {city.title()}"
        }
