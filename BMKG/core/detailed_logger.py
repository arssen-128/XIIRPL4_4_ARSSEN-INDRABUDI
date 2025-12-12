import os
import json
import threading
from datetime import datetime
from typing import Dict, Any, Optional


class DetailedStageLogger:
    """Logger detail untuk tracking Stage 1-5 dengan format konsisten"""
    
    def __init__(self, session_id: str, log_path: str = 'logs/system_debug.log'):
        self.session_id = session_id
        self.log_path = log_path
        self._lock = threading.Lock()
        
        # Pastikan direktori logs ada
        os.makedirs(os.path.dirname(self.log_path), exist_ok=True)
        
        # Inisialisasi file log
        if not os.path.exists(self.log_path):
            with open(self.log_path, 'a', encoding='utf-8') as f:
                f.write(f"=== SYSTEM DEBUG LOG STARTED ===\n")
    
    def _get_timestamp(self) -> str:
        """Format timestamp konsisten"""
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    def _truncate_data(self, data: Any, max_length: int = 500) -> str:
        """Truncate data panjang untuk readability"""
        if data is None:
            return "None"
        
        data_str = str(data)
        if len(data_str) <= max_length:
            return data_str
        
        return data_str[:max_length] + "...[TRUNCATED]"
    
    def _write_log(self, stage: str, component: str, status: str, details: str, data: Optional[Dict] = None):
        """Write log entry dengan format konsisten"""
        timestamp = self._get_timestamp()
        
        # Format utama
        log_entry = f"[{timestamp}] [SESSION:{self.session_id}] [{stage}] [{component}] [{status}] {details}"
        
        # Tambahkan data jika ada
        if data:
            data_str = self._truncate_data(json.dumps(data, ensure_ascii=False, indent=2))
            log_entry += f"\n    DATA: {data_str}"
        
        # Write ke file dengan thread safety
        with self._lock:
            with open(self.log_path, 'a', encoding='utf-8') as f:
                f.write(log_entry + "\n")
    
    # ===== STAGE 1 - KATEGORISASI PERTANYAAN =====
    
    def stage1_start(self, user_question: str):
        """Log awal Stage 1 - Kategorisasi"""
        self._write_log(
            "STAGE 1/5", 
            "KATEGORISASI", 
            "START", 
            f"User question: '{user_question}'"
        )
    
    def stage1_ai_request(self, request_text: str):
        """Log request ke AI untuk kategorisasi"""
        self._write_log(
            "STAGE 1/5", 
            "AI_REQUEST", 
            "SENDING", 
            "Sending to AI for intent classification",
            {"request": request_text}
        )
    
    def stage1_ai_response(self, response: Dict):
        """Log response AI untuk kategorisasi"""
        self._write_log(
            "STAGE 1/5", 
            "AI_RESPONSE", 
            "RECEIVED", 
            f"AI response received",
            response
        )
    
    def stage1_result(self, intent: str, confidence: float, reasoning: str = None):
        """Log hasil kategorisasi"""
        details = f"Intent: {intent} (Confidence: {confidence})"
        if reasoning:
            details += f" | Reasoning: {reasoning}"
        
        self._write_log(
            "STAGE 1/5", 
            "KATEGORISASI", 
            "SUCCESS", 
            details
        )
    
    def stage1_error(self, error: str):
        """Log error di Stage 1"""
        self._write_log(
            "STAGE 1/5", 
            "KATEGORISASI", 
            "ERROR", 
            f"Error: {error}"
        )
    
    # ===== STAGE 2 - LOKASI/CONTEXT EXTRACTOR =====
    
    def stage2_start(self, message: str, intent: str):
        """Log awal Stage 2 - Entity Extraction"""
        self._write_log(
            "STAGE 2/5", 
            "ENTITY_EXTRACTION", 
            "START", 
            f"Extracting entities from: '{message}' | Intent: {intent}"
        )
    
    def stage2_location_detected(self, location: str, method: str = "AI"):
        """Log lokasi yang terdeteksi"""
        self._write_log(
            "STAGE 2/5", 
            "LOCATION_DETECTION", 
            "DETECTED", 
            f"Location detected: '{location}' | Method: {method}"
        )
    
    def stage2_ambiguity_found(self, locations: list):
        """Log ambiguitas lokasi (contoh: 'Tuban')"""
        self._write_log(
            "STAGE 2/5", 
            "LOCATION_AMBIGUITY", 
            "FOUND", 
            f"Multiple locations found: {locations}",
            {"possible_locations": locations}
        )
    
    def stage2_filtering_result(self, selected_location: str, filter_method: str):
        """Log hasil filtering lokasi"""
        self._write_log(
            "STAGE 2/5", 
            "LOCATION_FILTERING", 
            "RESULT", 
            f"Selected: '{selected_location}' | Method: {filter_method}"
        )
    
    def stage2_entities_result(self, entities: Dict):
        """Log hasil ekstraksi entitas"""
        self._write_log(
            "STAGE 2/5", 
            "ENTITY_EXTRACTION", 
            "SUCCESS", 
            f"Entities extracted successfully",
            entities
        )
    
    def stage2_error(self, error: str):
        """Log error di Stage 2"""
        self._write_log(
            "STAGE 2/5", 
            "ENTITY_EXTRACTION", 
            "ERROR", 
            f"Error: {error}"
        )
    
    # ===== STAGE 3 - WILAYAH & DATA MAPPING =====
    
    def stage3_start(self, location: str):
        """Log awal Stage 3 - Location Normalization"""
        self._write_log(
            "STAGE 3/5", 
            "LOCATION_NORMALIZATION", 
            "START", 
            f"Normalizing location: '{location}'"
        )
    
    def stage3_city_default_used(self, location: str, city_code: str):
        """Log penggunaan city default code"""
        self._write_log(
            "STAGE 3/5", 
            "CITY_DEFAULT", 
            "USED", 
            f"Using city default: '{location}' → {city_code}"
        )
    
    def stage3_ai_mapping_request(self, location: str):
        """Log request AI untuk mapping wilayah"""
        self._write_log(
            "STAGE 3/5", 
            "AI_MAPPING", 
            "REQUEST", 
            f"Requesting AI mapping for: '{location}'"
        )
    
    def stage3_ai_mapping_response(self, response: Dict):
        """Log response AI untuk mapping wilayah"""
        self._write_log(
            "STAGE 3/5", 
            "AI_MAPPING", 
            "RESPONSE", 
            f"AI mapping response received",
            response
        )
    
    def stage3_decision(self, decision: str, reason: str = None):
        """Log decision mapping (ADM4 langsung atau combo box)"""
        details = f"Decision: {decision}"
        if reason:
            details += f" | Reason: {reason}"
        
        self._write_log(
            "STAGE 3/5", 
            "MAPPING_DECISION", 
            "MADE", 
            details
        )
    
    def stage3_mapping_result(self, location_data: Dict):
        """Log hasil mapping wilayah"""
        self._write_log(
            "STAGE 3/5", 
            "LOCATION_NORMALIZATION", 
            "SUCCESS", 
            f"Location mapped successfully",
            location_data
        )
    
    def stage3_error(self, error: str):
        """Log error di Stage 3"""
        self._write_log(
            "STAGE 3/5", 
            "LOCATION_NORMALIZATION", 
            "ERROR", 
            f"Error: {error}"
        )
    
    # ===== STAGE 4 - API/DATA FETCHING =====
    
    def stage4_start(self, api_type: str, location: str):
        """Log awal Stage 4 - API Request"""
        self._write_log(
            "STAGE 4/5", 
            "API_REQUEST", 
            "START", 
            f"Fetching {api_type} data for: '{location}'"
        )
    
    def stage4_api_call(self, api_url: str, params: Dict = None):
        """Log API call yang dilakukan"""
        self._write_log(
            "STAGE 4/5", 
            "API_CALL", 
            "CALLING", 
            f"API URL: {api_url}",
            {"parameters": params} if params else None
        )
    
    def stage4_api_response(self, response_status: int, response_size: int = None):
        """Log response API"""
        details = f"Response status: {response_status}"
        if response_size:
            details += f" | Size: {response_size} bytes"
        
        self._write_log(
            "STAGE 4/5", 
            "API_RESPONSE", 
            "RECEIVED", 
            details
        )
    
    def stage4_raw_data(self, raw_data: Any):
        """Log data mentah dari API"""
        self._write_log(
            "STAGE 4/5", 
            "RAW_DATA", 
            "RECEIVED", 
            f"Raw API data received",
            {"data_sample": self._truncate_data(raw_data, 1000)}
        )
    
    def stage4_data_processing(self, processing_steps: list):
        """Log langkah-langkah processing data"""
        self._write_log(
            "STAGE 4/5", 
            "DATA_PROCESSING", 
            "STEPS", 
            f"Processing steps: {len(processing_steps)} steps",
            {"steps": processing_steps}
        )
    
    def stage4_success(self, data_summary: str):
        """Log sukses Stage 4"""
        self._write_log(
            "STAGE 4/5", 
            "API_REQUEST", 
            "SUCCESS", 
            f"Data fetched successfully: {data_summary}"
        )
    
    def stage4_error(self, error: str):
        """Log error di Stage 4"""
        self._write_log(
            "STAGE 4/5", 
            "API_REQUEST", 
            "ERROR", 
            f"Error: {error}"
        )
    
    # ===== STAGE 5 - OUTPUT FORMATTER =====
    
    def stage5_start(self):
        """Log awal Stage 5 - Output Formatting"""
        self._write_log(
            "STAGE 5/5", 
            "OUTPUT_FORMATTING", 
            "START", 
            "Starting response formatting"
        )
    
    def stage5_ai_request(self, prompt: str):
        """Log AI request untuk Stage 5 - Output Formatting"""
        self._write_log(
            "STAGE 5/5", 
            "AI_REQUEST", 
            "SENDING", 
            "Sending to AI for response formatting",
            {"request": prompt}
        )
    
    def stage5_ai_response(self, response_data: Dict):
        """Log AI response untuk Stage 5 - Output Formatting"""
        self._write_log(
            "STAGE 5/5", 
            "AI_RESPONSE", 
            "RECEIVED", 
            "AI response received",
            response_data
        )
    
    def stage5_data_processing(self, processing_type: str):
        """Log processing data untuk output"""
        self._write_log(
            "STAGE 5/5", 
            "DATA_PROCESSING", 
            "PROCESSING", 
            f"Processing data for: {processing_type}"
        )
    
    def stage5_json_created(self, json_data: Dict):
        """Log JSON final yang dibuat"""
        self._write_log(
            "STAGE 5/5", 
            "JSON_CREATION", 
            "CREATED", 
            f"Final JSON created",
            {"json_structure": self._truncate_data(json_data, 800)}
        )
    
    def stage5_preview(self, preview_data: str):
        """Log preview data sebelum dikirim ke user"""
        self._write_log(
            "STAGE 5/5", 
            "OUTPUT_PREVIEW", 
            "READY", 
            f"Output preview ready",
            {"preview": self._truncate_data(preview_data, 600)}
        )
    
    def stage5_emergency_fallback(self, reason: str):
        """Log emergency fallback/notifikasi developer"""
        self._write_log(
            "STAGE 5/5", 
            "EMERGENCY_FALLBACK", 
            "TRIGGERED", 
            f"Emergency fallback triggered: {reason}"
        )
    
    def stage5_success(self, response_summary: str):
        """Log sukses Stage 5"""
        self._write_log(
            "STAGE 5/5", 
            "OUTPUT_FORMATTING", 
            "SUCCESS", 
            f"Response formatted successfully: {response_summary}"
        )
    
    def stage5_error(self, error: str):
        """Log error di Stage 5"""
        self._write_log(
            "STAGE 5/5", 
            "OUTPUT_FORMATTING", 
            "ERROR", 
            f"Error: {error}"
        )
    
    # ===== GENERAL UTILITIES =====
    
    def session_start(self, user_id: str, message: str):
        """Log awal session"""
        self._write_log(
            "SESSION", 
            "START", 
            "INITIATED", 
            f"New session started | User: {user_id} | Message: '{message}'"
        )
    
    def session_end(self, final_status: str, duration_ms: int = None):
        """Log akhir session"""
        details = f"Session ended | Status: {final_status}"
        if duration_ms:
            details += f" | Duration: {duration_ms}ms"
        
        self._write_log(
            "SESSION", 
            "END", 
            "COMPLETED", 
            details
        )
    
    def fallback_triggered(self, stage: str, reason: str):
        """Log fallback yang dipicu"""
        self._write_log(
            f"FALLBACK_{stage}", 
            "TRIGGERED", 
            "ACTIVATED", 
            f"Fallback activated: {reason}"
        )
    
    def developer_notification(self, message: str, data: Dict = None):
        """Log notifikasi untuk developer"""
        self._write_log(
            "DEVELOPER", 
            "NOTIFICATION", 
            "ALERT", 
            message,
            data
        )
