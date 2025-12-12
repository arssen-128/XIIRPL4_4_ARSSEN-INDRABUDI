import requests
import json
import logging
from datetime import datetime, timezone, timedelta
import xml.etree.ElementTree as ET

logger = logging.getLogger(__name__)

class EarthquakeHandler:
    """Handler untuk data gempa real-time dari BMKG dengan real-time date/time detection"""
    
    def __init__(self):
        # API endpoints BMKG untuk gempa (update sesuai website resmi)
        self.BMKG_BASE_URL = "https://data.bmkg.go.id/DataMKG/TEWS"
        self.AUTOGEMPA_URL = "https://data.bmkg.go.id/DataMKG/TEWS/autogempa.json"
        self.GEMPATERKINI_URL = "https://data.bmkg.go.id/DataMKG/TEWS/gempaterkini.json"
        self.GEMPADIRASAKAN_URL = "https://data.bmkg.go.id/DataMKG/TEWS/gempadirasakan.json"
        
        # Timezone Indonesia
        self.WIB_TIMEZONE = timezone(timedelta(hours=7))
        
    def get_current_time(self):
        """Dapatkan waktu real-time sekarang dalam format Indonesia"""
        try:
            # Waktu UTC
            utc_now = datetime.now(timezone.utc)
            
            # Konversi ke WIB
            wib_now = utc_now.astimezone(self.WIB_TIMEZONE)
            
            # Format waktu Indonesia
            time_formats = {
                'full_datetime': wib_now.strftime("%d %B %Y, %H:%M:%S WIB"),
                'date': wib_now.strftime("%d %B %Y"),
                'time': wib_now.strftime("%H:%M:%S WIB"),
                'day': wib_now.strftime("%A"),
                'iso_datetime': wib_now.isoformat(),
                'utc_datetime': utc_now.isoformat(),
                'day_name': self.get_day_name_id(wib_now.strftime("%A")),
                'month_name': self.get_month_name_id(wib_now.strftime("%B"))
            }
            
            return {
                'success': True,
                'wib': time_formats,
                'utc': utc_now.isoformat(),
                'timestamp': wib_now.timestamp(),
                'current_time': f"Sekarang adalah {time_formats['day_name']}, {time_formats['full_datetime']}"
            }
            
        except Exception as e:
            logger.error(f"Error getting current time: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_day_name_id(self, day_name):
        """Konversi nama hari ke Bahasa Indonesia"""
        day_mapping = {
            'Monday': 'Senin',
            'Tuesday': 'Selasa', 
            'Wednesday': 'Rabu',
            'Thursday': 'Kamis',
            'Friday': 'Jumat',
            'Saturday': 'Sabtu',
            'Sunday': 'Minggu'
        }
        return day_mapping.get(day_name, day_name)
    
    def get_month_name_id(self, month_name):
        """Konversi nama bulan ke Bahasa Indonesia"""
        month_mapping = {
            'January': 'Januari',
            'February': 'Februari',
            'March': 'Maret',
            'April': 'April',
            'May': 'Mei',
            'June': 'Juni',
            'July': 'Juli',
            'August': 'Agustus',
            'September': 'September',
            'October': 'Oktober',
            'November': 'November',
            'December': 'Desember'
        }
        return month_mapping.get(month_name, month_name)
    
    def get_latest_earthquake(self):
        """Ambil data gempa terbaru dari BMKG"""
        try:
            logger.info(f"Fetching latest earthquake from: {self.AUTOGEMPA_URL}")
            
            # Tambahkan headers untuk request yang lebih baik
            headers = {
                'User-Agent': 'BMKG-Chatbot/1.0 (https://bmkg-chatbot.com)',
                'Accept': 'application/json',
                'Referer': 'https://data.bmkg.go.id/gempabumi/'
            }
            
            response = requests.get(self.AUTOGEMPA_URL, headers=headers, timeout=15)
            
            logger.info(f"Response status: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                logger.info(f"Raw data: {data}")
                return self.parse_autogempa_data(data)
            else:
                logger.error(f"BMKG API error: {response.status_code} - {response.text}")
                return self.get_fallback_earthquake_data()
                
        except Exception as e:
            logger.error(f"Error fetching latest earthquake: {e}")
            return self.get_fallback_earthquake_data()
    
    def get_recent_earthquakes(self, limit=5):
        """Ambil daftar gempa terkini (M 5.0+)"""
        try:
            logger.info(f"Fetching recent earthquakes from: {self.GEMPATERKINI_URL}")
            
            headers = {
                'User-Agent': 'BMKG-Chatbot/1.0 (https://bmkg-chatbot.com)',
                'Accept': 'application/json',
                'Referer': 'https://data.bmkg.go.id/gempabumi/'
            }
            
            response = requests.get(self.GEMPATERKINI_URL, headers=headers, timeout=15)
            
            logger.info(f"Response status: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                logger.info(f"Raw data: {data}")
                return self.parse_gempaterkini_data(data, limit)
            else:
                logger.error(f"BMKG API error: {response.status_code} - {response.text}")
                return self.get_fallback_earthquake_list(limit)
                
        except Exception as e:
            logger.error(f"Error fetching recent earthquakes: {e}")
            return self.get_fallback_earthquake_list(limit)
    
    def get_felt_earthquakes(self, limit=5):
        """Ambil daftar gempa yang dirasakan"""
        try:
            logger.info(f"Fetching felt earthquakes from: {self.GEMPADIRASAKAN_URL}")
            
            headers = {
                'User-Agent': 'BMKG-Chatbot/1.0 (https://bmkg-chatbot.com)',
                'Accept': 'application/json',
                'Referer': 'https://data.bmkg.go.id/gempabumi/'
            }
            
            response = requests.get(self.GEMPADIRASAKAN_URL, headers=headers, timeout=15)
            
            logger.info(f"Response status: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                logger.info(f"Raw data: {data}")
                return self.parse_gempadirasakan_data(data, limit)
            else:
                logger.error(f"BMKG API error: {response.status_code} - {response.text}")
                return self.get_fallback_felt_earthquakes(limit)
                
        except Exception as e:
            logger.error(f"Error fetching felt earthquakes: {e}")
            return self.get_fallback_felt_earthquakes(limit)
    
    def get_earthquake_data_with_context(self, user_location=None):
        """Ambil data gempa dengan konteks waktu dan lokasi user"""
        try:
            # Dapatkan waktu real-time
            current_time = self.get_current_time()
            
            # Ambil data gempa terbaru
            latest_earthquake = self.get_latest_earthquake()
            
            # Ambil daftar gempa terkini
            recent_earthquakes = self.get_recent_earthquakes(limit=3)
            
            # Ambil gempa yang dirasakan
            felt_earthquakes = self.get_felt_earthquakes(limit=3)
            
            return {
                'success': True,
                'current_time': current_time,
                'latest_earthquake': latest_earthquake,
                'recent_earthquakes': recent_earthquakes,
                'felt_earthquakes': felt_earthquakes,
                'user_location': user_location,
                'source': 'BMKG (Badan Meteorologi, Klimatologi, dan Geofisika)',
                'update_time': current_time.get('wib', {}).get('full_datetime', 'N/A')
            }
            
        except Exception as e:
            logger.error(f"Error getting earthquake data with context: {e}")
            return {
                'success': False,
                'error': str(e),
                'current_time': self.get_current_time(),
                'source': 'BMKG (Badan Meteorologi, Klimatologi, dan Geofisika)'
            }
    
    def parse_autogempa_data(self, data):
        """Parse data gempa terbaru dari BMKG"""
        try:
            logger.info(f"Parsing autogempa data structure: {list(data.keys()) if isinstance(data, dict) else 'Not a dict'}")
            
            # Coba berbagai format data yang mungkin
            gempa_data = None
            
            # Format 1: Infogempa.gempa
            if 'Infogempa' in data and 'gempa' in data['Infogempa']:
                gempa_data = data['Infogempa']['gempa']
                logger.info("Using Infogempa.gempa format")
            
            # Format 2: Langsung gempa
            elif 'gempa' in data:
                gempa_data = data['gempa']
                logger.info("Using direct gempa format")
            
            # Format 3: Data langsung
            elif isinstance(data, dict) and any(key in data for key in ['Tanggal', 'Jam', 'Magnitude']):
                gempa_data = data
                logger.info("Using direct data format")
            
            if gempa_data:
                # Parse koordinat
                coordinates = gempa_data.get('Coordinates', '')
                if coordinates and ',' in coordinates:
                    coords = coordinates.split(',')
                    latitude = coords[0].strip() if len(coords) > 0 else 'N/A'
                    longitude = coords[1].strip() if len(coords) > 1 else 'N/A'
                else:
                    latitude = gempa_data.get('Lintang', 'N/A')
                    longitude = gempa_data.get('Bujur', 'N/A')
                
                # Parse waktu
                tanggal = gempa_data.get('Tanggal', 'N/A')
                jam = gempa_data.get('Jam', 'N/A')
                datetime_str = f"{tanggal} {jam}" if tanggal != 'N/A' and jam != 'N/A' else 'N/A'
                
                # Buat info string yang informatif
                info = f"Magnitudo {gempa_data.get('Magnitude', 'N/A')} - {gempa_data.get('Wilayah', 'N/A')} - {datetime_str}"
                
                return {
                    'success': True,
                    'type': 'latest_earthquake',
                    'info': info,
                    'data': {
                        'datetime': datetime_str,
                        'date': tanggal,
                        'time': jam,
                        'magnitude': gempa_data.get('Magnitude', 'N/A'),
                        'depth': gempa_data.get('Kedalaman', 'N/A'),
                        'location': gempa_data.get('Wilayah', 'N/A'),
                        'coordinates': {
                            'latitude': latitude,
                            'longitude': longitude
                        },
                        'potency': gempa_data.get('Potensi', 'N/A'),
                        'shakemap_url': gempa_data.get('Shakemap', 'N/A'),
                        'source': 'BMKG API - Data Gempa Terbaru'
                    }
                }
            else:
                logger.warning(f"Unknown data format: {data}")
                return self.get_fallback_earthquake_data()
                
        except Exception as e:
            logger.error(f"Error parsing autogempa data: {e}")
            return self.get_fallback_earthquake_data()
    
    def parse_gempaterkini_data(self, data, limit=5):
        """Parse data gempa terkini (M 5.0+)"""
        try:
            logger.info(f"Parsing gempaterkini data structure: {list(data.keys()) if isinstance(data, dict) else 'Not a dict'}")
            
            earthquakes = []
            
            # Coba berbagai format data yang mungkin
            gempa_list = []
            
            # Format 1: Infogempa.gempa
            if 'Infogempa' in data and 'gempa' in data['Infogempa']:
                gempa_list = data['Infogempa']['gempa']
                logger.info("Using Infogempa.gempa format")
            
            # Format 2: Langsung gempa
            elif 'gempa' in data:
                gempa_list = data['gempa']
                logger.info("Using direct gempa format")
            
            # Format 3: Data langsung array
            elif isinstance(data, list):
                gempa_list = data
                logger.info("Using direct array format")
            
            if gempa_list:
                # Pastikan gempa_list adalah list
                if not isinstance(gempa_list, list):
                    gempa_list = [gempa_list]
                
                for i, gempa in enumerate(gempa_list[:limit]):
                    # Parse koordinat dengan lebih robust
                    coordinates = gempa.get('Coordinates', '')
                    if coordinates and ',' in coordinates:
                        coords = coordinates.split(',')
                        latitude = coords[0].strip() if len(coords) > 0 else 'N/A'
                        longitude = coords[1].strip() if len(coords) > 1 else 'N/A'
                    else:
                        latitude = gempa.get('Lintang', 'N/A')
                        longitude = gempa.get('Bujur', 'N/A')
                    
                    earthquake = {
                        'datetime': f"{gempa.get('Tanggal', 'N/A')} {gempa.get('Jam', 'N/A')}",
                        'date': gempa.get('Tanggal', 'N/A'),
                        'time': gempa.get('Jam', 'N/A'),
                        'magnitude': gempa.get('Magnitude', 'N/A'),
                        'depth': gempa.get('Kedalaman', 'N/A'),
                        'location': gempa.get('Wilayah', 'N/A'),
                        'coordinates': {
                            'latitude': latitude,
                            'longitude': longitude
                        },
                        'potency': gempa.get('Potensi', 'N/A')
                    }
                    earthquakes.append(earthquake)
                
                logger.info(f"Successfully parsed {len(earthquakes)} earthquakes")
            else:
                logger.warning(f"Unknown data format: {data}")
            
            return {
                'success': True,
                'type': 'recent_earthquakes',
                'count': len(earthquakes),
                'data': earthquakes,
                'source': 'BMKG API - Daftar 15 Gempabumi M 5.0+'
            }
            
        except Exception as e:
            logger.error(f"Error parsing gempaterkini data: {e}")
            return self.get_fallback_earthquake_list(limit)
    
    def parse_gempadirasakan_data(self, data, limit=5):
        """Parse data gempa yang dirasakan"""
        try:
            logger.info(f"Parsing gempadirasakan data structure: {list(data.keys()) if isinstance(data, dict) else 'Not a dict'}")
            
            earthquakes = []
            
            # Coba berbagai format data yang mungkin
            gempa_list = []
            
            # Format 1: Infogempa.gempa
            if 'Infogempa' in data and 'gempa' in data['Infogempa']:
                gempa_list = data['Infogempa']['gempa']
                logger.info("Using Infogempa.gempa format")
            
            # Format 2: Langsung gempa
            elif 'gempa' in data:
                gempa_list = data['gempa']
                logger.info("Using direct gempa format")
            
            # Format 3: Data langsung array
            elif isinstance(data, list):
                gempa_list = data
                logger.info("Using direct array format")
            
            if gempa_list:
                # Pastikan gempa_list adalah list
                if not isinstance(gempa_list, list):
                    gempa_list = [gempa_list]
                
                for i, gempa in enumerate(gempa_list[:limit]):
                    # Parse koordinat dengan lebih robust
                    coordinates = gempa.get('Coordinates', '')
                    if coordinates and ',' in coordinates:
                        coords = coordinates.split(',')
                        latitude = coords[0].strip() if len(coords) > 0 else 'N/A'
                        longitude = coords[1].strip() if len(coords) > 1 else 'N/A'
                    else:
                        latitude = gempa.get('Lintang', 'N/A')
                        longitude = gempa.get('Bujur', 'N/A')
                    
                    earthquake = {
                        'datetime': f"{gempa.get('Tanggal', 'N/A')} {gempa.get('Jam', 'N/A')}",
                        'date': gempa.get('Tanggal', 'N/A'),
                        'time': gempa.get('Jam', 'N/A'),
                        'magnitude': gempa.get('Magnitude', 'N/A'),
                        'depth': gempa.get('Kedalaman', 'N/A'),
                        'location': gempa.get('Wilayah', 'N/A'),
                        'coordinates': {
                            'latitude': latitude,
                            'longitude': longitude
                        },
                        'felt_areas': gempa.get('Dirasakan', 'N/A'),
                        'mmi_scale': gempa.get('MMI', 'N/A')
                    }
                    earthquakes.append(earthquake)
            
            return {
                'success': True,
                'type': 'felt_earthquakes',
                'count': len(earthquakes),
                'data': earthquakes,
                'source': 'BMKG API - Daftar 15 Gempabumi Dirasakan'
            }
            
        except Exception as e:
            logger.error(f"Error parsing gempadirasakan data: {e}")
            return self.get_fallback_felt_earthquakes(limit)
    
    def get_fallback_earthquake_data(self):
        """Data fallback untuk gempa terbaru"""
        return {
            'success': False,
            'type': 'latest_earthquake',
            'data': {
                'datetime': 'Data tidak tersedia',
                'date': 'N/A',
                'time': 'N/A',
                'magnitude': 'N/A',
                'depth': 'N/A',
                'location': 'N/A',
                'coordinates': {
                    'latitude': 'N/A',
                    'longitude': 'N/A'
                },
                'potency': 'N/A',
                'shakemap_url': 'N/A',
                'source': 'Data fallback - BMKG API tidak tersedia'
            }
        }
    
    def get_fallback_earthquake_list(self, limit=5):
        """Data fallback untuk daftar gempa"""
        return {
            'success': False,
            'type': 'recent_earthquakes',
            'count': 0,
            'data': [],
            'source': 'Data fallback - BMKG API tidak tersedia'
        }
    
    def get_fallback_felt_earthquakes(self, limit=5):
        """Data fallback untuk gempa yang dirasakan"""
        return {
            'success': False,
            'type': 'felt_earthquakes',
            'count': 0,
            'data': [],
            'source': 'Data fallback - BMKG API tidak tersedia'
        }
    
    def format_earthquake_response(self, earthquake_data, current_time=None):
        """Format response gempa untuk AI"""
        if not earthquake_data.get('success'):
            return "Maaf, data gempa tidak tersedia saat ini. Silakan coba lagi nanti."
        
        # Dapatkan waktu sekarang jika tidak disediakan
        if not current_time:
            current_time = self.get_current_time()
        
        current_time_str = current_time.get('wib', {}).get('full_datetime', 'N/A')
        
        if earthquake_data.get('type') == 'latest_earthquake':
            data = earthquake_data.get('data', {})
            
            response = f"""🌍 **GEMPA TERBARU - BMKG**

**⏰ Waktu Kejadian:** {data.get('datetime', 'N/A')}
**📍 Lokasi:** {data.get('location', 'N/A')}
**🌡️ Magnitudo:** {data.get('magnitude', 'N/A')}
**⬇️ Kedalaman:** {data.get('depth', 'N/A')}
**🌐 Koordinat:** {data.get('coordinates', {}).get('latitude', 'N/A')}, {data.get('coordinates', {}).get('longitude', 'N/A')}
**⚠️ Potensi:** {data.get('potency', 'N/A')}

**🕐 Waktu Sekarang:** {current_time_str}
**📊 Sumber:** {data.get('source', 'BMKG')}"""
            
        elif earthquake_data.get('type') == 'recent_earthquakes':
            earthquakes = earthquake_data.get('data', [])
            
            response = f"""🌍 **DAFTAR GEMPA TERKINI (M 5.0+) - BMKG**

**🕐 Waktu Sekarang:** {current_time_str}
**📊 Total Data:** {len(earthquakes)} gempa terbaru

"""
            
            for i, eq in enumerate(earthquakes, 1):
                response += f"""**{i}. Gempa #{i}**
⏰ **Waktu:** {eq.get('datetime', 'N/A')}
📍 **Lokasi:** {eq.get('location', 'N/A')}
🌡️ **Magnitudo:** {eq.get('magnitude', 'N/A')}
⬇️ **Kedalaman:** {eq.get('depth', 'N/A')}
⚠️ **Potensi:** {eq.get('potency', 'N/A')}

"""
            
            response += f"**📊 Sumber:** {earthquake_data.get('source', 'BMKG')}"
            
        elif earthquake_data.get('type') == 'felt_earthquakes':
            earthquakes = earthquake_data.get('data', [])
            
            response = f"""🌍 **DAFTAR GEMPA DIRASAKAN - BMKG**

**🕐 Waktu Sekarang:** {current_time_str}
**📊 Total Data:** {len(earthquakes)} gempa dirasakan

"""
            
            for i, eq in enumerate(earthquakes, 1):
                response += f"""**{i}. Gempa #{i}**
⏰ **Waktu:** {eq.get('datetime', 'N/A')}
📍 **Lokasi:** {eq.get('location', 'N/A')}
🌡️ **Magnitudo:** {eq.get('magnitude', 'N/A')}
⬇️ **Kedalaman:** {eq.get('depth', 'N/A')}
🌊 **Dirasakan:** {eq.get('felt_areas', 'N/A')}
📏 **Skala MMI:** {eq.get('mmi_scale', 'N/A')}

"""
            
            response += f"**📊 Sumber:** {earthquake_data.get('source', 'BMKG')}"
        
        else:
            response = "Data gempa tidak dikenali."
        
        return response 