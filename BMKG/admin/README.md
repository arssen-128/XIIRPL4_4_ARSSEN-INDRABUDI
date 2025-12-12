# BMKG Admin Dashboard

Dashboard analisis pertanyaan untuk BMKG AI Chatbot dengan fitur monitoring dan analisis data.

## 🚀 Quick Start

### Windows
```bash
# Double-click file start_admin.bat
# Atau jalankan di command prompt:
start_admin.bat
```

### Manual
```bash
# Install dependencies
pip install pandas matplotlib seaborn flask

# Run admin dashboard
python admin_app.py
```

## 🌐 Akses Dashboard

- **URL**: http://localhost:5001
- **Username**: admin
- **Password**: bmkg2024

## 📊 Fitur Dashboard

### 1. **Login System**
- Autentikasi admin dengan username/password
- Session management
- Logout functionality

### 2. **Analisis Pertanyaan**
- **Top Questions**: Pertanyaan yang paling sering muncul
- **Intent Analysis**: Distribusi intent (cuaca, gempa, umum)
- **Location Popularity**: Lokasi yang paling sering ditanya
- **Quantity Analysis**: Jumlah data yang sering diminta
- **Time Trends**: Tren pertanyaan per jam dan hari

### 3. **Monitoring**
- **Total Pertanyaan**: Jumlah total pertanyaan yang masuk
- **User Unik**: Jumlah user yang berbeda
- **24 Jam Terakhir**: Pertanyaan dalam 24 jam terakhir
- **Pertanyaan Sulit**: Query yang mungkin tidak terjawab

### 4. **Export Data**
- Export data ke CSV
- Download file analisis
- Backup data pertanyaan

## 📈 Metrik yang Dianalisis

### Top Questions
```
"Cuaca Bekasi hari ini?" → 30 kali
"Ada gempa terbaru?" → 25 kali
"Berikan 5 data gempa terakhir" → 15 kali
```

### Intent Distribution
```
Cuaca: 60% (120 pertanyaan)
Gempa: 35% (70 pertanyaan)
Umum: 5% (10 pertanyaan)
```

### Location Popularity
```
Jakarta: 50x
Bandung: 40x
Bekasi: 35x
Surabaya: 30x
```

### Time Analysis
- **Jam Peak**: 08:00-10:00, 14:00-16:00
- **Hari Peak**: Senin, Selasa
- **Tren**: Peningkatan 20% minggu ini

### Unanswered Questions
- Pertanyaan dengan kata kunci: "kenapa", "mengapa", "bagaimana cara"
- Query yang memerlukan penjelasan detail
- Pertanyaan yang sistem belum bisa handle

## 🔧 Konfigurasi

### Admin Credentials
```python
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "bmkg2024"
```

### Data Source
- File: `pertanyaan.txt` (dari main app)
- Format: `[timestamp] user_id | session_id | question`

### Port Configuration
- Admin Dashboard: Port 5001
- Main App: Port 5000

## 📁 Struktur File

```
admin/
├── admin_app.py          # Main admin application
├── start_admin.bat       # Windows starter script
├── README.md            # Documentation
├── templates/
│   ├── admin_login.html  # Login page
│   └── admin_dashboard.html # Dashboard page
└── static/
    ├── css/             # Custom styles
    └── js/              # JavaScript files
```

## 🛠️ Development

### Menambah Metrik Baru
1. Edit class `QuestionAnalyzer` di `admin_app.py`
2. Tambahkan method analisis baru
3. Update template `admin_dashboard.html`
4. Tambahkan chart JavaScript

### Custom Styling
- Edit file di `static/css/`
- Bootstrap 5.1.3 sebagai base
- Font Awesome 6.0.0 untuk icons

## 📊 Chart Types

- **Doughnut Chart**: Intent distribution
- **Bar Chart**: Location popularity
- **Line Chart**: Time trends
- **Tables**: Top questions, unanswered

## 🔒 Security

- Session-based authentication
- Password protection
- No direct database access
- File-based data storage

## 🚨 Troubleshooting

### Port Already in Use
```bash
# Kill process on port 5001
netstat -ano | findstr :5001
taskkill /PID <PID> /F
```

### Dependencies Missing
```bash
pip install -r requirements.txt
```

### Data Not Loading
- Pastikan file `pertanyaan.txt` ada di root directory
- Check file permissions
- Verify data format

## 📞 Support

Untuk pertanyaan atau masalah:
1. Check logs di console
2. Verify file permissions
3. Check port availability
4. Restart application

---

**BMKG Admin Dashboard v1.0**  
*Dashboard Analisis Pertanyaan untuk BMKG AI Chatbot*
