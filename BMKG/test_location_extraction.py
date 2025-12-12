#!/usr/bin/env python3
"""
Test ekstraksi lokasi sederhana
"""

def test_location_extraction():
    """Test ekstraksi lokasi dari pesan"""
    
    print("=== TEST EKSTRAKSI LOKASI ===")
    print()
    
    test_messages = [
        "cuaca di magetan",
        "bagaimana cuaca di yogyakarta", 
        "cuaca di sini",
        "cuaca di jakarta",
        "cuaca di bandung"
    ]
    
    for message in test_messages:
        print(f"Message: '{message}'")
        
        # Simulasi ekstraksi lokasi
        message_lower = message.lower().strip()
        
        if any(word in message_lower for word in ['di sini', 'disini', 'sini', 'sekitar']):
            location = 'konteks_user'
            tipe_lokasi = 'contextual'
        elif 'di ' in message_lower:
            parts = message_lower.split('di ')
            if len(parts) > 1:
                location_part = parts[1].strip()
                location = location_part.split()[0] if location_part.split() else 'konteks_user'
                tipe_lokasi = 'explicit'
            else:
                location = 'konteks_user'
                tipe_lokasi = 'contextual'
        else:
            location = 'konteks_user'
            tipe_lokasi = 'contextual'
        
        print(f"  Extracted: '{location}' (tipe: {tipe_lokasi})")
        print()

if __name__ == "__main__":
    test_location_extraction()
