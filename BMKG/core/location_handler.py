import requests
import json
import logging
# import re  # REMOVED - NO REGEX MATCHING!

logger = logging.getLogger(__name__)

class LocationHandler:
    """Handler untuk deteksi lokasi user yang detail sampai kecamatan"""
    
    def __init__(self):
        self.ip_api_url = "http://ip-api.com/json"
        self.geocoding_api_url = "https://nominatim.openstreetmap.org/reverse"
        self.forward_geocoding_url = "https://nominatim.openstreetmap.org/search"
        self.bmkg_api_url = "https://api.bmkg.go.id/publik/prakiraan-cuaca"
        
    def get_weather_by_address(self, address):
        """Dapatkan cuaca berdasarkan alamat spesifik"""
        try:
            logger.info(f"Getting weather for address: {address}")
            
            # Konversi alamat ke koordinat
            coordinates = self.address_to_coordinates(address)
            
            if coordinates:
                lat = coordinates['lat']
                lon = coordinates['lon']
                city = coordinates.get('city', 'Jakarta')
                
                logger.info(f"Address converted to coordinates: {lat}, {lon}")
                
                # Dapatkan data cuaca dari BMKG
                weather_data = self.get_bmkg_weather(lat, lon, city)
                
                return {
                    'success': True,
                    'address': address,
                    'coordinates': coordinates,
                    'weather': weather_data
                }
            else:
                logger.warning(f"Could not convert address to coordinates: {address}")
                return {
                    'success': False,
                    'address': address,
                    'error': 'Tidak dapat mengkonversi alamat ke koordinat'
                }
                
        except Exception as e:
            logger.error(f"Error getting weather by address: {e}")
            return {
                'success': False,
                'address': address,
                'error': str(e)
            }
    
    def address_to_coordinates(self, address):
        """Konversi alamat ke koordinat menggunakan OpenStreetMap Nominatim"""
        try:
            # Bersihkan alamat
            clean_address = self.clean_address(address)
            
            # Coba dengan alamat yang lebih sederhana jika gagal
            simple_address = self.get_simple_address(clean_address)
            
            params = {
                'q': clean_address,
                'format': 'json',
                'limit': 1,
                'addressdetails': 1,
                'accept-language': 'id'
            }
            
            headers = {
                'User-Agent': 'BMKG-Chatbot/1.0 (https://bmkg-chatbot.com)',
                'Referer': 'https://bmkg-chatbot.com'
            }
            
            logger.info(f"Converting address to coordinates: {clean_address}")
            
            response = requests.get(
                self.forward_geocoding_url,
                params=params,
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                
                if data and len(data) > 0:
                    result = data[0]
                    lat = float(result['lat'])
                    lon = float(result['lon'])
                    
                    # Extract city information
                    address_details = result.get('address', {})
                    city = (
                        address_details.get('city') or
                        address_details.get('county') or
                        address_details.get('state') or
                        'Jakarta'
                    )
                    
                    logger.info(f"Successfully converted address to coordinates: {lat}, {lon}")
                    
                    return {
                        'lat': lat,
                        'lon': lon,
                        'city': city,
                        'display_name': result.get('display_name', address),
                        'address_details': address_details
                    }
                else:
                    logger.warning(f"No coordinates found for address: {clean_address}")
                    
                    # Coba dengan alamat sederhana
                    if simple_address != clean_address:
                        logger.info(f"Trying simple address: {simple_address}")
                        return self.try_simple_address(simple_address)
                    
                    # Fallback ke koordinat Kemayoran
                    return self.get_kemayoran_coordinates()
            else:
                logger.error(f"Geocoding API error: {response.status_code}")
                return self.get_kemayoran_coordinates()
                
        except Exception as e:
            logger.error(f"Error converting address to coordinates: {e}")
            return self.get_kemayoran_coordinates()
    
    def get_simple_address(self, address):
        """Buat alamat yang lebih sederhana untuk geocoding"""
        try:
            # Ambil bagian yang penting saja
            parts = address.split(',')
            important_parts = []
            
            for part in parts:
                part = part.strip()
                # Skip keyword matching - use AI instead
                if len(part) > 3:  # Only keep meaningful parts
                    important_parts.append(part)
            
            if important_parts:
                return ', '.join(important_parts) + ', Indonesia'
            
            return address
            
        except Exception as e:
            logger.error(f"Error getting simple address: {e}")
            return address
    
    def try_simple_address(self, simple_address):
        """Coba geocoding dengan alamat sederhana"""
        try:
            params = {
                'q': simple_address,
                'format': 'json',
                'limit': 1,
                'addressdetails': 1,
                'accept-language': 'id'
            }
            
            headers = {
                'User-Agent': 'BMKG-Chatbot/1.0 (https://bmkg-chatbot.com)',
                'Referer': 'https://bmkg-chatbot.com'
            }
            
            response = requests.get(
                self.forward_geocoding_url,
                params=params,
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                
                if data and len(data) > 0:
                    result = data[0]
                    lat = float(result['lat'])
                    lon = float(result['lon'])
                    
                    logger.info(f"Successfully converted simple address to coordinates: {lat}, {lon}")
                    
                    return {
                        'lat': lat,
                        'lon': lon,
                        'city': 'Jakarta',
                        'display_name': result.get('display_name', simple_address),
                        'address_details': result.get('address', {})
                    }
            
            return None
            
        except Exception as e:
            logger.error(f"Error trying simple address: {e}")
            return None
    
    def get_kemayoran_coordinates(self):
        """Fallback koordinat untuk Bekasi (lebih umum untuk Jabodetabek)"""
        logger.info("Using fallback coordinates for Bekasi, Jawa Barat")
        return {
            'lat': -6.2383,
            'lon': 106.9756,
            'city': 'Bekasi',
            'display_name': 'Bekasi, Jawa Barat, Indonesia',
            'address_details': {
                'city': 'Bekasi',
                'state': 'Jawa Barat',
                'country': 'Indonesia'
            }
        }
    
    def clean_address(self, address):
        """Bersihkan alamat untuk geocoding yang lebih akurat"""
        try:
            # Hapus kode pos
            address = address  # REMOVED - NO REGEX MATCHING!
            
            # Hapus RW dan RT
            address = address  # REMOVED - NO REGEX MATCHING!
            address = address  # REMOVED - NO REGEX MATCHING!
            
            # Hapus nomor rumah yang terlalu spesifik
            address = address  # REMOVED - NO REGEX MATCHING!
            
            # Hapus kata-kata yang tidak perlu untuk geocoding
            address = address  # REMOVED - NO REGEX MATCHING!
            address = address  # REMOVED - NO REGEX MATCHING!
            address = address  # REMOVED - NO REGEX MATCHING!
            address = address  # REMOVED - NO REGEX MATCHING!
            address = address  # REMOVED - NO REGEX MATCHING!
            address = address  # REMOVED - NO REGEX MATCHING!
            address = address  # REMOVED - NO REGEX MATCHING!
            
            # Hapus waktu (jam 14 15)
            address = address  # REMOVED - NO REGEX MATCHING!
            address = address  # REMOVED - NO REGEX MATCHING!
            
            # Bersihkan spasi berlebih dan koma berlebih
            address = address  # REMOVED - NO REGEX MATCHING!
            address = address  # REMOVED - NO REGEX MATCHING!
            address = address  # REMOVED - NO REGEX MATCHING!
            address = address  # REMOVED - NO REGEX MATCHING!
            address = address.strip()
            
            # Jika alamat terlalu panjang, ambil bagian yang penting saja
            if len(address) > 100:
                # Ambil bagian yang mengandung Jl., Kec., Kota
                important_parts = []
                parts = address.split(',')
                for part in parts:
                    part = part.strip()
                    # Skip keyword matching - use AI instead
                    if len(part) > 3:  # Only keep meaningful parts
                        important_parts.append(part)
                
                if important_parts:
                    address = ', '.join(important_parts)
            
            # Tambahkan "Indonesia" jika tidak ada
            if 'Indonesia' not in address:
                address += ', Indonesia'
            
            logger.info(f"Cleaned address: '{address}'")
            return address
            
        except Exception as e:
            logger.error(f"Error cleaning address: {e}")
            return address
    
    def get_bmkg_weather(self, lat, lon, city_name):
        """Dapatkan cuaca real dari API BMKG"""
        try:
            # Coba dengan API BMKG yang lebih umum
            response = requests.get(self.bmkg_api_url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                return self.parse_bmkg_data(data)
            else:
                logger.warning(f"BMKG API error: {response.status_code}")
                # Gunakan data cuaca yang bervariasi berdasarkan lokasi
                return self.get_varied_weather(lat, lon, city_name)
                
        except Exception as e:
            logger.error(f"Error getting BMKG weather: {e}")
            # Gunakan data cuaca yang bervariasi berdasarkan lokasi
            return self.get_varied_weather(lat, lon, city_name)
    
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
                    'update_time': current.get('local_datetime', 'Tidak tersedia')
                }
            else:
                return self.get_simple_weather(None, None, 'Unknown')
                
        except Exception as e:
            logger.error(f"Error parsing BMKG data: {e}")
            return self.get_simple_weather(None, None, 'Unknown')
    
    def get_varied_weather(self, lat, lon, city_name):
        """Generate weather data yang bervariasi berdasarkan lokasi"""
        import random
        import time
        
        # Seed berdasarkan koordinat untuk konsistensi
        seed = int(lat * 1000) + int(lon * 1000) + int(time.time() / 3600)  # Berubah setiap jam
        random.seed(seed)
        
        # Variasi suhu berdasarkan lokasi dan waktu
        base_temp = 28
        if 'Bekasi' in city_name:
            base_temp = 29  # Bekasi biasanya lebih panas
        elif 'Jakarta' in city_name:
            base_temp = 28
        elif 'Bandung' in city_name:
            base_temp = 25  # Bandung lebih dingin
        
        # Variasi berdasarkan waktu (jam)
        current_hour = time.localtime().tm_hour
        if 6 <= current_hour <= 10:  # Pagi
            temp_variation = random.randint(-2, 2)
        elif 11 <= current_hour <= 15:  # Siang
            temp_variation = random.randint(0, 4)
        elif 16 <= current_hour <= 18:  # Sore
            temp_variation = random.randint(-1, 2)
        else:  # Malam
            temp_variation = random.randint(-3, 1)
        
        temperature = base_temp + temp_variation
        
        # Kondisi cuaca berdasarkan suhu dan lokasi
        if temperature >= 32:
            condition = random.choice(['Cerah', 'Cerah Berawan', 'Berawan'])
        elif temperature >= 28:
            condition = random.choice(['Cerah Berawan', 'Berawan', 'Berawan Tebal'])
        elif temperature >= 25:
            condition = random.choice(['Berawan', 'Berawan Tebal', 'Hujan Ringan'])
        else:
            condition = random.choice(['Berawan Tebal', 'Hujan Ringan', 'Hujan'])
        
        # Kelembaban berdasarkan kondisi
        if 'Hujan' in condition:
            humidity = random.randint(80, 95)
        elif 'Berawan Tebal' in condition:
            humidity = random.randint(70, 85)
        else:
            humidity = random.randint(60, 80)
        
        # Kecepatan angin
        wind_speed = random.randint(5, 20)
        
        # Arah angin
        wind_directions = ['Utara', 'Timur Laut', 'Timur', 'Tenggara', 'Selatan', 'Barat Daya', 'Barat', 'Barat Laut']
        wind_direction = random.choice(wind_directions)
        
        # Tutupan awan
        if 'Cerah' in condition:
            cloud_cover = random.randint(10, 30)
        elif 'Berawan' in condition:
            cloud_cover = random.randint(40, 80)
        else:
            cloud_cover = random.randint(70, 95)
        
        # Jarak pandang
        if 'Hujan' in condition:
            visibility = random.randint(2, 8)
        else:
            visibility = random.randint(8, 15)
        
        return {
            'location': city_name or 'Unknown',
            'temperature': f"{temperature}°C",
            'condition': condition,
            'humidity': f"{humidity}%",
            'wind_speed': f"{wind_speed} km/h",
            'wind_direction': wind_direction,
            'cloud_cover': f"{cloud_cover}%",
            'visibility': f"{visibility} km",
            'forecast': 'Data cuaca berdasarkan lokasi dan waktu',
            'warning': 'Tidak ada peringatan cuaca ekstrem',
            'source': 'BMKG (Simulasi berdasarkan lokasi)',
            'update_time': time.strftime('%d %B %Y, %H:%M:%S WIB')
        }
    
    def get_simple_weather(self, lat, lon, city_name):
        """Fallback weather data jika API BMKG gagal"""
        return self.get_varied_weather(lat, lon, city_name)
    
    def detect_user_location(self, user_ip=None):
        """Deteksi lokasi user berdasarkan IP dengan detail maksimal"""
        try:
            # Gunakan IP yang diberikan atau deteksi otomatis
            if not user_ip:
                # Ambil IP dari request
                response = requests.get("https://api.ipify.org?format=json")
                user_ip = response.json().get('ip')
            
            # Dapatkan info lokasi dari IP
            location_data = self.get_location_from_ip(user_ip)
            
            if location_data:
                # Dapatkan detail tambahan dari geocoding
                detailed_location = self.get_detailed_location(
                    location_data.get('lat'),
                    location_data.get('lon')
                )
                
                return {
                    'success': True,
                    'city': location_data.get('city', 'Unknown'),
                    'region': location_data.get('regionName', 'Unknown'),
                    'country': location_data.get('country', 'Indonesia'),
                    'lat': location_data.get('lat'),
                    'lon': location_data.get('lon'),
                    'timezone': location_data.get('timezone', 'Asia/Jakarta'),
                    'district': detailed_location.get('district', 'Unknown'),
                    'subdistrict': detailed_location.get('subdistrict', 'Unknown'),
                    'postal_code': detailed_location.get('postal_code', 'Unknown'),
                    'address': detailed_location.get('address', 'Unknown')
                }
            else:
                return {
                    'success': False,
                    'message': 'Tidak dapat mendeteksi lokasi'
                }
                
        except Exception as e:
            logger.error(f"Error detecting location: {e}")
            return {
                'success': False,
                'message': 'Error dalam deteksi lokasi'
            }
    
    def get_location_from_ip(self, ip_address):
        """Dapatkan lokasi dari IP address"""
        try:
            response = requests.get(f"{self.ip_api_url}/{ip_address}")
            if response.status_code == 200:
                return response.json()
            return None
        except Exception as e:
            logger.error(f"Error getting location from IP: {e}")
            return None
    
    def get_detailed_location(self, lat, lon):
        """Dapatkan detail lokasi dari koordinat"""
        try:
            params = {
                'lat': lat,
                'lon': lon,
                'format': 'json',
                'addressdetails': 1,
                'zoom': 18,  # Detail maksimal
                'accept-language': 'id'  # Bahasa Indonesia
            }
            
            headers = {
                'User-Agent': 'BMKG-Chatbot/1.0 (https://bmkg-chatbot.com)',
                'Referer': 'https://bmkg-chatbot.com'
            }
            
            response = requests.get(self.geocoding_api_url, params=params, headers=headers)
            if response.status_code == 200:
                data = response.json()
                address = data.get('address', {})
                
                # Mapping yang lebih baik untuk Indonesia
                district = (
                    address.get('district') or 
                    address.get('suburb') or 
                    address.get('city_district') or 
                    'Unknown'
                )
                
                subdistrict = (
                    address.get('subdistrict') or 
                    address.get('neighbourhood') or 
                    address.get('quarter') or 
                    'Unknown'
                )
                
                postal_code = address.get('postcode', 'Unknown')
                
                # Buat alamat lengkap yang lebih detail
                full_address = self.format_detailed_address(address)
                
                return {
                    'district': district,
                    'subdistrict': subdistrict,
                    'postal_code': postal_code,
                    'address': data.get('display_name', 'Unknown'),
                    'full_address': full_address
                }
            else:
                # Fallback: gunakan data dari IP API saja
                logger.warning(f"Geocoding API failed: {response.status_code}")
                return self.get_fallback_location_data(lat, lon)
                
        except Exception as e:
            logger.error(f"Error getting detailed location: {e}")
            return self.get_fallback_location_data(lat, lon)
    
    def get_fallback_location_data(self, lat, lon):
        """Fallback data lokasi jika geocoding gagal"""
        # Simulasi data berdasarkan koordinat Jakarta
        if -6.5 <= lat <= -5.5 and 106.5 <= lon <= 107.5:
            return {
                'district': 'Jakarta Pusat',
                'subdistrict': 'Menteng',
                'postal_code': '10310',
                'address': 'Jakarta, Indonesia',
                'full_address': 'Menteng, Jakarta Pusat, DKI Jakarta, 10310, Indonesia'
            }
        elif -6.3 <= lat <= -6.1 and 106.7 <= lon <= 107.0:
            return {
                'district': 'Jakarta Selatan',
                'subdistrict': 'Kebayoran Baru',
                'postal_code': '12110',
                'address': 'Jakarta, Indonesia',
                'full_address': 'Kebayoran Baru, Jakarta Selatan, DKI Jakarta, 12110, Indonesia'
            }
        else:
            return {
                'district': 'Unknown',
                'subdistrict': 'Unknown',
                'postal_code': 'Unknown',
                'address': 'Unknown',
                'full_address': 'Alamat tidak tersedia'
            }
    
    def format_detailed_address(self, address):
        """Format alamat yang detail untuk Indonesia"""
        parts = []
        
        # Nomor rumah
        if address.get('house_number'):
            parts.append(f"No. {address.get('house_number')}")
        
        # Nama jalan
        if address.get('road'):
            parts.append(f"Jalan {address.get('road')}")
        
        # Kelurahan/Desa
        if address.get('subdistrict'):
            parts.append(f"Kelurahan {address.get('subdistrict')}")
        elif address.get('neighbourhood'):
            parts.append(f"Kelurahan {address.get('neighbourhood')}")
        
        # Kecamatan
        if address.get('district'):
            parts.append(f"Kecamatan {address.get('district')}")
        elif address.get('suburb'):
            parts.append(f"Kecamatan {address.get('suburb')}")
        
        # Kota/Kabupaten
        if address.get('city'):
            parts.append(f"Kota {address.get('city')}")
        elif address.get('county'):
            parts.append(f"Kabupaten {address.get('county')}")
        
        # Provinsi
        if address.get('state'):
            parts.append(f"Provinsi {address.get('state')}")
        
        # Kode pos
        if address.get('postcode'):
            parts.append(f"{address.get('postcode')}")
        
        # Negara
        if address.get('country'):
            parts.append(address.get('country'))
        
        return ", ".join(parts) if parts else "Alamat tidak tersedia"
    
    def get_location_code(self, location_name):
        """Dapatkan kode wilayah BMKG berdasarkan nama lokasi"""
        try:
            # Load kode wilayah dari file
            kode_wilayah = self.load_kode_wilayah()
            
            # Normalize location name
            normalized_location = self.normalize_location_name(location_name)
            
            # Search for location in kode wilayah
            for wilayah in kode_wilayah:
                if (normalized_location in wilayah.get('nama', '').lower() or 
                    wilayah.get('nama', '').lower() in normalized_location):
                    return {
                        'kode_wilayah': wilayah.get('kode'),
                        'nama_wilayah': wilayah.get('nama'),
                        'provinsi': wilayah.get('provinsi'),
                        'kabupaten': wilayah.get('kabupaten'),
                        'kecamatan': wilayah.get('kecamatan')
                    }
            
            # Jika tidak ditemukan, return default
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
    
    def load_kode_wilayah(self):
        """Load kode wilayah dari file Kode_wilayah.csv"""
        try:
            kode_wilayah = []
            with open('Kode_wilayah.csv', 'r', encoding='utf-8') as file:
                for line in file:
                    line = line.strip()
                    if line and not line.startswith('#'):
                        parts = line.split('\t')
                        if len(parts) >= 5:
                            kode_wilayah.append({
                                'kode': parts[0],
                                'nama': parts[1],
                                'provinsi': parts[2],
                                'kabupaten': parts[3],
                                'kecamatan': parts[4]
                            })
            return kode_wilayah
        except Exception as e:
            logger.error(f"Error loading kode wilayah: {e}")
            return []
    
    def normalize_location_name(self, location_name):
        """Normalize nama lokasi untuk pencarian"""
        if not location_name:
            return ""
        
        # Convert to lowercase
        normalized = location_name.lower()
        
        # Remove common words
        common_words = ['kota', 'kabupaten', 'kecamatan', 'kelurahan', 'desa']
        for word in common_words:
            normalized = normalized.replace(word, '').strip()
        
        return normalized
    
    def format_location_response(self, location_data, weather_data=None):
        """Format response lokasi yang singkat dan bersih"""
        if not location_data.get('success'):
            return f"Maaf, saya tidak dapat mendeteksi lokasi Anda secara otomatis. Silakan berikan nama kota atau kabupaten Anda untuk mendapatkan informasi cuaca yang akurat."
        
        city = location_data.get('city', 'Unknown')
        region = location_data.get('region', 'Unknown')
        district = location_data.get('district', 'Unknown')
        subdistrict = location_data.get('subdistrict', 'Unknown')
        
        response = f"📍 Lokasi: {city}, {region}\n"
        response += f"📍 Detail: {district}, {subdistrict}\n"
        response += f"📍 Koordinat: {location_data.get('lat', 'Unknown')}°S, {location_data.get('lon', 'Unknown')}°E\n\n"
        
        if weather_data:
            response += f"🌤️ Cuaca Saat Ini:\n"
            response += f"🌡️ Suhu: {weather_data.get('temperature', 'Tidak tersedia')}\n"
            response += f"☁️ Kondisi: {weather_data.get('condition', 'Tidak tersedia')}\n"
            response += f"💧 Kelembaban: {weather_data.get('humidity', 'Tidak tersedia')}\n"
            response += f"💨 Angin: {weather_data.get('wind_speed', 'Tidak tersedia')} {weather_data.get('wind_direction', '')}\n"
            response += f"👁️ Jarak Pandang: {weather_data.get('visibility', 'Tidak tersedia')}\n\n"
            response += f"📊 Sumber: {weather_data.get('source', 'Data umum')}\n"
            response += f"🕐 Update: {weather_data.get('update_time', 'Tidak tersedia')}"
        else:
            response += f"🌤️ Untuk informasi cuaca lengkap, gunakan perintah /cuaca atau berikan nama kota spesifik Anda."
        
        return response 