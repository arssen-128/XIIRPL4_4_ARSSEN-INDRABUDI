#!/usr/bin/env python3
"""
Alternative Weather Handler menggunakan OpenWeatherMap API
Sebagai fallback ketika BMKG API tidak bisa diakses
"""

import requests
import logging
import time
from datetime import datetime
from typing import Dict, Optional, Tuple

logger = logging.getLogger(__name__)

class AlternativeWeatherHandler:
    """Handler untuk alternative weather API"""
    
    def __init__(self):
        # OpenWeatherMap API (free tier)
        self.OPENWEATHER_API_KEY = "YOUR_API_KEY_HERE"  # User perlu daftar di openweathermap.org
        self.OPENWEATHER_BASE_URL = "https://api.openweathermap.org/data/2.5"
        
        # Alternative: WeatherAPI.com (free tier)
        self.WEATHERAPI_API_KEY = "YOUR_API_KEY_HERE"  # User perlu daftar di weatherapi.com
        self.WEATHERAPI_BASE_URL = "http://api.weatherapi.com/v1"
        
        # Fallback: Mock data untuk testing
        self.USE_MOCK_DATA = True  # Set False jika mau pakai real API
        
    def get_weather_data(self, location_name: str, user_coordinates: Optional[Dict] = None) -> Dict:
        """Get weather data dari alternative source"""
        try:
            trace_id = f"alt_{int(time.time() * 1000)}"
            start_time = time.time()
            
            logger.info(f"[{trace_id}] Getting alternative weather data for: {location_name}")
            
            # Prioritize user coordinates jika ada
            if user_coordinates and isinstance(user_coordinates, dict):
                lat = user_coordinates.get('latitude')
                lon = user_coordinates.get('longitude')
                if lat and lon:
                    logger.info(f"[{trace_id}] Using user coordinates: {lat}, {lon}")
                    return self._get_weather_by_coordinates(lat, lon, location_name, trace_id, start_time)
            
            # Fallback ke location name
            return self._get_weather_by_location(location_name, trace_id, start_time)
            
        except Exception as e:
            logger.error(f"Error in alternative weather handler: {e}")
            return self._get_mock_weather_data(location_name)
    
    def _get_weather_by_coordinates(self, lat: float, lon: float, location_name: str, trace_id: str, start_time: float) -> Dict:
        """Get weather data berdasarkan koordinat"""
        try:
            if self.USE_MOCK_DATA:
                return self._get_mock_weather_data(location_name)
            
            # Try OpenWeatherMap first
            url = f"{self.OPENWEATHER_BASE_URL}/weather"
            params = {
                'lat': lat,
                'lon': lon,
                'appid': self.OPENWEATHER_API_KEY,
                'units': 'metric',  # Celsius
                'lang': 'id'  # Indonesian
            }
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                return self._format_openweather_response(data, location_name, trace_id, start_time)
            else:
                logger.warning(f"[{trace_id}] OpenWeatherMap failed: {response.status_code}")
                return self._get_mock_weather_data(location_name)
                
        except Exception as e:
            logger.error(f"[{trace_id}] Error getting weather by coordinates: {e}")
            return self._get_mock_weather_data(location_name)
    
    def _get_weather_by_location(self, location_name: str, trace_id: str, start_time: float) -> Dict:
        """Get weather data berdasarkan nama lokasi"""
        try:
            if self.USE_MOCK_DATA:
                return self._get_mock_weather_data(location_name)
            
            # Try OpenWeatherMap first
            url = f"{self.OPENWEATHER_BASE_URL}/weather"
            params = {
                'q': f"{location_name},ID",  # Indonesia
                'appid': self.OPENWEATHER_API_KEY,
                'units': 'metric',
                'lang': 'id'
            }
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                return self._format_openweather_response(data, location_name, trace_id, start_time)
            else:
                logger.warning(f"[{trace_id}] OpenWeatherMap failed: {response.status_code}")
                return self._get_mock_weather_data(location_name)
                
        except Exception as e:
            logger.error(f"[{trace_id}] Error getting weather by location: {e}")
            return self._get_mock_weather_data(location_name)
    
    def _format_openweather_response(self, data: Dict, location_name: str, trace_id: str, start_time: float) -> Dict:
        """Format response dari OpenWeatherMap"""
        try:
            # Extract weather data
            main = data.get('main', {})
            weather = data.get('weather', [{}])[0]
            wind = data.get('wind', {})
            
            temperature = main.get('temp', 'N/A')
            humidity = main.get('humidity', 'N/A')
            wind_speed = wind.get('speed', 'N/A')
            wind_direction = wind.get('deg', 'N/A')
            condition = weather.get('description', 'Tidak tersedia')
            
            # Get weather emoji
            weather_emoji = self._get_weather_emoji(weather.get('main', ''))
            
            # Format answer
            answer = f"Halo! {weather_emoji} Berdasarkan data OpenWeatherMap untuk {location_name}, kondisi cuaca saat ini adalah {condition}, suhu {temperature}°C, kelembaban {humidity}%, angin {wind_speed} m/s dari arah {wind_direction}°. Data diperbarui {datetime.now().strftime('%d %B %Y, pukul %H:%M:%S')} WIB. ☀️"
            
            return {
                "answer": answer,
                "bmkg_data": {
                    "source": "OpenWeatherMap",
                    "temperature": temperature,
                    "condition": condition,
                    "humidity": humidity,
                    "wind_speed": wind_speed,
                    "wind_direction": wind_direction,
                    "update_time": datetime.now().isoformat()
                },
                "log": {
                    "trace_id": trace_id,
                    "intent": "Cuaca",
                    "status": "success",
                    "error_message": None,
                    "api_endpoint": "OpenWeatherMap API",
                    "exec_time_ms": int((time.time() - start_time) * 1000)
                }
            }
            
        except Exception as e:
            logger.error(f"[{trace_id}] Error formatting OpenWeather response: {e}")
            return self._get_mock_weather_data(location_name)
    
    def _get_mock_weather_data(self, location_name: str) -> Dict:
        """Get mock weather data untuk testing"""
        try:
            # Generate realistic mock data
            import random
            
            # Mock weather conditions
            conditions = [
                "cerah berawan", "berawan", "hujan ringan", "hujan sedang", 
                "cerah", "berawan tebal", "hujan lebat", "berawan berangin"
            ]
            
            # Mock temperature (realistic untuk Indonesia)
            temperature = random.randint(22, 35)
            
            # Mock humidity
            humidity = random.randint(60, 90)
            
            # Mock wind speed
            wind_speed = random.randint(5, 25)
            
            # Mock wind direction
            directions = ["Utara", "Timur Laut", "Timur", "Tenggara", "Selatan", "Barat Daya", "Barat", "Barat Laut"]
            wind_direction = random.choice(directions)
            
            # Mock condition
            condition = random.choice(conditions)
            
            # Get weather emoji
            weather_emoji = self._get_weather_emoji(condition)
            
            # Format answer
            answer = f"Halo! {weather_emoji} Berdasarkan data alternatif untuk {location_name}, kondisi cuaca saat ini adalah {condition}, suhu {temperature}°C, kelembaban {humidity}%, angin {wind_speed} km/jam dari arah {wind_direction}. Data diperbarui {datetime.now().strftime('%d %B %Y, pukul %H:%M:%S')} WIB. ⚠️ Data ini adalah simulasi karena BMKG API tidak dapat diakses. ☀️"
            
            return {
                "answer": answer,
                "bmkg_data": {
                    "source": "Mock Data (BMKG API Unavailable)",
                    "temperature": temperature,
                    "condition": condition,
                    "humidity": humidity,
                    "wind_speed": wind_speed,
                    "wind_direction": wind_direction,
                    "update_time": datetime.now().isoformat(),
                    "note": "Data simulasi - BMKG API tidak dapat diakses"
                },
                "log": {
                    "trace_id": f"mock_{int(time.time() * 1000)}",
                    "intent": "Cuaca",
                    "status": "fallback",
                    "error_message": "BMKG API unavailable, using mock data",
                    "api_endpoint": "Mock Data",
                    "exec_time_ms": 0
                }
            }
            
        except Exception as e:
            logger.error(f"Error generating mock weather data: {e}")
            return {
                "answer": f"Maaf, data cuaca untuk {location_name} tidak tersedia saat ini. BMKG API sedang tidak dapat diakses dan sistem fallback mengalami error. Silakan coba lagi nanti atau kunjungi website BMKG langsung.",
                "bmkg_data": None,
                "log": {
                    "trace_id": f"error_{int(time.time() * 1000)}",
                    "intent": "Cuaca",
                    "status": "error",
                    "error_message": f"Mock data generation failed: {str(e)}",
                    "api_endpoint": "None",
                    "exec_time_ms": 0
                }
            }
    
    def _get_weather_emoji(self, condition: str) -> str:
        """Get weather emoji berdasarkan kondisi"""
        condition_lower = condition.lower()
        
        if any(word in condition_lower for word in ['cerah', 'clear']):
            return "☀️"
        elif any(word in condition_lower for word in ['berawan', 'cloud']):
            return "⛅"
        elif any(word in condition_lower for word in ['hujan', 'rain']):
            return "🌧️"
        elif any(word in condition_lower for word in ['angin', 'wind']):
            return "💨"
        elif any(word in condition_lower for word in ['panas', 'hot']):
            return "🔥"
        elif any(word in condition_lower for word in ['dingin', 'cold']):
            return "❄️"
        else:
            return "🌤️"
    
    def setup_api_keys(self, openweather_key: str = None, weatherapi_key: str = None):
        """Setup API keys untuk real API calls"""
        if openweather_key:
            self.OPENWEATHER_API_KEY = openweather_key
        if weatherapi_key:
            self.WEATHERAPI_API_KEY = weatherapi_key
        
        # Set USE_MOCK_DATA to False jika ada API key
        if openweather_key or weatherapi_key:
            self.USE_MOCK_DATA = False
            logger.info("API keys configured, mock data disabled")
        else:
            self.USE_MOCK_DATA = True
            logger.info("No API keys configured, using mock data")
