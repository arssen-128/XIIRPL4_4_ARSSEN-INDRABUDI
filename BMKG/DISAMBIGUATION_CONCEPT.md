# Konsep Sistem Disambiguation untuk Multiple Locations

## Overview
Sistem disambiguation dirancang untuk menangani masalah multiple locations dengan nama yang sama di Indonesia. Ketika user bertanya tentang lokasi yang memiliki beberapa tempat dengan nama sama, sistem akan menampilkan ComboBox untuk memilih lokasi yang tepat.

## Flow Sistem

### 1. **Detection Phase**
```
User: "Cuaca di Tuban"
↓
System: Detect multiple locations dengan nama "Tuban"
↓
System: Check priority dan generate options
```

### 2. **Disambiguation Phase**
```
System: Generate ComboBox dengan options
↓
User: Select dari ComboBox
↓
System: Process dengan location yang dipilih
```

### 3. **Response Phase**
```
System: Generate weather response dengan location yang tepat
↓
System: Include BMKG link yang benar
```

## Struktur Data

### Multiple Locations Database
```json
{
  "tuban": [
    {
      "id": "tuban_jatim",
      "name": "Tuban, Jawa Timur",
      "code": "35.23.16.1003",
      "province": "Jawa Timur",
      "description": "Kota Tuban di Jawa Timur, terkenal dengan pantai dan wisata sejarah",
      "priority": 1
    },
    {
      "id": "tuban_bali",
      "name": "Tuban, Bali",
      "code": "51.03.01.1001",
      "province": "Bali",
      "description": "Desa Tuban di Kecamatan Kuta, Badung, Bali",
      "priority": 2
    }
  ]
}
```

### Disambiguation Response Format
```json
{
  "type": "disambiguation_required",
  "message": "Ada beberapa tempat bernama 'Tuban'. Mana yang Anda maksud?",
  "location_name": "tuban",
  "intent": "cuaca",
  "combobox": {
    "type": "location_selector",
    "options": [
      {
        "id": "tuban_jatim",
        "label": "1. Tuban, Jawa Timur",
        "value": "35.23.16.1003",
        "description": "Kota Tuban di Jawa Timur, terkenal dengan pantai dan wisata sejarah"
      }
    ],
    "placeholder": "Pilih Tuban yang dimaksud"
  },
  "session_data": {
    "pending_location": "tuban",
    "pending_intent": "cuaca",
    "multiple_locations": [...]
  }
}
```

## Implementasi

### 1. **Backend Integration**

#### A. Modifikasi `DeepSeekAIHandler`
```python
def stage3_location_normalization(self, location, user_id, tipe_lokasi="explicit"):
    # Check for multiple locations
    multiple_locations = self.disambiguation_system.detect_multiple_locations(location)
    
    if len(multiple_locations) > 1:
        # Generate disambiguation response
        return self._generate_disambiguation_response(location, multiple_locations)
    
    # Process single location normally
    return self._process_single_location(location)
```

#### B. Session Management
```python
class SessionManager:
    def __init__(self):
        self.active_sessions = {}
    
    def create_disambiguation_session(self, user_id, location_name, multiple_locations):
        session_id = f"disambiguation_{user_id}_{int(time.time())}"
        self.active_sessions[session_id] = {
            "user_id": user_id,
            "location_name": location_name,
            "multiple_locations": multiple_locations,
            "timestamp": time.time()
        }
        return session_id
```

### 2. **Frontend Implementation**

#### A. ComboBox Component
```html
<div class="disambiguation-box">
    <div class="disambiguation-title">Ada beberapa tempat bernama 'Tuban'. Mana yang Anda maksud?</div>
    <div class="location-options">
        <div class="location-option" onclick="selectLocation('tuban_jatim', 0)">
            <div>
                <div class="location-name">1. Tuban, Jawa Timur</div>
                <div class="location-description">Kota Tuban di Jawa Timur, terkenal dengan pantai dan wisata sejarah</div>
            </div>
            <div class="location-code">35.23.16.1003</div>
        </div>
    </div>
</div>
```

#### B. JavaScript Handling
```javascript
function selectLocation(locationId, index) {
    const selectedLocation = currentDisambiguationData.combobox.options[index];
    
    // Send selection to backend
    fetch('/chat', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({
            message: selectedLocation.id,
            user_id: currentUserId,
            session_data: currentDisambiguationData.session_data
        })
    })
    .then(response => response.json())
    .then(data => {
        // Display weather response
        displayWeatherResponse(data);
    });
}
```

### 3. **API Endpoints**

#### A. Chat Endpoint (Modified)
```python
@app.route('/chat', methods=['POST'])
def chat():
    data = request.get_json()
    message = data.get('message')
    user_id = data.get('user_id')
    session_data = data.get('session_data')
    
    # Check if this is a disambiguation response
    if session_data and session_data.get('type') == 'disambiguation_response':
        result = handle_disambiguation_response(message, user_id, session_data)
    else:
        result = chatbot.process_message(message, user_id)
    
    return jsonify(result)
```

#### B. Disambiguation Response Handler
```python
def handle_disambiguation_response(message, user_id, session_data):
    selected_location_id = message.strip()
    
    # Find selected location
    selected_location = None
    for location in session_data['multiple_locations']:
        if location['id'] == selected_location_id:
            selected_location = location
            break
    
    if selected_location:
        # Process with selected location
        weather_data = get_weather_data(selected_location['code'])
        return {
            "type": "weather_response",
            "response": weather_data,
            "location_code": selected_location['code'],
            "location_name": selected_location['name']
        }
    
    return {"type": "error", "response": "Pilihan tidak valid"}
```

## Database Multiple Locations

### Priority System
1. **Priority 1**: Kota/Kabupaten utama (contoh: Tuban Jawa Timur)
2. **Priority 2**: Kota/Kabupaten sekunder (contoh: Tuban Bali)
3. **Priority 3**: Kecamatan/Desa (contoh: Tuban Rembang)
4. **Priority 4**: Lokasi kecil lainnya
5. **Priority 5**: Lokasi terpencil

### Examples of Multiple Locations

#### Tuban
- Tuban, Jawa Timur (Priority 1)
- Tuban, Bali (Priority 2)
- Tuban, Rembang, Jawa Tengah (Priority 3)
- Tuban, Jepara, Jawa Tengah (Priority 4)
- Tuban, Supiori, Papua (Priority 5)

#### Bandung
- Bandung, Jawa Barat (Priority 1)
- Kabupaten Bandung, Jawa Barat (Priority 2)

#### Jakarta
- Jakarta Pusat (Priority 1)
- Jakarta Utara (Priority 2)
- Jakarta Barat (Priority 3)
- Jakarta Selatan (Priority 4)
- Jakarta Timur (Priority 5)

## User Experience

### 1. **Initial Query**
```
User: "Cuaca di Tuban"
Bot: "Ada beberapa tempat bernama 'Tuban'. Mana yang Anda maksud?"
[ComboBox dengan 5 options]
```

### 2. **Selection Process**
```
User: [Clicks on "1. Tuban, Jawa Timur"]
Bot: "Baik, saya akan memberikan informasi cuaca untuk Tuban, Jawa Timur"
Bot: "Cuaca di Tuban, Jawa Timur hari ini cerah dengan suhu 30°C. Link BMKG: https://www.bmkg.go.id/cuaca/prakiraan-cuaca/35.23.16.1003"
```

### 3. **Error Handling**
```
User: [Invalid selection]
Bot: "Pilihan tidak valid. Silakan pilih nomor yang tersedia."
[ComboBox tetap ditampilkan]
```

## Benefits

1. **Accuracy**: User mendapatkan data cuaca untuk lokasi yang tepat
2. **User Experience**: Interface yang intuitif dengan ComboBox
3. **Scalability**: Mudah menambah lokasi baru ke database
4. **Flexibility**: Bisa digunakan untuk berbagai jenis query (cuaca, gempa, dll)
5. **Error Prevention**: Mengurangi kesalahan dalam pemilihan lokasi

## Future Enhancements

1. **Smart Suggestions**: Berdasarkan lokasi user atau query sebelumnya
2. **Voice Input**: Support untuk voice selection
3. **Map Integration**: Tampilkan peta untuk visualisasi lokasi
4. **History**: Remember pilihan user sebelumnya
5. **Auto-complete**: Suggest lokasi berdasarkan typing

## Implementation Priority

1. **Phase 1**: Basic disambiguation system untuk Tuban
2. **Phase 2**: Expand ke lokasi lain (Bandung, Jakarta, dll)
3. **Phase 3**: Frontend ComboBox implementation
4. **Phase 4**: Session management dan error handling
5. **Phase 5**: Advanced features (smart suggestions, history, dll)
