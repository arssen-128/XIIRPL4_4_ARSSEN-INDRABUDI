# Flowchart Proses BMKG Chatbot

Berikut adalah flowchart visual untuk proses pengambilan data cuaca BMKG:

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
    style Z fill:#ffcdd2
```

## Penjelasan Proses:

### 1. **Cek Kode Wilayah dari Stage 3**
- Titik awal untuk memeriksa apakah ada kode wilayah yang sudah dinormalisasi dari Stage 3

### 2. **Branch: Ada Kode Wilayah**
Jika ada kode wilayah:
- **Ambil Kode Wilayah**: `kode_wilayah = location_data.get('kode_wilayah')`
- **Ambil Nama Wilayah**: `nama_wilayah = location_data.get('nama_wilayah', 'Unknown')`
- **Tentukan Tipe Data**: Berdasarkan konteks waktu

### 3. **Tiga Jenis Pemanggilan API BMKG**:

#### **Future Specific Time**:
- Normalisasi ekspresi waktu ke slot 3 jam BMKG
- Jika berhasil: `_direct_bmkg_api_call_future_specific()`
- Jika gagal: `_direct_bmkg_api_call_future()`

#### **Needs Future Data**:
- Langsung panggil: `_direct_bmkg_api_call_future()`

#### **Current Time**:
- Langsung panggil: `_direct_bmkg_api_call()`

### 4. **Validasi Hasil**:
- Cek apakah pemanggilan API berhasil
- Jika berhasil: return result
- Jika gagal: lanjut ke OSM data sebagai fallback

### 5. **Branch: Tidak Ada Kode Wilayah**
- Langsung lanjut ke proses OSM data

### 6. **Fallback ke OSM Data**:
- Digunakan ketika pemanggilan BMKG gagal atau tidak ada kode wilayah

## Warna dalam Diagram:
- 🔵 **Biru**: Titik awal
- 🟠 **Orange**: Decision points
- 🟣 **Ungu**: Process steps
- 🟢 **Hijau**: Success paths
- 🔴 **Merah**: Error/fallback paths
