import random

class EducationHandler:
    """Handler untuk semua fungsi terkait edukasi"""
    
    def __init__(self, chatbot):
        self.chatbot = chatbot
    
    def handle_education_ai(self, user_id):
        """Handle education dengan AI yang dinamis"""
        intro = random.choice(self.chatbot.ai_responses['education_intro'])
        
        return f"""{intro}

**📚 MATERI EDUKASI INTERAKTIF**

**🌤️ METEOROLOGI & CUACA**
1. **Dasar Meteorologi** - Atmosfer, tekanan, angin
2. **Alat Pengukuran** - Termometer, barometer, anemometer
3. **Prakiraan Cuaca** - Metode dan teknologi prediksi
4. **Cuaca Ekstrem** - Badai, tornado, siklon tropis
5. **Perubahan Iklim** - Dampak dan adaptasi

**🌍 GEOFISIKA & GEMPA**
6. **Dasar Geofisika** - Struktur bumi dan lempeng
7. **Jenis Gempa** - Tektonik, vulkanik, runtuhan
8. **Alat Seismologi** - Seismometer, seismograf, GPS
9. **Skala Gempa** - Richter, Mercalli, Moment
10. **Peringatan Dini** - Sistem deteksi dan peringatan

**🚨 KEBENCANAAN & KESIAPSIAGAAN**
11. **Manajemen Bencana** - Siklus bencana dan penanganan
12. **Evakuasi & Shelter** - Prosedur evakuasi yang aman
13. **Pertolongan Pertama** - Bantuan medis darurat
14. **Pemulihan** - Rehabilitasi dan rekonstruksi
15. **Komunikasi Darurat** - Sistem komunikasi bencana

**🤖 AI Learning Features:**
• **Adaptive Content** - Materi disesuaikan dengan level pemahaman
• **Interactive Quiz** - Kuis untuk menguji pemahaman
• **Case Studies** - Studi kasus bencana nyata
• **Visual Learning** - Infografis dan animasi
• **Progress Tracking** - Melacak kemajuan belajar

**Pilih nomor 1-15 untuk memulai pembelajaran!** 🎓"""
    
    def process_education_topic(self, message, user_id):
        """Proses pilihan topik edukasi"""
        choice = message.strip()
        
        if choice in ['1', 'dasar', 'meteorologi']:
            return self.get_basic_meteorology(user_id)
        elif choice in ['2', 'alat', 'pengukuran']:
            return self.get_measurement_tools(user_id)
        elif choice in ['3', 'prakiraan', 'prediksi']:
            return self.get_weather_prediction(user_id)
        elif choice in ['4', 'ekstrem', 'badai']:
            return self.get_extreme_weather(user_id)
        elif choice in ['5', 'iklim', 'perubahan']:
            return self.get_climate_change(user_id)
        elif choice in ['6', 'geofisika', 'bumi']:
            return self.get_basic_geophysics(user_id)
        elif choice in ['7', 'jenis', 'gempa']:
            return self.get_earthquake_types(user_id)
        elif choice in ['8', 'seismologi', 'alat']:
            return self.get_seismology_tools(user_id)
        elif choice in ['9', 'skala', 'richter']:
            return self.get_earthquake_scales(user_id)
        elif choice in ['10', 'peringatan', 'dini']:
            return self.get_early_warning(user_id)
        elif choice in ['11', 'manajemen', 'bencana']:
            return self.get_disaster_management(user_id)
        elif choice in ['12', 'evakuasi', 'shelter']:
            return self.get_evacuation_procedures(user_id)
        elif choice in ['13', 'pertolongan', 'pertama']:
            return self.get_first_aid(user_id)
        elif choice in ['14', 'pemulihan', 'rehabilitasi']:
            return self.get_recovery_process(user_id)
        elif choice in ['15', 'komunikasi', 'darurat']:
            return self.get_emergency_communication(user_id)
        else:
            return """❌ Pilihan tidak valid. Silakan pilih nomor 1-15.

**📚 MATERI EDUKASI INTERAKTIF**

**🌤️ METEOROLOGI & CUACA**
1. **Dasar Meteorologi** - Atmosfer, tekanan, angin
2. **Alat Pengukuran** - Termometer, barometer, anemometer
3. **Prakiraan Cuaca** - Metode dan teknologi prediksi
4. **Cuaca Ekstrem** - Badai, tornado, siklon tropis
5. **Perubahan Iklim** - Dampak dan adaptasi

**🌍 GEOFISIKA & GEMPA**
6. **Dasar Geofisika** - Struktur bumi dan lempeng
7. **Jenis Gempa** - Tektonik, vulkanik, runtuhan
8. **Alat Seismologi** - Seismometer, seismograf, GPS
9. **Skala Gempa** - Richter, Mercalli, Moment
10. **Peringatan Dini** - Sistem deteksi dan peringatan

**🚨 KEBENCANAAN & KESIAPSIAGAAN**
11. **Manajemen Bencana** - Siklus bencana dan penanganan
12. **Evakuasi & Shelter** - Prosedur evakuasi yang aman
13. **Pertolongan Pertama** - Bantuan medis darurat
14. **Pemulihan** - Rehabilitasi dan rekonstruksi
15. **Komunikasi Darurat** - Sistem komunikasi bencana

**Pilih nomor 1-15 untuk memulai pembelajaran!** 🎓"""
    
    def get_basic_meteorology(self, user_id):
        """Get materi dasar meteorologi"""
        self.chatbot.user_state[user_id] = {}
        return """🌤️ **DASAR METEOROLOGI**

**📚 MATERI PEMBELAJARAN:**

**1. ATMOSFER BUMI**
• **Lapisan Troposfer** - Lapisan terendah (0-12 km)
• **Lapisan Stratosfer** - Lapisan ozon (12-50 km)
• **Lapisan Mesosfer** - Lapisan tengah (50-80 km)
• **Lapisan Termosfer** - Lapisan atas (80-700 km)

**2. KOMPONEN CUACA**
• **Suhu** - Panas atau dinginnya udara
• **Tekanan Udara** - Berat udara di atas permukaan
• **Kelembaban** - Kadar uap air di udara
• **Angin** - Pergerakan udara dari tekanan tinggi ke rendah
• **Curah Hujan** - Jumlah air yang jatuh ke permukaan

**3. PROSES PEMBENTUKAN CUACA**
• **Evaporasi** - Air menguap menjadi uap air
• **Kondensasi** - Uap air mengembun menjadi awan
• **Presipitasi** - Air jatuh sebagai hujan/salju
• **Sirkulasi** - Pergerakan udara global

**🤖 AI LEARNING TIPS:**
• **Level:** Pemula
• **Durasi:** 15-20 menit
• **Quiz:** 5 pertanyaan
• **Progress:** 10% selesai

**💡 REKOMENDASI:**
- Pelajari satu per satu
- Praktikkan dengan observasi cuaca
- Gunakan alat pengukuran sederhana

**Lanjutkan ke materi berikutnya atau pilih topik lain!** 📖"""
    
    def get_measurement_tools(self, user_id):
        """Get materi alat pengukuran"""
        self.chatbot.user_state[user_id] = {}
        return """🌡️ **ALAT PENGUKURAN METEOROLOGI**

**📚 MATERI PEMBELAJARAN:**

**1. TERMOMETER**
• **Fungsi:** Mengukur suhu udara
• **Jenis:** Air raksa, digital, maksimum-minimum
• **Satuan:** Celsius (°C), Fahrenheit (°F), Kelvin (K)
• **Cara Kerja:** Pemuaian zat cair/elektronik

**2. BAROMETER**
• **Fungsi:** Mengukur tekanan udara
• **Jenis:** Air raksa, aneroid, digital
• **Satuan:** Millibar (mb), Hectopascal (hPa)
• **Cara Kerja:** Berat udara menekan permukaan

**3. ANEMOMETER**
• **Fungsi:** Mengukur kecepatan angin
• **Jenis:** Cangkir, baling-baling, ultrasonik
• **Satuan:** Meter/detik (m/s), Kilometer/jam (km/jam)
• **Cara Kerja:** Rotasi akibat tekanan angin

**4. HIGROMETER**
• **Fungsi:** Mengukur kelembaban udara
• **Jenis:** Rambut, digital, psychrometer
• **Satuan:** Persen (%)
• **Cara Kerja:** Perubahan panjang rambut/elektronik

**5. PENAKAR HUJAN**
• **Fungsi:** Mengukur curah hujan
• **Jenis:** Manual, otomatis, digital
• **Satuan:** Milimeter (mm)
• **Cara Kerja:** Menampung air hujan

**🤖 AI LEARNING TIPS:**
• **Level:** Menengah
• **Durasi:** 20-25 menit
• **Quiz:** 8 pertanyaan
• **Progress:** 15% selesai

**💡 PRAKTIKUM:**
- Buat termometer sederhana
- Observasi perubahan tekanan
- Ukur kelembaban di berbagai tempat

**Lanjutkan ke materi berikutnya atau pilih topik lain!** 🔬"""
    
    def get_weather_prediction(self, user_id):
        """Get materi prakiraan cuaca"""
        self.chatbot.user_state[user_id] = {}
        return """🔮 **PRAKIRAAN CUACA**

**📚 MATERI PEMBELAJARAN:**

**1. METODE PRAKIRAAN**
• **Numerical Weather Prediction (NWP)** - Model matematika
• **Statistical Methods** - Analisis data historis
• **Satellite Data** - Data satelit cuaca
• **Radar Data** - Data radar meteorologi

**2. TEKNOLOGI PREDIKSI**
• **Supercomputer** - Komputer berkinerja tinggi
• **Satellite Imagery** - Citra satelit cuaca
• **Weather Radar** - Radar meteorologi
• **Weather Balloon** - Balon cuaca

**3. AKURASI PRAKIRAAN**
• **Short-term (1-3 hari):** 85-95% akurat
• **Medium-term (4-7 hari):** 70-80% akurat
• **Long-term (8-14 hari):** 50-60% akurat
• **Seasonal:** 60-70% akurat

**4. FAKTOR YANG MEMPENGARUHI**
• **Atmospheric Conditions** - Kondisi atmosfer
• **Ocean Currents** - Arus laut
• **Topography** - Bentang alam
• **Human Activities** - Aktivitas manusia

**🤖 AI LEARNING TIPS:**
• **Level:** Lanjutan
• **Durasi:** 25-30 menit
• **Quiz:** 10 pertanyaan
• **Progress:** 20% selesai

**💡 APLIKASI:**
- Prakiraan cuaca harian
- Peringatan cuaca ekstrem
- Perencanaan aktivitas outdoor
- Pertanian dan transportasi

**Lanjutkan ke materi berikutnya atau pilih topik lain!** 🌟"""
    
    def get_extreme_weather(self, user_id):
        """Get materi cuaca ekstrem"""
        self.chatbot.user_state[user_id] = {}
        return """⚠️ **CUACA EKSTREM**

**📚 MATERI PEMBELAJARAN:**

**1. BADAI TROPIS**
• **Definisi:** Sistem tekanan rendah dengan angin kencang
• **Kategori:** 1-5 (berdasarkan kecepatan angin)
• **Dampak:** Hujan lebat, angin kencang, banjir
• **Peringatan:** 24-48 jam sebelum terjadi

**2. TORNADO**
• **Definisi:** Kolom udara berputar dari awan ke permukaan
• **Kecepatan:** 100-500 km/jam
• **Durasi:** Beberapa menit hingga jam
• **Dampak:** Kerusakan parah, korban jiwa

**3. SIKLON TROPIS**
• **Definisi:** Badai besar dengan mata di tengah
• **Ukuran:** Diameter 100-2000 km
• **Kecepatan:** 120-250 km/jam
• **Dampak:** Hujan lebat, angin kencang, gelombang tinggi

**4. EL NINO & LA NINA**
• **El Nino:** Pemanasan suhu laut Pasifik
• **La Nina:** Pendinginan suhu laut Pasifik
• **Dampak:** Perubahan pola cuaca global
• **Durasi:** 6-18 bulan

**🤖 AI LEARNING TIPS:**
• **Level:** Lanjutan
• **Durasi:** 30-35 menit
• **Quiz:** 12 pertanyaan
• **Progress:** 25% selesai

**💡 KESIAPSIAGAAN:**
- Monitor peringatan BMKG
- Siapkan emergency kit
- Evakuasi jika diperlukan
- Hindari area rawan bencana

**Lanjutkan ke materi berikutnya atau pilih topik lain!** 🌪️"""
    
    def get_climate_change(self, user_id):
        """Get materi perubahan iklim"""
        self.chatbot.user_state[user_id] = {}
        return """🌍 **PERUBAHAN IKLIM**

**📚 MATERI PEMBELAJARAN:**

**1. PENYEBAB PERUBAHAN IKLIM**
• **Greenhouse Effect** - Efek rumah kaca
• **Carbon Dioxide (CO2)** - Gas rumah kaca utama
• **Methane (CH4)** - Gas rumah kaca kuat
• **Human Activities** - Aktivitas manusia

**2. DAMPAK PERUBAHAN IKLIM**
• **Rising Temperatures** - Kenaikan suhu global
• **Melting Ice Caps** - Mencairnya es kutub
• **Rising Sea Levels** - Kenaikan permukaan laut
• **Extreme Weather** - Cuaca ekstrem

**3. ADAPTASI PERUBAHAN IKLIM**
• **Renewable Energy** - Energi terbarukan
• **Energy Efficiency** - Efisiensi energi
• **Sustainable Development** - Pembangunan berkelanjutan
• **Climate-Smart Agriculture** - Pertanian cerdas iklim

**4. MITIGASI PERUBAHAN IKLIM**
• **Reduce Emissions** - Mengurangi emisi
• **Carbon Capture** - Penangkapan karbon
• **Reforestation** - Penghijauan
• **Clean Technology** - Teknologi bersih

**🤖 AI LEARNING TIPS:**
• **Level:** Lanjutan
• **Durasi:** 35-40 menit
• **Quiz:** 15 pertanyaan
• **Progress:** 30% selesai

**💡 AKSI NYATA:**
- Kurangi penggunaan kendaraan pribadi
- Hemat energi listrik
- Daur ulang sampah
- Tanam pohon

**Lanjutkan ke materi berikutnya atau pilih topik lain!** 🌱""" 