#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Konsep Integrasi Disambiguation System dengan Chatbot
"""

import json
import time
from typing import Dict, Any, Optional

# Import dari file sebelumnya
from concept_disambiguation_system import LocationDisambiguationSystem

class ChatbotDisambiguationIntegration:
    """Integrasi sistem disambiguation dengan chatbot"""
    
    def __init__(self):
        self.disambiguation_system = LocationDisambiguationSystem()
        self.active_sessions = {}  # Store active disambiguation sessions
    
    def process_user_message(self, message: str, user_id: str, session_data: Dict[str, Any] = None) -> Dict[str, Any]:
        """Process user message dengan disambiguation support"""
        
        # Check if this is a response to disambiguation
        if session_data and session_data.get('type') == 'disambiguation_response':
            return self._handle_disambiguation_response(message, user_id, session_data)
        
        # Check if user is asking about weather/location
        if self._is_location_query(message):
            location_name = self._extract_location_from_message(message)
            
            if location_name:
                # Check for multiple locations
                multiple_locations = self.disambiguation_system.detect_multiple_locations(location_name)
                
                if len(multiple_locations) > 1:
                    # Generate disambiguation response
                    disambiguation_response = self.disambiguation_system.generate_disambiguation_response(location_name, "cuaca")
                    
                    # Store session data
                    session_id = f"disambiguation_{user_id}_{int(time.time())}"
                    self.active_sessions[session_id] = {
                        "user_id": user_id,
                        "location_name": location_name,
                        "intent": "cuaca",
                        "multiple_locations": multiple_locations,
                        "timestamp": time.time()
                    }
                    
                    return {
                        "type": "disambiguation_required",
                        "response": disambiguation_response,
                        "session_id": session_id,
                        "requires_user_selection": True
                    }
                else:
                    # Single location, process normally
                    return self._process_single_location(location_name, "cuaca")
        
        # Not a location query, process normally
        return self._process_normal_message(message, user_id)
    
    def _handle_disambiguation_response(self, message: str, user_id: str, session_data: Dict[str, Any]) -> Dict[str, Any]:
        """Handle user response to disambiguation"""
        try:
            # Parse user selection (assuming format: "1", "2", etc.)
            selection = message.strip()
            
            if selection.isdigit():
                selection_index = int(selection) - 1
                
                if 'multiple_locations' in session_data and 0 <= selection_index < len(session_data['multiple_locations']):
                    selected_location = session_data['multiple_locations'][selection_index]
                    
                    # Process with selected location
                    return self._process_selected_location(selected_location, session_data)
            
            # Invalid selection
            return {
                "type": "error",
                "response": "Pilihan tidak valid. Silakan pilih nomor yang tersedia.",
                "requires_user_selection": True
            }
            
        except Exception as e:
            return {
                "type": "error", 
                "response": f"Terjadi kesalahan: {str(e)}",
                "requires_user_selection": True
            }
    
    def _process_selected_location(self, selected_location: Dict[str, Any], session_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process dengan location yang dipilih user"""
        location_code = selected_location['code']
        location_name = selected_location['name']
        
        # Simulate weather data processing
        weather_data = self._simulate_weather_data(location_code, location_name)
        
        return {
            "type": "weather_response",
            "response": weather_data,
            "location_code": location_code,
            "location_name": location_name,
            "requires_user_selection": False
        }
    
    def _process_single_location(self, location_name: str, intent: str) -> Dict[str, Any]:
        """Process single location (no disambiguation needed)"""
        # Get location code from city_default_codes or other methods
        location_code = self._get_location_code(location_name)
        
        if location_code:
            weather_data = self._simulate_weather_data(location_code, location_name)
            return {
                "type": "weather_response",
                "response": weather_data,
                "location_code": location_code,
                "location_name": location_name,
                "requires_user_selection": False
            }
        else:
            return {
                "type": "error",
                "response": f"Maaf, saya tidak bisa menemukan data cuaca untuk {location_name}.",
                "requires_user_selection": False
            }
    
    def _is_location_query(self, message: str) -> bool:
        """Check if message is asking about location/weather"""
        location_keywords = ["cuaca", "weather", "temperatur", "hujan", "cerah", "berawan"]
        return any(keyword in message.lower() for keyword in location_keywords)
    
    def _extract_location_from_message(self, message: str) -> Optional[str]:
        """Extract location name from message"""
        # Simple extraction - in real implementation, use NLP
        words = message.lower().split()
        
        # Look for location indicators
        location_indicators = ["di", "di", "untuk", "pada"]
        
        for i, word in enumerate(words):
            if word in location_indicators and i + 1 < len(words):
                return words[i + 1]
        
        return None
    
    def _get_location_code(self, location_name: str) -> Optional[str]:
        """Get location code for single location"""
        # This would integrate with existing city_default_codes.json
        # For now, return a mock code
        return "35.23.16.1003"  # Mock Tuban code
    
    def _simulate_weather_data(self, location_code: str, location_name: str) -> str:
        """Simulate weather data response"""
        return f"Cuaca di {location_name} hari ini cerah dengan suhu 30°C. Link BMKG: https://www.bmkg.go.id/cuaca/prakiraan-cuaca/{location_code}"
    
    def _process_normal_message(self, message: str, user_id: str) -> Dict[str, Any]:
        """Process normal (non-location) message"""
        return {
            "type": "normal_response",
            "response": f"Anda berkata: {message}",
            "requires_user_selection": False
        }

def test_integration():
    """Test integrasi sistem"""
    print("=== TEST CHATBOT DISAMBIGUATION INTEGRATION ===")
    
    integration = ChatbotDisambiguationIntegration()
    
    # Test cases
    test_cases = [
        {
            "message": "Cuaca di Tuban",
            "user_id": "user1",
            "description": "Should trigger disambiguation"
        },
        {
            "message": "1",
            "user_id": "user1", 
            "session_data": {
                "type": "disambiguation_response",
                "multiple_locations": [
                    {"id": "tuban_jatim", "name": "Tuban, Jawa Timur", "code": "35.23.16.1003"},
                    {"id": "tuban_bali", "name": "Tuban, Bali", "code": "51.03.01.1001"}
                ]
            },
            "description": "User selects option 1"
        },
        {
            "message": "Cuaca di Jakarta",
            "user_id": "user2",
            "description": "Should process normally (no disambiguation)"
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n--- Test Case {i}: {test_case['description']} ---")
        print(f"Message: '{test_case['message']}'")
        
        result = integration.process_user_message(
            test_case['message'],
            test_case['user_id'],
            test_case.get('session_data')
        )
        
        print(f"Result Type: {result['type']}")
        print(f"Requires User Selection: {result['requires_user_selection']}")
        
        if result['type'] == 'disambiguation_required':
            print(f"Disambiguation Message: {result['response']['message']}")
            print(f"ComboBox Options: {len(result['response']['combobox']['options'])}")
        elif result['type'] == 'weather_response':
            print(f"Weather Response: {result['response']}")
        else:
            print(f"Response: {result['response']}")

if __name__ == "__main__":
    import time
    test_integration()
