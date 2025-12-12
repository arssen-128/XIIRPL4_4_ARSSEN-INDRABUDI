# Sistem Logging Detail Stage 1-5

## 📋 Overview

Sistem logging detail ini mencatat setiap proses pertanyaan user dari Stage 1 sampai Stage 5 dengan format yang konsisten dan mudah dibaca.

## 🎯 Fitur Utama

- **Format Konsisten**: `[TIMESTAMP] [SESSION:ID] [STAGE X/5] [COMPONENT] [STATUS] [DETAILS]`
- **Thread Safe**: Menggunakan locking untuk mencegah race condition
- **Data Truncation**: Otomatis memotong data panjang untuk readability
- **Session Tracking**: Setiap session memiliki ID unik
- **Error Logging**: Mencatat semua error dan exception

## 📁 File Log

Semua log disimpan di: `logs/system_debug.log`

## 🔍 Stage-by-Stage Logging

### Stage 1 - Kategorisasi Pertanyaan

```log
[2025-09-29 12:39:04] [SESSION:user123_1759124344] [STAGE 1/5] [KATEGORISASI] [START] User question: 'Cuaca di Jakarta hari ini'
[2025-09-29 12:39:04] [SESSION:user123_1759124344] [STAGE 1/5] [AI_REQUEST] [SENDING] Sending to AI for intent classification
    DATA: {
  "request": "Classify this question: Cuaca di Jakarta hari ini"
}
[2025-09-29 12:39:04] [SESSION:user123_1759124344] [STAGE 1/5] [AI_RESPONSE] [RECEIVED] AI response received
    DATA: {
  "intent": "Cuaca",
  "confidence": 0.95,
  "reasoning": "Weather query"
}
[2025-09-29 12:39:04] [SESSION:user123_1759124344] [STAGE 1/5] [KATEGORISASI] [SUCCESS] Intent: Cuaca (Confidence: 0.95) | Reasoning: Weather condition inquiry
```

### Stage 2 - Lokasi/Context Extractor

```log
[2025-09-29 12:39:04] [SESSION:user123_1759124344] [STAGE 2/5] [ENTITY_EXTRACTION] [START] Extracting entities from: 'Cuaca di Jakarta hari ini' | Intent: Cuaca
[2025-09-29 12:39:04] [SESSION:user123_1759124344] [STAGE 2/5] [LOCATION_DETECTION] [DETECTED] Location detected: 'Jakarta' | Method: AI
[2025-09-29 12:39:04] [SESSION:user123_1759124344] [STAGE 2/5] [ENTITY_EXTRACTION] [SUCCESS] Entities extracted successfully
    DATA: {
  "lokasi": "Jakarta",
  "waktu": "hari ini",
  "parameter": "cuaca",
  "confidence": 0.9
}
```

### Stage 3 - Wilayah & Data Mapping

```log
[2025-09-29 12:39:04] [SESSION:user123_1759124344] [STAGE 3/5] [LOCATION_NORMALIZATION] [START] Normalizing location: 'Jakarta'
[2025-09-29 12:39:04] [SESSION:user123_1759124344] [STAGE 3/5] [CITY_DEFAULT] [USED] Using city default: 'Jakarta' → 501163
[2025-09-29 12:39:04] [SESSION:user123_1759124344] [STAGE 3/5] [LOCATION_NORMALIZATION] [SUCCESS] Location mapped successfully
    DATA: {
  "nama_wilayah": "Jakarta",
  "kode_wilayah": "501163",
  "method": "city_default"
}
```

### Stage 4 - API/Data Fetching

```log
[2025-09-29 12:39:04] [SESSION:user123_1759124344] [STAGE 4/5] [API_REQUEST] [START] Fetching BMKG_WEATHER data for: 'Jakarta'
[2025-09-29 12:39:04] [SESSION:user123_1759124344] [STAGE 4/5] [API_CALL] [CALLING] API URL: https://data.bmkg.go.id/DataMKG/MEWS/DigitalForecast/DigitalForecast-Indonesia.json
[2025-09-29 12:39:04] [SESSION:user123_1759124344] [STAGE 4/5] [API_RESPONSE] [RECEIVED] Response status: 200 | Size: 1024000 bytes
[2025-09-29 12:39:04] [SESSION:user123_1759124344] [STAGE 4/5] [RAW_DATA] [RECEIVED] Raw API data received
    DATA: {
  "data_sample": "{\"area\": \"Jakarta\", \"forecast\": \"sunny\"}..."
}
[2025-09-29 12:39:04] [SESSION:user123_1759124344] [STAGE 4/5] [API_REQUEST] [SUCCESS] Data fetched successfully: Weather data for Jakarta
```

### Stage 5 - Output Formatter

```log
[2025-09-29 12:39:04] [SESSION:user123_1759124344] [STAGE 5/5] [OUTPUT_FORMATTING] [START] Starting response formatting
[2025-09-29 12:39:04] [SESSION:user123_1759124344] [STAGE 5/5] [DATA_PROCESSING] [PROCESSING] Processing data for: weather_response
[2025-09-29 12:39:04] [SESSION:user123_1759124344] [STAGE 5/5] [JSON_CREATION] [CREATED] Final JSON created
    DATA: {
  "json_structure": "{\"type\": \"weather\", \"location\": \"Jakarta\", \"forecast\": \"Cerah\", \"temperature\": \"28-32°C\"}..."
}
[2025-09-29 12:39:04] [SESSION:user123_1759124344] [STAGE 5/5] [OUTPUT_PREVIEW] [READY] Output preview ready
    DATA: {
  "preview": "Cuaca di Jakarta hari ini: Cerah, suhu 28-32°C..."
}
[2025-09-29 12:39:04] [SESSION:user123_1759124344] [STAGE 5/5] [OUTPUT_FORMATTING] [SUCCESS] Response formatted successfully: Weather response formatted successfully
```

## 🚨 Error Logging

```log
[2025-09-29 12:39:04] [SESSION:user123_1759124344] [STAGE 1/5] [KATEGORISASI] [ERROR] Error: JSON parse error: Invalid format
[2025-09-29 12:39:04] [SESSION:user123_1759124344] [STAGE 4/5] [API_REQUEST] [ERROR] Error: API timeout after 30 seconds
[2025-09-29 12:39:04] [SESSION:user123_1759124344] [STAGE 5/5] [EMERGENCY_FALLBACK] [TRIGGERED] Emergency fallback triggered: Data processing failed
```

## 📊 Session Tracking

```log
[2025-09-29 12:39:04] [SESSION:user123_1759124344] [SESSION] [START] [INITIATED] New session started | User: user123 | Message: 'Cuaca di Jakarta hari ini'
[2025-09-29 12:39:04] [SESSION:user123_1759124344] [SESSION] [END] [COMPLETED] Session ended | Status: SUCCESS | Duration: 1500ms
```

## 🔧 Developer Notifications

```log
[2025-09-29 12:39:04] [SESSION:user123_1759124344] [DEVELOPER] [NOTIFICATION] [ALERT] Test notification
    DATA: {
  "test": true
}
```

## 📝 Cara Menggunakan

### 1. Import Logger

```python
from core.detailed_logger import DetailedStageLogger
```

### 2. Inisialisasi per Session

```python
session_id = f"{user_id}_{int(time.time())}"
detailed_logger = DetailedStageLogger(session_id)
```

### 3. Logging per Stage

```python
# Stage 1
detailed_logger.stage1_start(user_question)
detailed_logger.stage1_ai_request(request_text)
detailed_logger.stage1_ai_response(response_data)
detailed_logger.stage1_result(intent, confidence, reasoning)

# Stage 2
detailed_logger.stage2_start(message, intent)
detailed_logger.stage2_location_detected(location, method)
detailed_logger.stage2_entities_result(entities)

# Stage 3
detailed_logger.stage3_start(location)
detailed_logger.stage3_city_default_used(location, city_code)
detailed_logger.stage3_mapping_result(location_data)

# Stage 4
detailed_logger.stage4_start(api_type, location)
detailed_logger.stage4_api_call(api_url, params)
detailed_logger.stage4_success(data_summary)

# Stage 5
detailed_logger.stage5_start()
detailed_logger.stage5_json_created(json_data)
detailed_logger.stage5_success(response_summary)
```

### 4. Session Management

```python
# Start session
detailed_logger.session_start(user_id, message)

# End session
detailed_logger.session_end("SUCCESS", duration_ms)
```

## 🎯 Manfaat

1. **Debugging**: Mudah melacak masalah di setiap stage
2. **Monitoring**: Memantau performa dan error rate
3. **Analytics**: Menganalisis pola penggunaan user
4. **Troubleshooting**: Identifikasi cepat masalah API atau AI
5. **Development**: Memahami alur data untuk pengembangan fitur baru

## 📈 Monitoring

- **File Size**: Log file akan tumbuh seiring waktu, pertimbangkan log rotation
- **Performance**: Logging menggunakan thread-safe locking
- **Storage**: Data di-truncate otomatis untuk menghemat storage
- **Search**: Format konsisten memudahkan grep/search

## 🔍 Tips Debugging

1. **Filter by Session**: `grep "SESSION:user123_1759124344" logs/system_debug.log`
2. **Filter by Stage**: `grep "STAGE 1/5" logs/system_debug.log`
3. **Filter by Status**: `grep "ERROR" logs/system_debug.log`
4. **Filter by Component**: `grep "API_REQUEST" logs/system_debug.log`

## ⚠️ Catatan Penting

- Log file akan terus bertambah, pertimbangkan implementasi log rotation
- Data sensitif akan di-truncate otomatis
- Thread-safe untuk concurrent requests
- Format konsisten untuk memudahkan parsing dan analysis
