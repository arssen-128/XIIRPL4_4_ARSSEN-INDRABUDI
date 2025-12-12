# 🌟 BMKG AI Chatbot - Asisten Cerdas dengan Intent Detection Otomatis

Chatbot interaktif untuk BMKG dengan sistem **Intent Detection Otomatis** yang menggunakan AI untuk mendeteksi maksud user dan secara otomatis mengambil data BMKG yang relevan.

## 🎯 Konsep Utama

### 🤖 Intent Detection Otomatis
- **Natural Language Processing** - User bisa bertanya secara natural tanpa command
- **Automatic Intent Detection** - AI otomatis mendeteksi apakah user butuh data cuaca, gempa, atau informasi BMKG
- **Smart Data Fetching** - Sistem otomatis mengambil data dari API BMKG sesuai intent
- **Context-Aware Responses** - AI memberikan jawaban yang kontekstual dengan data BMKG

### 🔄 Alur Sistem (Flowchart)
```
User Input → AI Intent Detection → Jika butuh data BMKG → Fetch API BMKG → Inject ke AI → Response ke User
```

**Tidak ada lagi sistem command `/cuaca`, `/gempa` - semuanya natural language!**

## 🏗️ Arsitektur Sistem

### 📁 Struktur Proyek
```
BMKG/
├── app.py                    # Main Flask application
├── requirements.txt          # Dependencies Python
├── README.md                # Dokumentasi proyek
├── start.bat                # Startup script Windows
├── start.sh                 # Startup script Linux/Mac
├── test_intent_detection.py # Test sistem intent detection
├── templates/
│   └── index.html           # Interface chatbot modern
├── static/
│   └── .gitkeep             # Assets placeholder
└── core/                    # Modular components
    ├── __init__.py          # Core module init
    ├── chatbot.py           # Main chatbot class
    ├── deepseek_ai_handler.py # Intent detection & AI processing
    ├── weather_handler.py   # Weather functionality
    ├── earthquake_handler.py # Earthquake functionality
    ├── location_handler.py  # Location & BMKG API integration
    └── education_handler.py # Education functionality
```

### 🔧 Komponen Utama

#### **core/deepseek_ai_handler.py**
- **Intent Detection** - Deteksi maksud user menggunakan AI
- **BMKG Data Integration** - Otomatis ambil data dari API BMKG
- **Smart Prompting** - Inject data BMKG ke AI untuk response yang akurat
- **Fallback System** - Sistem cadangan jika AI gagal

#### **core/location_handler.py**
- **Location Detection** - Deteksi lokasi user otomatis
- **BMKG API Integration** - Ambil data cuaca dari API BMKG resmi
- **Coordinate Mapping** - Mapping koordinat ke kode wilayah BMKG

#### **core/earthquake_handler.py**
- **Real-time Data** - Ambil data gempa terkini dari BMKG
- **Risk Assessment** - Analisis risiko gempa
- **Safety Information** - Informasi keselamatan

## 🚀 Fitur Utama

### 🌤️ Cuaca dengan Intent Detection
- **Natural Queries** - "Bagaimana cuaca hari ini?", "Suhu di Jakarta berapa?"
- **Auto Location** - Deteksi lokasi otomatis dari IP/browser
- **BMKG Data** - Data resmi dari API BMKG
- **AI Analysis** - Analisis cuaca dengan AI

### 🌍 Gempa dengan Intent Detection
- **Natural Queries** - "Ada gempa terbaru?", "Gempa terakhir kapan?"
- **Real-time Data** - Data gempa terkini dari BMKG
- **Risk Assessment** - Analisis risiko otomatis
- **Safety Tips** - Tips keselamatan pascagempa

### 📚 Edukasi Natural Language
- **Natural Queries** - "Jelaskan tentang BMKG", "Apa itu meteorologi?"
- **Interactive Learning** - Materi edukasi interaktif
- **Context-Aware** - Jawaban disesuaikan dengan level pemahaman

## 🛠️ Teknologi yang Digunakan

- **Backend**: Python Flask
- **Frontend**: HTML5, CSS3, JavaScript, Bootstrap 5
- **AI Engine**: DeepSeek AI via OpenRouter
- **Intent Detection**: Custom AI-based intent classification
- **Data Source**: API BMKG (cuaca dan gempa)
- **Location Services**: IP-based + Browser geolocation
- **UI/UX**: Modern design dengan natural language interface

## 🚀 Cara Menjalankan

### 1. Setup Environment
```bash
# Buat virtual environment
python -m venv venv

# Aktifkan virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Jalankan Aplikasi
```bash
# Jalankan Flask app
python app.py

# Buka browser dan akses
# http://localhost:5000
```

### 3. Test Sistem Intent Detection
```bash
# Test sistem intent detection
python test_intent_detection.py
```

### 4. Menggunakan Startup Scripts
```bash
# Windows
start.bat

# Linux/Mac
chmod +x start.sh
./start.sh
```

## 🎮 Cara Penggunaan

### Natural Language Queries
**Tidak perlu command lagi!** Tanyakan langsung:

#### Cuaca
- "Bagaimana cuaca hari ini?"
- "Suhu di Jakarta berapa?"
- "Apakah akan hujan?"
- "Kondisi cuaca di Bandung"

#### Gempa
- "Ada gempa terbaru?"
- "Gempa terakhir kapan?"
- "Ada gempa di Indonesia?"
- "Magnitudo gempa terbaru berapa?"

#### Informasi BMKG
- "Jelaskan tentang BMKG"
- "Apa itu meteorologi?"
- "Fungsi BMKG apa?"
- "Data apa yang disediakan BMKG?"

### Contoh Interaksi
```
User: "Bagaimana cuaca hari ini?"
AI: [Deteksi intent: weather] → [Ambil data BMKG] → [Generate response dengan data]

User: "Ada gempa terbaru?"
AI: [Deteksi intent: earthquake] → [Ambil data gempa BMKG] → [Generate response dengan data]

User: "Halo, apa kabar?"
AI: [Deteksi intent: general] → [Generate response biasa]
```

## 🤖 Sistem Intent Detection

### Alur Kerja
1. **User Input** - User mengetik pesan natural
2. **Intent Detection** - AI menganalisis maksud pesan
3. **Data Fetching** - Jika butuh data BMKG, ambil dari API
4. **Response Generation** - AI generate response dengan data BMKG
5. **User Output** - Kirim response ke user

### Intent Categories
- **weather** - Pertanyaan tentang cuaca
- **earthquake** - Pertanyaan tentang gempa
- **bmkg_data** - Pertanyaan tentang BMKG
- **general** - Percakapan umum

### Pure AI System
- **100% AI-based intent detection** - Tidak ada keyword detection
- Jika AI intent detection gagal → gunakan general intent
- Jika API BMKG gagal → gunakan data default
- Jika semua gagal → response fallback yang informatif

## 🎨 Interface Modern

### Design Features
- **Natural Language Interface** - Tidak ada command buttons
- **Example Queries** - Contoh pertanyaan yang bisa diklik
- **Responsive Design** - Berfungsi di desktop dan mobile
- **Modern UI** - Gradient, shadows, dan animasi
- **Typing Indicator** - Animasi AI sedang mengetik
- **Auto-scroll** - Otomatis scroll ke pesan terbaru

### User Experience
- **Intuitive** - Tanyakan apa saja secara natural
- **Smart** - AI otomatis deteksi maksud
- **Accurate** - Data resmi dari BMKG
- **Fast** - Response cepat dengan data real-time

## 📊 API Integration

### Data Cuaca BMKG
- **Source**: `https://api.bmkg.go.id/publik/prakiraan-cuaca`
- **Format**: JSON
- **Update**: Real-time
- **Features**: Suhu, kelembaban, angin, visibilitas

### Data Gempa BMKG
- **Source**: API BMKG
- **Format**: XML/JSON
- **Update**: Setiap 5 menit
- **Features**: Magnitudo, lokasi, kedalaman, waktu

### Location Services
- **IP Detection** - Deteksi lokasi dari IP address
- **Browser Geolocation** - GPS dari browser (jika diizinkan)
- **Coordinate Mapping** - Mapping ke kode wilayah BMKG

## 🔒 Keamanan & Performance

### Security Features
- Input validation
- XSS protection
- Rate limiting
- Error handling yang aman

### Performance Optimization
- Intent detection caching
- Efficient API calls
- Minimal data processing
- Fast response times

## 🐛 Troubleshooting

### Common Issues
1. **Intent detection tidak akurat**
   ```bash
   # Test intent detection
   python test_intent_detection.py
   ```

2. **API BMKG tidak responsif**
   - Cek koneksi internet
   - API BMKG mungkin sedang maintenance
   - Sistem akan gunakan data default

3. **Location detection gagal**
   - Cek permission browser geolocation
   - Sistem akan gunakan IP-based detection
   - Fallback ke lokasi default

## 📈 Roadmap

### Fitur yang Akan Datang
- [ ] Voice recognition
- [ ] Multi-language support
- [ ] Advanced AI learning
- [ ] Mobile app version
- [ ] Database integration
- [ ] User authentication
- [ ] More BMKG data sources
- [ ] Predictive analytics

## 🤝 Kontribusi

Untuk menambahkan fitur baru:
1. Fork repository
2. Buat branch fitur baru
3. Tambahkan modul baru di folder `core/`
4. Update intent detection jika diperlukan
5. Test dengan `test_intent_detection.py`
6. Commit perubahan
7. Push ke branch
8. Buat Pull Request

## 📄 Lisensi

Proyek ini dibuat untuk keperluan edukasi dan pengembangan teknologi AI di BMKG.

## 📞 Support

Jika ada pertanyaan atau masalah:
1. Cek section Troubleshooting
2. Review logs di console
3. Test dengan `test_intent_detection.py`
4. Pastikan semua dependencies terinstall
5. Verifikasi koneksi internet

---

**Dibuat dengan ❤️ dan AI untuk BMKG** 

*"Menggabungkan teknologi AI dengan data meteorologi dan geofisika untuk memberikan pengalaman natural dan bermanfaat"* #   X I I R P L 4 _ 4 _ A R S S E N - I N D R A B U D I  
 