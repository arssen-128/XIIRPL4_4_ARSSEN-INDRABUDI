#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Konsep Sistem Disambiguation untuk Multiple Locations
"""

import json
from typing import List, Dict, Any

class LocationDisambiguationSystem:
    """Sistem untuk menangani multiple locations dengan nama yang sama"""
    
    def __init__(self):
        self.multiple_locations_db = self._load_multiple_locations_db()
    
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
                    "priority": 1  # Prioritas tertinggi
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
                    "code": "91.01.15",
                    "province": "Papua",
                    "description": "Distrik Tuban di Kabupaten Supiori, Papua",
                    "priority": 5
                }
            ],
            "bandung": [
                {
                    "id": "bandung_kota",
                    "name": "Bandung, Jawa Barat",
                    "code": "32.73",
                    "province": "Jawa Barat",
                    "description": "Kota Bandung, ibu kota Jawa Barat",
                    "priority": 1
                },
                {
                    "id": "bandung_kabupaten",
                    "name": "Kabupaten Bandung, Jawa Barat",
                    "code": "32.04",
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
                }
            ]
        }
    
    def detect_multiple_locations(self, location_name: str) -> List[Dict[str, Any]]:
        """Detect apakah ada multiple locations dengan nama yang sama"""
        location_lower = location_name.lower().strip()
        
        if location_lower in self.multiple_locations_db:
            locations = self.multiple_locations_db[location_lower]
            # Sort by priority (priority 1 = tertinggi)
            return sorted(locations, key=lambda x: x['priority'])
        
        return []
    
    def generate_disambiguation_response(self, location_name: str, intent: str = "cuaca") -> Dict[str, Any]:
        """Generate response untuk disambiguation dengan ComboBox"""
        multiple_locations = self.detect_multiple_locations(location_name)
        
        if not multiple_locations:
            return None
        
        # Generate ComboBox options
        combobox_options = []
        for i, location in enumerate(multiple_locations, 1):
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
                "multiple_locations": multiple_locations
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

def test_disambiguation_system():
    """Test sistem disambiguation"""
    print("=== TEST DISAMBIGUATION SYSTEM ===")
    
    system = LocationDisambiguationSystem()
    
    # Test cases
    test_cases = [
        "tuban",
        "bandung", 
        "surabaya",
        "jakarta"  # Should return None (no multiple locations)
    ]
    
    for location in test_cases:
        print(f"\n--- Testing: '{location}' ---")
        
        # Test detection
        multiple_locations = system.detect_multiple_locations(location)
        print(f"Multiple locations found: {len(multiple_locations)}")
        
        if multiple_locations:
            for loc in multiple_locations:
                print(f"  - {loc['name']} ({loc['code']}) - Priority: {loc['priority']}")
            
            # Test disambiguation response
            disambiguation_response = system.generate_disambiguation_response(location)
            print(f"\nDisambiguation response:")
            print(f"  Message: {disambiguation_response['message']}")
            print(f"  ComboBox options: {len(disambiguation_response['combobox']['options'])}")
            
            for option in disambiguation_response['combobox']['options']:
                print(f"    - {option['label']}: {option['value']}")
        else:
            print("  No multiple locations found")

if __name__ == "__main__":
    test_disambiguation_system()
