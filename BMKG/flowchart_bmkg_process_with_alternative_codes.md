# Flowchart Proses BMKG Chatbot dengan Fallback ke Kode Wilayah Lain

Berikut adalah flowchart visual untuk proses pengambilan data cuaca BMKG dengan fallback ke kode wilayah lain:

```mermaid
flowchart TD
    A[Cek Kode Wilayah dari Stage 3] --> B{Ada Kode Wilayah?}
    
    B -->|Ya| C[Ambil Kode Wilayah]
    B -->|Tidak| Z[Lanjut ke OSM Data]
    
    C --> D[Ambil Nama Wilayah]
    D --> E[Tentukan Tipe Data Berdasarkan Time Context]
    
    E --> F{Future Specific Time?}
    E --> G{Needs Future Data?}
    E --> H{Current Time?}
    
    F -->|Ya| I[Normalisasi Time Expression]
    I --> J{Ada Normalized Time?}
    
    J -->|Ya| K[Direct BMKG Future Specific]
    J -->|Tidak| L[Direct BMKG Future]
    
    G -->|Ya| M[Direct BMKG Future]
    H -->|Ya| N[Direct BMKG Current]
    
    K --> O[Return Result]
    L --> P[Return Result]
    M --> Q[Return Result]
    N --> R[Return Result]
    
    O --> S{Berhasil?}
    P --> S
    Q --> S
    R --> S
    
    S -->|Ya| T[Return Result]
    S -->|Tidak| U[Log Warning: Direct BMKG call failed]
    
    U --> V[Lanjut ke OSM Data]
    Z --> V
    
    V --> W[Coba Ambil Data dari OSM]
    W --> X{OSM Data Berhasil?}
    
    X -->|Ya| Y[Return OSM Result]
    X -->|Tidak| AA[Log Warning: OSM data failed]
    
    AA --> BB[Cari Kode Wilayah Alternatif]
    BB --> CC{Ada Kode Wilayah Alternatif?}
    
    CC -->|Ya| DD[Ambil Kode Wilayah Alternatif]
    CC -->|Tidak| EE[Return Error: No fallback available]
    
    DD --> FF[Tentukan Tipe Data untuk Kode Alternatif]
    FF --> GG{Future Specific Time?}
    FF --> HH{Needs Future Data?}
    FF --> II{Current Time?}
    
    GG -->|Ya| JJ[Normalisasi Time Expression untuk Kode Alternatif]
    JJ --> KK{Ada Normalized Time?}
    
    KK -->|Ya| LL[Direct BMKG Future Specific dengan Kode Alternatif]
    KK -->|Tidak| MM[Direct BMKG Future dengan Kode Alternatif]
    
    HH -->|Ya| NN[Direct BMKG Future dengan Kode Alternatif]
    II -->|Ya| OO[Direct BMKG Current dengan Kode Alternatif]
    
    LL --> PP[Return Result dengan Kode Alternatif]
    MM --> QQ[Return Result dengan Kode Alternatif]
    NN --> RR[Return Result dengan Kode Alternatif]
    OO --> SS[Return Result dengan Kode Alternatif]
    
    PP --> TT{Berhasil dengan Kode Alternatif?}
    QQ --> TT
    RR --> TT
    SS --> TT
    
    TT -->|Ya| UU[Return Success dengan Kode Alternatif]
    TT -->|Tidak| VV[Log Error: Semua fallback gagal]
    
    VV --> WW[Return Error: All methods failed]
    
    style A fill:#e1f5fe
    style B fill:#fff3e0
    style C fill:#f3e5f5
    style D fill:#f3e5f5
    style E fill:#fff3e0
    style F fill:#fff3e0
    style G fill:#fff3e0
    style H fill:#fff3e0
    style I fill:#e8f5e8
    style J fill:#fff3e0
    style K fill:#e8f5e8
    style L fill:#e8f5e8
    style M fill:#e8f5e8
    style N fill:#e8f5e8
    style O fill:#c8e6c9
    style P fill:#c8e6c9
    style Q fill:#c8e6c9
    style R fill:#c8e6c9
    style S fill:#fff3e0
    style T fill:#c8e6c9
    style U fill:#ffcdd2
    style V fill:#ffcdd2
    style W fill:#e3f2fd
    style X fill:#fff3e0
    style Y fill:#c8e6c9
    style Z fill:#ffcdd2
    style AA fill:#ffcdd2
    style BB fill:#fff8e1
    style CC fill:#fff3e0
    style DD fill:#fff8e1
    style EE fill:#ffcdd2
    style FF fill:#fff8e1
    style GG fill:#fff3e0
    style HH fill:#fff3e0
    style II fill:#fff3e0
    style JJ fill:#fff8e1
    style KK fill:#fff3e0
    style LL fill:#fff8e1
    style MM fill:#fff8e1
    style NN fill:#fff8e1
    style OO fill:#fff8e1
    style PP fill:#c8e6c9
    style QQ fill:#c8e6c9
    style RR fill:#c8e6c9
    style SS fill:#c8e6c9
    style TT fill:#fff3e0
    style UU fill:#c8e6c9
    style VV fill:#ffcdd2
    style WW fill:#ffcdd2
```

## Penjelasan Proses Lengkap:

### **Stage 1: Pemeriksaan Awal**
- Cek kode wilayah dari Stage 3
- Jika ada → lanjut ke proses BMKG
- Jika tidak ada → langsung ke OSM

### **Stage 2: Pemanggilan BMKG Utama**
- Ambil kode wilayah dan nama wilayah
- Tentukan tipe data berdasarkan konteks waktu
- Panggil API BMKG sesuai kebutuhan (current/future/specific)
- Jika berhasil → return result
- Jika gagal → lanjut ke OSM

### **Stage 3: Fallback ke OSM**
- Coba ambil data dari OSM
- Jika berhasil → return OSM result
- Jika gagal → lanjut ke fallback kode wilayah alternatif

### **Stage 4: Fallback ke Kode Wilayah Alternatif** ⭐ **BARU**
- Cari kode wilayah alternatif (misalnya dari kota terdekat, provinsi, atau level administratif yang lebih tinggi)
- Jika ada kode alternatif:
  - Tentukan tipe data untuk kode alternatif
  - Panggil API BMKG dengan kode alternatif
  - Jika berhasil → return result dengan kode alternatif
  - Jika gagal → return error
- Jika tidak ada kode alternatif → return error

## **Strategi Kode Wilayah Alternatif:**

### **1. Level Hierarki Administratif:**
- Kecamatan → Kabupaten/Kota
- Kabupaten/Kota → Provinsi
- Provinsi → Nasional

### **2. Geografis Terdekat:**
- Kota terdekat dalam radius tertentu
- Ibukota provinsi
- Kota besar terdekat

### **3. Fallback Berdasarkan Konteks:**
- Jika query tentang cuaca umum → gunakan data provinsi
- Jika query tentang cuaca spesifik → coba kota terdekat
- Jika query tentang bencana → gunakan data regional

## **Implementasi dalam Kode:**

```python
def get_alternative_region_code(original_code, location_data):
    """Mencari kode wilayah alternatif jika kode utama gagal"""
    
    # 1. Coba level administratif yang lebih tinggi
    if len(original_code) >= 6:  # Kecamatan
        province_code = original_code[:2]
        return province_code
    
    # 2. Coba kota terdekat berdasarkan koordinat
    if 'coordinates' in location_data:
        nearby_cities = find_nearby_cities(location_data['coordinates'])
        return nearby_cities[0]['code'] if nearby_cities else None
    
    # 3. Fallback ke ibukota provinsi
    province_code = original_code[:2]
    capital_city = get_province_capital(province_code)
    return capital_city['code'] if capital_city else None
```

## **Warna dalam Diagram:**
- 🔵 **Biru**: Titik awal
- 🟠 **Orange**: Decision points
- 🟣 **Ungu**: Process steps utama
- 🟢 **Hijau**: Success paths
- 🔴 **Merah**: Error/fallback paths
- 🟡 **Kuning**: Fallback kode wilayah alternatif (Stage 4)
- 🔵 **Biru Muda**: OSM data processing
