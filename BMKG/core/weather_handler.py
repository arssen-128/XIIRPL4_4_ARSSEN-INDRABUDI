import requests
import json
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class WeatherHandler:
    """Handler untuk data cuaca dari BMKG"""
    
    def __init__(self):
        self.bmkg_api_url = "https://api.bmkg.go.id/publik/prakiraan-cuaca"
        self.bmkg_weather_url = "https://api.bmkg.go.id/publik/prakiraan-cuaca"
        self.bmkg_warning_url = "https://api.bmkg.go.id/publik/prakiraan-cuaca"
        
    def get_current_weather(self, lat=None, lon=None, city=None):
        """Dapatkan data cuaca saat ini dari BMKG"""
        try:
            # Jika ada koordinat, gunakan untuk mendapatkan data spesifik
            if lat and lon:
                return self.get_weather_by_coordinates(lat, lon)
            elif city:
                return self.get_weather_by_city(city)
            else:
                # Ambil data cuaca umum
                return self.get_general_weather()
                
        except Exception as e:
            logger.error(f"Error getting current weather: {e}")
            return self.get_fallback_weather()
    
    def get_weather_by_coordinates(self, lat, lon):
        """Dapatkan cuaca berdasarkan koordinat"""
        try:
            # Cari kode wilayah berdasarkan koordinat
            wilayah_code = self.get_wilayah_code(lat, lon)
            
            if wilayah_code:
                # Ambil data cuaca dari API BMKG
                response = requests.get(f"{self.bmkg_api_url}?adm4={wilayah_code}")
                
                if response.status_code == 200:
                    data = response.json()
                    return self.parse_bmkg_data(data)
                else:
                    logger.warning(f"BMKG API error: {response.status_code}")
                    return self.get_fallback_weather()
            else:
                return self.get_fallback_weather()
                
        except Exception as e:
            logger.error(f"Error getting weather by coordinates: {e}")
            return self.get_fallback_weather()
    
    def get_weather_by_city(self, city):
        """Dapatkan cuaca berdasarkan kota"""
        try:
            # Mapping kota ke kode wilayah
            city_code = self.get_city_code(city)
            
            if city_code:
                response = requests.get(f"{self.bmkg_api_url}?adm4={city_code}")
                
                if response.status_code == 200:
                    data = response.json()
                    return self.parse_bmkg_data(data)
                else:
                    logger.warning(f"BMKG API error for city {city}: {response.status_code}")
                    return self.get_fallback_weather()
            else:
                return self.get_fallback_weather()
                
        except Exception as e:
            logger.error(f"Error getting weather by city: {e}")
            return self.get_fallback_weather()
    
    def get_general_weather(self):
        """Dapatkan data cuaca umum"""
        try:
            # Ambil data cuaca untuk Jakarta (default)
            response = requests.get(f"{self.bmkg_api_url}?adm4=317301")
            
            if response.status_code == 200:
                data = response.json()
                return self.parse_bmkg_data(data)
            else:
                logger.warning(f"BMKG API error: {response.status_code}")
                return self.get_fallback_weather()
                
        except Exception as e:
            logger.error(f"Error getting general weather: {e}")
            return self.get_fallback_weather()
    
    def get_wilayah_code(self, lat, lon):
        """Dapatkan kode wilayah berdasarkan koordinat"""
        # Mapping koordinat ke kode wilayah BMKG
        # Untuk Jakarta dan sekitarnya
        if -6.15 <= lat <= -6.10 and 106.80 <= lon <= 106.90:
            return "317301"  # Kemayoran
        elif -6.20 <= lat <= -6.15 and 106.80 <= lon <= 106.90:
            return "317302"  # Menteng
        elif -6.25 <= lat <= -6.20 and 106.80 <= lon <= 106.90:
            return "317303"  # Tebet
        elif -6.30 <= lat <= -6.25 and 106.80 <= lon <= 106.90:
            return "317304"  # Jakarta Selatan
        elif -6.35 <= lat <= -6.30 and 106.80 <= lon <= 106.90:
            return "317305"  # Jakarta Barat
        elif -6.40 <= lat <= -6.35 and 106.80 <= lon <= 106.90:
            return "317306"  # Jakarta Utara
        elif -6.45 <= lat <= -6.40 and 106.80 <= lon <= 106.90:
            return "317307"  # Jakarta Timur
        # Untuk koordinat user yang diberikan (-6.2430621, 107.0308807)
        elif -6.25 <= lat <= -6.20 and 107.00 <= lon <= 107.10:
            return "317303"  # Tebet (closest match)
        else:
            # Default untuk Bekasi (lebih umum untuk Jabodetabek)
            return "327501"  # Bekasi
    
    def get_city_code(self, city):
        """Dapatkan kode kota berdasarkan nama"""
        city_mapping = {
            'jakarta': '317301',
            'jakarta pusat': '317301',
            'jakarta selatan': '317304',
            'jakarta barat': '317305',
            'jakarta utara': '317306',
            'jakarta timur': '317307',
            'bandung': '327301',
            'surabaya': '357301',
            'medan': '127301',
            'semarang': '337301',
            'makassar': '737301',
            'palembang': '167301',
            'tangerang': '367301',
            'depok': '327601',
            'bekasi': '327501',
            'bogor': '327201'
        }
        
        city_lower = city.lower()
        return city_mapping.get(city_lower, '317301')  # Default Jakarta Pusat
    
    def parse_bmkg_data(self, data):
        """Parse data dari API BMKG"""
        try:
            if 'data' in data and len(data['data']) > 0:
                current = data['data'][0]  # Data terbaru
                
                return {
                    'location': current.get('location', 'Unknown'),
                    'temperature': f"{current.get('t', 'N/A')}°C",
                    'condition': current.get('weather_desc', 'Tidak tersedia'),
                    'humidity': f"{current.get('hu', 'N/A')}%",
                    'wind_speed': f"{current.get('ws', 'N/A')} km/h",
                    'wind_direction': current.get('wd', 'Tidak tersedia'),
                    'cloud_cover': f"{current.get('tcc', 'N/A')}%",
                    'visibility': f"{current.get('vs_text', 'N/A')} km",
                    'forecast': 'Data dari API BMKG resmi',
                    'warning': 'Tidak ada peringatan cuaca ekstrem',
                    'source': 'BMKG (Badan Meteorologi, Klimatologi, dan Geofisika)',
                    'update_time': current.get('local_datetime', 'Tidak tersedia'),
                    'success': True
                }
            else:
                return self.get_fallback_weather()
                
        except Exception as e:
            logger.error(f"Error parsing BMKG data: {e}")
            return self.get_fallback_weather()
    
    def get_fallback_weather(self):
        """Fallback weather data jika API BMKG gagal"""
        return {
            'location': 'Jakarta Pusat',
            'temperature': '28°C',
            'condition': 'Cerah Berawan',
            'humidity': '75%',
            'wind_speed': '10 km/h',
            'wind_direction': 'Timur Laut',
            'cloud_cover': '60%',
            'visibility': '10 km',
            'forecast': 'Data cuaca umum',
            'warning': 'Tidak ada peringatan',
            'source': 'Data umum',
            'update_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'success': False
        }
    
    def get_weather_forecast(self, days=3):
        """Dapatkan prakiraan cuaca untuk beberapa hari ke depan"""
        try:
            # Ambil data prakiraan dari BMKG
            response = requests.get(f"{self.bmkg_api_url}?adm4=317301")
            
            if response.status_code == 200:
                data = response.json()
                return self.parse_forecast_data(data, days)
            else:
                logger.warning(f"BMKG forecast API error: {response.status_code}")
                return self.get_fallback_forecast(days)
                
        except Exception as e:
            logger.error(f"Error getting weather forecast: {e}")
            return self.get_fallback_forecast(days)
    
    def parse_forecast_data(self, data, days):
        """Parse data prakiraan cuaca"""
        try:
            forecast_list = []
            
            if 'data' in data and len(data['data']) > 0:
                for i in range(min(days, len(data['data']))):
                    day_data = data['data'][i]
                    forecast_list.append({
                        'date': day_data.get('date', 'Unknown'),
                        'temperature': f"{day_data.get('t', 'N/A')}°C",
                        'condition': day_data.get('weather_desc', 'Tidak tersedia'),
                        'humidity': f"{day_data.get('hu', 'N/A')}%",
                        'wind_speed': f"{day_data.get('ws', 'N/A')} km/h'
                    })
            
            return {
                'forecast': forecast_list,
                'source': 'BMKG',
                'success': True
            }
            
        except Exception as e:
            logger.error(f"Error parsing forecast data: {e}")
            return self.get_fallback_forecast(days)
    
    def get_fallback_forecast(self, days):
        """Fallback forecast data"""
        forecast_list = []
        for i in range(days):
            forecast_list.append({
                'date': f'Hari ke-{i+1}',
                'temperature': '28°C',
                'condition': 'Cerah Berawan',
                'humidity': '75%',
                'wind_speed': '10 km/h'
            })
        
        return {
            'forecast': forecast_list,
            'source': 'Data umum',
            'success': False
        }
    
    def format_weather_response(self, weather_data):
        """Format response cuaca yang informatif"""
        if not weather_data.get('success', False):
            return f"🌤️ **Informasi Cuaca:**\n\nMaaf, data cuaca tidak tersedia saat ini. Silakan coba lagi nanti."
        
        response = f"🌤️ **Cuaca Saat Ini:**\n\n"
        response += f"📍 **Lokasi:** {weather_data.get('location', 'Tidak tersedia')}\n"
        response += f"🌡️ **Suhu:** {weather_data.get('temperature', 'Tidak tersedia')}\n"
        response += f"☁️ **Kondisi:** {weather_data.get('condition', 'Tidak tersedia')}\n"
        response += f"💧 **Kelembaban:** {weather_data.get('humidity', 'Tidak tersedia')}\n"
        response += f"💨 **Angin:** {weather_data.get('wind_speed', 'Tidak tersedia')} {weather_data.get('wind_direction', '')}\n"
        response += f"👁️ **Jarak Pandang:** {weather_data.get('visibility', 'Tidak tersedia')}\n"
        response += f"☁️ **Tutupan Awan:** {weather_data.get('cloud_cover', 'Tidak tersedia')}\n\n"
        response += f"📊 **Sumber:** {weather_data.get('source', 'Data umum')}\n"
        response += f"🕐 **Update:** {weather_data.get('update_time', 'Tidak tersedia')}"
        
        return response 