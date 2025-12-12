#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
API Configuration Manager untuk BMKG AI Chatbot
Mengelola API keys secara dinamis dari admin dashboard
"""

import json
import os
import logging
from datetime import datetime
from typing import List, Dict, Any, Optional

logger = logging.getLogger(__name__)

class APIConfigManager:
    """Manager untuk mengelola konfigurasi API keys secara dinamis"""
    
    def __init__(self, config_file="config/api_config.json"):
        self.config_file = config_file
        self.config_data = self._load_config()
        
    def _load_config(self) -> Dict[str, Any]:
        """Load konfigurasi dari file JSON"""
        try:
            # Pastikan direktori config ada
            config_dir = os.path.dirname(self.config_file)
            if not os.path.exists(config_dir):
                os.makedirs(config_dir, exist_ok=True)
            
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            else:
                # Buat konfigurasi default jika file tidak ada
                default_config = {
                    "openrouter_api_keys": [
                        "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"
                    ],
                    "current_active_key_index": 0,
                    "backup_keys": [],
                    "last_updated": datetime.now().isoformat(),
                    "updated_by": "system",
                    "notes": "Default configuration"
                }
                self._save_config(default_config)
                return default_config
                
        except Exception as e:
            logger.error(f"Error loading API config: {e}")
            # Fallback ke konfigurasi default
            return {
                "openrouter_api_keys": [
                    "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"
                ],
                "current_active_key_index": 0,
                "backup_keys": [],
                "last_updated": datetime.now().isoformat(),
                "updated_by": "system",
                "notes": "Fallback configuration"
            }
    
    def _save_config(self, config_data: Dict[str, Any]) -> bool:
        """Simpan konfigurasi ke file JSON"""
        try:
            # Pastikan direktori config ada
            config_dir = os.path.dirname(self.config_file)
            if not os.path.exists(config_dir):
                os.makedirs(config_dir, exist_ok=True)
            
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config_data, f, indent=2, ensure_ascii=False)
            
            logger.info(f"API config saved to {self.config_file}")
            return True
            
        except Exception as e:
            logger.error(f"Error saving API config: {e}")
            return False
    
    def get_current_api_key(self) -> str:
        """Dapatkan API key yang sedang aktif"""
        try:
            keys = self.config_data.get("openrouter_api_keys", [])
            active_index = self.config_data.get("current_active_key_index", 0)
            
            if keys and 0 <= active_index < len(keys):
                return keys[active_index]
            elif keys:
                # Fallback ke key pertama jika index tidak valid
                return keys[0]
            else:
                # Fallback ke hardcoded key jika tidak ada keys
                return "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"
                
        except Exception as e:
            logger.error(f"Error getting current API key: {e}")
            return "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"
    
    def get_all_api_keys(self) -> List[str]:
        """Dapatkan semua API keys"""
        return self.config_data.get("openrouter_api_keys", [])
    
    def add_api_key(self, new_key: str, updated_by: str = "admin") -> bool:
        """Tambah API key baru"""
        try:
            if not new_key or not new_key.startswith("sk-or-v1-"):
                logger.warning("Invalid API key format")
                return False
            
            # Reload config untuk memastikan data terbaru
            self.config_data = self._load_config()
            
            keys = self.config_data.get("openrouter_api_keys", [])
            if new_key not in keys:
                keys.append(new_key)
                self.config_data["openrouter_api_keys"] = keys
                self.config_data["last_updated"] = datetime.now().isoformat()
                self.config_data["updated_by"] = updated_by
                
                return self._save_config(self.config_data)
            else:
                logger.info("API key already exists")
                return True
                
        except Exception as e:
            logger.error(f"Error adding API key: {e}")
            return False
    
    def remove_api_key(self, key_to_remove: str, updated_by: str = "admin") -> bool:
        """Hapus API key"""
        try:
            # Reload config untuk memastikan data terbaru
            self.config_data = self._load_config()
            
            keys = self.config_data.get("openrouter_api_keys", [])
            if key_to_remove in keys and len(keys) > 1:  # Pastikan minimal ada 1 key
                keys.remove(key_to_remove)
                self.config_data["openrouter_api_keys"] = keys
                
                # Adjust active index jika perlu
                active_index = self.config_data.get("current_active_key_index", 0)
                if active_index >= len(keys):
                    self.config_data["current_active_key_index"] = 0
                
                self.config_data["last_updated"] = datetime.now().isoformat()
                self.config_data["updated_by"] = updated_by
                
                return self._save_config(self.config_data)
            else:
                logger.warning("Cannot remove API key - insufficient keys or key not found")
                return False
                
        except Exception as e:
            logger.error(f"Error removing API key: {e}")
            return False
    
    def set_active_key(self, key_index: int, updated_by: str = "admin") -> bool:
        """Set API key aktif berdasarkan index"""
        try:
            # Reload config untuk memastikan data terbaru
            self.config_data = self._load_config()
            
            keys = self.config_data.get("openrouter_api_keys", [])
            if 0 <= key_index < len(keys):
                self.config_data["current_active_key_index"] = key_index
                self.config_data["last_updated"] = datetime.now().isoformat()
                self.config_data["updated_by"] = updated_by
                
                return self._save_config(self.config_data)
            else:
                logger.warning(f"Invalid key index: {key_index}")
                return False
                
        except Exception as e:
            logger.error(f"Error setting active key: {e}")
            return False
    
    def get_config_info(self) -> Dict[str, Any]:
        """Dapatkan informasi konfigurasi lengkap"""
        try:
            # Reload config untuk memastikan data terbaru
            self.config_data = self._load_config()
            
            keys = self.config_data.get("openrouter_api_keys", [])
            active_index = self.config_data.get("current_active_key_index", 0)
            
            return {
                "total_keys": len(keys),
                "active_key_index": active_index,
                "active_key_preview": keys[active_index][:20] + "..." if keys else "No keys",
                "last_updated": self.config_data.get("last_updated", "Unknown"),
                "updated_by": self.config_data.get("updated_by", "Unknown"),
                "notes": self.config_data.get("notes", ""),
                "keys_preview": [key[:20] + "..." for key in keys] if keys else []
            }
            
        except Exception as e:
            logger.error(f"Error getting config info: {e}")
            return {
                "total_keys": 0,
                "active_key_index": 0,
                "active_key_preview": "Error",
                "last_updated": "Error",
                "updated_by": "Error",
                "notes": f"Error: {str(e)}",
                "keys_preview": []
            }
    
    def test_api_key(self, api_key: str) -> Dict[str, Any]:
        """Test apakah API key valid"""
        try:
            import requests
            
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            }
            
            # Test dengan request sederhana
            test_payload = {
                "model": "deepseek/deepseek-chat",
                "messages": [{"role": "user", "content": "test"}],
                "max_tokens": 10
            }
            
            response = requests.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers=headers,
                json=test_payload,
                timeout=10
            )
            
            if response.status_code == 200:
                return {
                    "valid": True,
                    "status_code": response.status_code,
                    "message": "API key is valid"
                }
            else:
                return {
                    "valid": False,
                    "status_code": response.status_code,
                    "message": f"API key test failed: {response.status_code}"
                }
                
        except Exception as e:
            return {
                "valid": False,
                "status_code": 0,
                "message": f"Error testing API key: {str(e)}"
            }
    
    def reload_config(self):
        """Reload konfigurasi dari file"""
        self.config_data = self._load_config()
        logger.info("API config reloaded")

# Global instance untuk digunakan di seluruh aplikasi
api_config_manager = APIConfigManager()
