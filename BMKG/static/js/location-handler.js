// Location Handler - GPS dan Geolocation Management
class LocationHandler {
    constructor() {
        this.userLocation = null;
        this.LOCATION_TTL_MS = 5 * 60 * 1000; // 5 menit
        this.locationPermissionRequested = false;
        this.init();
    }

    init() {
        document.addEventListener('DOMContentLoaded', () => {
            this.initializeLocation();
        });

        // Refresh lokasi ketika tab kembali aktif / fokus
        window.addEventListener('focus', () => {
            this.getUserLocation(true);
        });
        
        document.addEventListener('visibilitychange', () => {
            if (document.visibilityState === 'visible') {
                this.getUserLocation(false);
            }
        });

        // Penjaga berkala: jika data basi (> TTL), coba refresh diam-diam
        setInterval(() => {
            try {
                const savedAt = parseInt(localStorage.getItem('userLocationUpdatedAt') || '0', 10);
                if (!savedAt || (Date.now() - savedAt > this.LOCATION_TTL_MS)) {
                    this.getUserLocation(false);
                }
            } catch (_) {}
        }, 60000);

        this.bindLocationEvents();
    }

    initializeLocation() {
        if (!this.locationPermissionRequested) {
            this.locationPermissionRequested = true;
            
            // Cek apakah sudah pernah disimpan di localStorage
            const savedLocation = localStorage.getItem('userLocation');
            const savedAt = parseInt(localStorage.getItem('userLocationUpdatedAt') || '0', 10);
            const isStale = !savedAt || (Date.now() - savedAt > this.LOCATION_TTL_MS);
            
            if (savedLocation && !isStale) {
                try { 
                    this.userLocation = JSON.parse(savedLocation); 
                } catch (e) { 
                    this.userLocation = null; 
                }
            }
            
            // Selalu coba refresh di background agar akurat
            this.getUserLocation(false);

            // Validasi konteks aman (HTTPS) untuk geolocation di produksi
            this.validateSecureContext();

            // Gunakan Permissions API untuk mengetahui status izin lokasi
            this.checkPermissions();
        }
    }

    validateSecureContext() {
        try {
            const isLocalhost = ['localhost', '127.0.0.1', '::1'].includes(location.hostname);
            if (!window.isSecureContext && !isLocalhost) {
                console.warn('Geolocation membutuhkan HTTPS di produksi. Situs ini tidak berjalan di konteks aman.');
            }
        } catch (_) {}
    }

    checkPermissions() {
        if (navigator.permissions && navigator.permissions.query) {
            navigator.permissions.query({ name: 'geolocation' }).then((perm) => {
                console.debug('Geolocation permission state:', perm.state);
                if (perm.state === 'granted') {
                    if (!this.userLocation) this.getUserLocation(false);
                } else if (perm.state === 'prompt') {
                    // Biarkan getUserLocation() memicu prompt sesuai interaksi user
                } else if (perm.state === 'denied') {
                    console.warn('Izin lokasi ditolak. Mohon aktifkan kembali izin lokasi di pengaturan browser untuk akurasi otomatis.');
                }
                
                perm.onchange = () => {
                    console.debug('Geolocation permission changed to:', perm.state);
                    if (perm.state === 'granted') {
                        this.getUserLocation(true);
                    }
                };
            }).catch(() => { /* abaikan jika tidak didukung */ });
        }
    }

    getUserLocation(force = false) {
        if (!navigator.geolocation) {
            console.warn('Geolocation tidak didukung browser ini.');
            this.userLocation = null;
            return;
        }
        
        console.log('🌍 Requesting GPS location...', { force });
        
        navigator.geolocation.getCurrentPosition(
            (position) => {
                const newLocation = {
                    latitude: position.coords.latitude,
                    longitude: position.coords.longitude,
                    accuracy: position.coords.accuracy || null,
                    timestamp: position.timestamp,
                    updatedAt: Date.now()
                };
                
                // Validasi koordinat Indonesia (-11 to 6 lat, 95 to 141 lng)
                if (this.isValidIndonesianCoordinate(newLocation)) {
                    this.userLocation = newLocation;
                    
                    // Simpan ke localStorage agar bisa dipakai ulang
                    localStorage.setItem('userLocation', JSON.stringify(this.userLocation));
                    localStorage.setItem('userLocationUpdatedAt', String(this.userLocation.updatedAt));
                    
                    console.log('✅ Lokasi GPS berhasil diperbarui:', {
                        lat: this.userLocation.latitude.toFixed(6),
                        lng: this.userLocation.longitude.toFixed(6),
                        accuracy: this.userLocation.accuracy ? `${Math.round(this.userLocation.accuracy)}m` : 'unknown'
                    });
                    
                    // Trigger event untuk notify komponen lain
                    document.dispatchEvent(new CustomEvent('locationUpdated', { 
                        detail: this.userLocation 
                    }));
                    
                } else {
                    console.warn('⚠️ Koordinat di luar Indonesia, mengabaikan:', newLocation);
                    this.fallbackToSavedLocation();
                }
            },
            (error) => {
                this.handleLocationError(error, force);
            },
            {
                enableHighAccuracy: true,
                timeout: 20000, // Increase timeout
                maximumAge: 60000 // Cache for 1 minute
            }
        );
    }

    isValidIndonesianCoordinate(location) {
        return location.latitude >= -11 && location.latitude <= 6 && 
               location.longitude >= 95 && location.longitude <= 141;
    }

    fallbackToSavedLocation() {
        const saved = localStorage.getItem('userLocation');
        if (saved && !this.userLocation) {
            try { 
                this.userLocation = JSON.parse(saved); 
                console.log('📍 Menggunakan lokasi tersimpan:', this.userLocation);
            } catch (e) { 
                this.userLocation = null; 
            }
        }
    }

    handleLocationError(error, force) {
        console.warn('❌ Gagal mendapatkan lokasi GPS:', {
            code: error.code,
            message: error.message,
            force: force
        });
        
        // Error codes: 1=PERMISSION_DENIED, 2=POSITION_UNAVAILABLE, 3=TIMEOUT
        let errorMsg = '';
        switch(error.code) {
            case 1:
                errorMsg = 'Izin lokasi ditolak. Aktifkan GPS dan izinkan akses lokasi.';
                break;
            case 2:
                errorMsg = 'Lokasi tidak tersedia. Pastikan GPS aktif.';
                break;
            case 3:
                errorMsg = 'Timeout mendapatkan lokasi. Coba lagi.';
                break;
            default:
                errorMsg = 'Error tidak dikenal dalam mendapatkan lokasi.';
        }
        
        // Jika dipaksa refresh tapi gagal, tetap lanjut dengan yang ada
        if (force || !this.userLocation) {
            const saved = localStorage.getItem('userLocation');
            const savedAt = parseInt(localStorage.getItem('userLocationUpdatedAt') || '0', 10);
            const isStale = !savedAt || (Date.now() - savedAt > this.LOCATION_TTL_MS);
            
            if (saved && !isStale) {
                try { 
                    this.userLocation = JSON.parse(saved); 
                    console.log('📍 Menggunakan lokasi tersimpan (fallback):', this.userLocation);
                } catch (e) { 
                    this.userLocation = null; 
                }
            } else {
                console.log('🚫 Tidak ada lokasi tersimpan yang valid');
            }
        }
        
        // Dispatch error event
        document.dispatchEvent(new CustomEvent('locationError', { 
            detail: { code: error.code, message: errorMsg }
        }));
    }

    bindLocationEvents() {
        // Location status update handlers
        document.addEventListener('locationUpdated', (e) => {
            this.updateLocationStatus('active', `Lokasi aktif${e.detail.accuracy ? ` (±${Math.round(e.detail.accuracy)}m)` : ''}`, 'fas fa-location-dot');
            console.log('🎯 Location status updated to active');
        });

        document.addEventListener('locationError', (e) => {
            this.updateLocationStatus('error', 'Lokasi tidak tersedia', 'fas fa-location-slash');
            console.log('❌ Location status updated to error:', e.detail.message);
        });

        // Update location status on page load
        document.addEventListener('DOMContentLoaded', () => {
            this.initializeLocationStatus();
        });
    }

    updateLocationStatus(status, text, iconClass) {
        const locationStatus = document.getElementById('locationStatus');
        const locationText = document.getElementById('locationText');
        const locationIcon = document.getElementById('locationIcon');
        
        if (locationStatus && locationText && locationIcon) {
            locationStatus.className = `location-status ${status}`;
            locationIcon.className = iconClass;
            locationText.textContent = text;
        }
    }

    initializeLocationStatus() {
        this.updateLocationStatus('detecting', 'Mendeteksi lokasi...', 'fas fa-spinner fa-spin');
        
        // Check if we have saved location
        const saved = localStorage.getItem('userLocation');
        const savedAt = parseInt(localStorage.getItem('userLocationUpdatedAt') || '0', 10);
        const isStale = !savedAt || (Date.now() - savedAt > this.LOCATION_TTL_MS);
        
        if (saved && !isStale) {
            try {
                const savedLocation = JSON.parse(saved);
                const accuracy = savedLocation.accuracy ? ` (±${Math.round(savedLocation.accuracy)}m)` : '';
                
                this.updateLocationStatus('active', `Lokasi tersimpan${accuracy}`, 'fas fa-location-dot');
                console.log('📍 Using saved location on startup');
            } catch (e) {
                console.warn('Error parsing saved location:', e);
            }
        }
    }

    // Public method to get current location
    getCurrentLocation() {
        return this.userLocation;
    }

    // Public method to force location refresh
    refreshLocation() {
        this.getUserLocation(true);
    }
}

// Initialize Location Handler
window.locationHandler = new LocationHandler();
