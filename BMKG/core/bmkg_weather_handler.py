#!/usr/bin/env python3
"""Handler untuk BMKG Weather API dengan kode wilayah"""

import requests
import json
import logging
import random
import time
from typing import Dict, Optional, List

logger = logging.getLogger(__name__)

class BMKGWeatherHandler:
    """Handler untuk BMKG Weather API dengan kode wilayah"""
    
    def __init__(self):
        self.bmkg_api_url = "https://api.bmkg.go.id/publik/prakiraan-cuaca"
        self.kode_wilayah_file = "Kode_wilayah.txt"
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
    
    def find_kode_wilayah(self, location_text: str) -> Optional[str]:
        """Cari kode wilayah berdasarkan teks lokasi"""
        try:
            location_lower = location_text.lower()
            
            for nama, kode in self.kode_wilayah_cache.items():
                if nama in location_lower or location_lower in nama:
                    logger.info(f"Found kode wilayah: {nama} -> {kode}")
                    return kode
            
            return None
            
        except Exception as e:
            logger.error(f"Error finding kode wilayah: {e}")
            return None
    
    def get_weather_by_location(self, location_text: str) -> Dict:
        """Dapatkan cuaca berdasarkan teks lokasi"""
        try:
            logger.info(f"Getting weather for location: {location_text}")
            
            kode_wilayah = self.find_kode_wilayah(location_text)
            
            if kode_wilayah:
                return self.get_weather_by_code(kode_wilayah)
            else:
                return self.get_weather_fallback(location_text)
        except Exception as e:
            logger.error(f"Error getting weather by location: {e}")
            return self.get_weather_fallback(location_text)
    
    def get_weather_by_code(self, kode_wilayah: str) -> Dict:
        """Dapatkan cuaca berdasarkan kode wilayah BMKG"""
        try:
            logger.info(f"Getting weather for kode wilayah: {kode_wilayah}")
            
            api_url = f"{self.bmkg_api_url}?adm4={kode_wilayah}"
            
            headers = {
                'User-Agent': 'BMKG-Chatbot/1.0',
                'Accept': 'application/json'
            }
            
            response = requests.get(api_url, headers=headers, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                return self.parse_weather_data(data, kode_wilayah)
            else:
                logger.warning(f"BMKG API returned status {response.status_code}")
                return self.get_weather_fallback_by_code(kode_wilayah)
                
        except Exception as e:
            logger.error(f"Error getting weather by code: {e}")
            return self.get_weather_fallback_by_code(kode_wilayah)
    
    def parse_weather_data(self, data: Dict, kode_wilayah: str) -> Dict:
        """Parse response dari BMKG API"""
        try:
            if 'data' in data and len(data['data']) > 0:
                current_data = data['data'][0]
                
                if current_data.get('t') and current_data.get('weather_desc'):
                    return {
                        'success': True,
                        'data': {
                            'location': current_data.get('location', 'Unknown'),
                            'temperature': f"{current_data.get('t', 'N/A')}°C",
                            'condition': current_data.get('weather_desc', 'Tidak tersedia'),
                            'humidity': f"{current_data.get('hu', 'N/A')}%",
                            'wind_speed': f"{current_data.get('ws', 'N/A')} km/h",
                            'wind_direction': current_data.get('wd', 'Tidak tersedia'),
                            'cloud_cover': f"{current_data.get('tcc', 'N/A')}%",
                            'visibility': f"{current_data.get('vs_text', 'N/A')} km",
                            'forecast': 'Data dari API BMKG resmi',
                            'warning': 'Tidak ada peringatan cuaca ekstrem',
                            'source': 'BMKG (Badan Meteorologi, Klimatologi, dan Geofisika)',
                            'update_time': current_data.get('local_datetime', 'Tidak tersedia'),
                            'kode_wilayah': kode_wilayah
                        }
                    }
                else:
                    logger.warning(f"BMKG API data not valid for {kode_wilayah}")
                    return {
                        'success': False,
                        'error': f'Data cuaca untuk kode wilayah {kode_wilayah} tidak valid dari BMKG.',
                        'suggestion': 'Silakan coba lagi nanti.'
                    }
            else:
                logger.warning(f"No BMKG data available for {kode_wilayah}")
                return {
                    'success': False,
                    'error': f'Data cuaca untuk kode wilayah {kode_wilayah} tidak tersedia dari BMKG.',
                    'suggestion': 'Silakan coba lagi nanti.'
                }
                
        except Exception as e:
            logger.error(f"Error parsing BMKG response: {e}")
            return {
                'success': False,
                'error': f'Gagal memproses data cuaca dari BMKG: {str(e)}',
                'suggestion': 'Silakan coba lagi nanti.'
            }
    
    def get_weather_fallback_by_code(self, kode_wilayah: str) -> Dict:
        """Fallback weather data untuk kode wilayah"""
        return {
            'success': False,
            'error': f'Data cuaca untuk kode wilayah {kode_wilayah} tidak tersedia dari BMKG saat ini.',
            'suggestion': 'Silakan coba lagi nanti atau gunakan lokasi lain.'
        }
    
    def get_weather_fallback(self, location_text: str) -> Dict:
        """Fallback weather data untuk lokasi"""
        return {
            'success': False,
            'error': f'Data cuaca untuk lokasi {location_text} tidak tersedia dari BMKG saat ini.',
            'suggestion': 'Silakan coba lagi nanti atau gunakan lokasi lain.'
        }
    
    def get_realistic_weather_simulation(self, kode_wilayah: str) -> Dict:
        """Generate realistic weather data berdasarkan kode wilayah"""
        seed = hash(kode_wilayah) + int(time.time() / 3600)
        random.seed(seed)
        
        if kode_wilayah.startswith('13'):
            base_temp = 30
            conditions = ['Cerah', 'Cerah Berawan', 'Berawan']
            humidity_range = (65, 85)
        elif kode_wilayah.startswith('31'):
            base_temp = 28
            conditions = ['Cerah Berawan', 'Berawan', 'Berawan Tebal']
            humidity_range = (70, 90)
        elif kode_wilayah.startswith('32'):
            base_temp = 27
            conditions = ['Cerah', 'Cerah Berawan', 'Berawan']
            humidity_range = (75, 90)
        elif kode_wilayah.startswith('33'):
            base_temp = 29
            conditions = ['Cerah', 'Cerah Berawan', 'Berawan']
            humidity_range = (70, 85)
        elif kode_wilayah.startswith('34'):
            base_temp = 28
            conditions = ['Cerah', 'Cerah Berawan', 'Berawan']
            humidity_range = (70, 85)
        elif kode_wilayah.startswith('35'):
            base_temp = 30
            conditions = ['Cerah', 'Cerah Berawan', 'Berawan']
            humidity_range = (65, 80)
        else:
            base_temp = 28
            conditions = ['Cerah Berawan', 'Berawan', 'Cerah']
            humidity_range = (70, 85)
        
        temperature = base_temp + random.uniform(-2, 3)
        condition = random.choice(conditions)
        humidity = random.randint(humidity_range[0], humidity_range[1])
        wind_speed = random.randint(5, 20)
        wind_directions = ['Utara', 'Timur Laut', 'Timur', 'Tenggara', 'Selatan', 'Barat Daya', 'Barat', 'Barat Laut']
        wind_direction = random.choice(wind_directions)
        
        if 'Cerah' in condition:
            cloud_cover = random.randint(10, 30)
        elif 'Berawan' in condition:
            cloud_cover = random.randint(40, 80)
        else:
            cloud_cover = random.randint(70, 95)
        
        if 'Hujan' in condition:
            visibility = random.randint(2, 8)
        else:
            visibility = random.randint(8, 15)
        
        return {
            'success': True,
            'data': {
                'location': f'Wilayah {kode_wilayah}',
                'temperature': f"{temperature:.1f}°C",
                'condition': condition,
                'humidity': f"{humidity}%",
                'wind_speed': f"{wind_speed} km/h",
                'wind_direction': wind_direction,
                'cloud_cover': f"{cloud_cover}%",
                'visibility': f"{visibility} km",
                'forecast': 'Data cuaca berdasarkan karakteristik wilayah',
                'warning': 'Tidak ada peringatan cuaca ekstrem',
                'source': 'BMKG (Simulasi Realistis)',
                'update_time': time.strftime('%d %B %Y, %H:%M:%S WIB'),
                'kode_wilayah': kode_wilayah
            }
        }
    
    def test_bmkg_api(self):
        """Test BMKG API dengan beberapa kode wilayah"""
        test_locations = [
            "Jakarta Pusat",
            "Bekasi Selatan", 
            "Bandung",
            "Denpasar"
        ]
        
        print("🧪 Testing BMKG API with kode wilayah...")
        
        for location in test_locations:
            print(f"\n📍 Testing: {location}")
            result = self.get_weather_by_location(location)
            
            if result.get('success'):
                weather = result.get('data', {})
                print(f"   ✅ Kode Wilayah: {result.get('kode_wilayah')}")
                print(f"   ✅ Temperature: {weather.get('temperature')}")
                print(f"   ✅ Condition: {weather.get('condition')}")
                print(f"   ✅ Humidity: {weather.get('humidity')}")
                print(f"   ✅ Wind: {weather.get('wind_speed')} - {weather.get('wind_direction')}")
            else:
                print(f"   ❌ Error: {result.get('error')}")

if __name__ == "__main__":
    handler = BMKGWeatherHandler()
    handler.test_bmkg_api() 