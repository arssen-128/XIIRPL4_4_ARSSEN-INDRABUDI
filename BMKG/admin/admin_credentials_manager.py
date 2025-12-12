#!/usr/bin/env python3
"""
Admin Credentials Manager untuk BMKG Admin Dashboard
Fitur: Load, Save, Validate, Change Admin Credentials
"""

import json
import os
import hashlib
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class AdminCredentialsManager:
    """Manager untuk mengelola admin credentials"""
    
    def __init__(self, config_file='admin_config.json'):
        self.config_file = os.path.join(os.path.dirname(__file__), config_file)
        self.config = self._load_config()
    
    def _load_config(self):
        """Load konfigurasi admin dari file"""
        if not os.path.exists(self.config_file):
            logger.warning(f"Admin config file not found: {self.config_file}. Creating with default.")
            default_config = {
                "admin_credentials": {
                    "username": "admin",
                    "password": "bmkg2024",
                    "last_updated": datetime.now().isoformat(),
                    "updated_by": "system_init"
                },
                "security_settings": {
                    "min_password_length": 6,
                    "require_special_chars": False,
                    "session_timeout_days": 7
                }
            }
            self._save_config(default_config)
            return default_config
        
        try:
            with open(self.config_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error loading admin config: {e}")
            return self._get_default_config()
    
    def _save_config(self, config_data):
        """Save konfigurasi admin ke file"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config_data, f, indent=2)
            self.config = config_data
            logger.info("Admin config saved successfully")
        except Exception as e:
            logger.error(f"Error saving admin config: {e}")
            raise
    
    def _get_default_config(self):
        """Get default configuration"""
        return {
            "admin_credentials": {
                "username": "admin",
                "password": "bmkg2024",
                "last_updated": datetime.now().isoformat(),
                "updated_by": "system_init"
            },
            "security_settings": {
                "min_password_length": 6,
                "require_special_chars": False,
                "session_timeout_days": 7
            }
        }
    
    def _hash_password(self, password):
        """Hash password menggunakan SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def validate_credentials(self, username, password):
        """Validate admin credentials"""
        try:
            stored_username = self.config['admin_credentials']['username']
            stored_password = self.config['admin_credentials']['password']
            
            # Check username
            if username != stored_username:
                return False
            
            # Check password (compare hashed)
            hashed_password = self._hash_password(password)
            return hashed_password == stored_password
            
        except Exception as e:
            logger.error(f"Error validating credentials: {e}")
            return False
    
    def change_password(self, old_password, new_password, updated_by="admin"):
        """Change admin password"""
        try:
            # Validate old password
            if not self.validate_credentials(self.config['admin_credentials']['username'], old_password):
                return {'success': False, 'message': 'Password lama salah'}
            
            # Validate new password
            validation_result = self._validate_password(new_password)
            if not validation_result['valid']:
                return {'success': False, 'message': validation_result['message']}
            
            # Update password
            self.config['admin_credentials']['password'] = self._hash_password(new_password)
            self.config['admin_credentials']['last_updated'] = datetime.now().isoformat()
            self.config['admin_credentials']['updated_by'] = updated_by
            
            self._save_config(self.config)
            
            logger.info(f"Admin password changed by {updated_by}")
            return {'success': True, 'message': 'Password berhasil diubah'}
            
        except Exception as e:
            logger.error(f"Error changing password: {e}")
            return {'success': False, 'message': f'Error: {str(e)}'}
    
    def change_username(self, current_password, new_username, updated_by="admin"):
        """Change admin username"""
        try:
            # Validate current password
            if not self.validate_credentials(self.config['admin_credentials']['username'], current_password):
                return {'success': False, 'message': 'Password saat ini salah'}
            
            # Validate new username
            validation_result = self._validate_username(new_username)
            if not validation_result['valid']:
                return {'success': False, 'message': validation_result['message']}
            
            # Update username
            self.config['admin_credentials']['username'] = new_username
            self.config['admin_credentials']['last_updated'] = datetime.now().isoformat()
            self.config['admin_credentials']['updated_by'] = updated_by
            
            self._save_config(self.config)
            
            logger.info(f"Admin username changed from {self.config['admin_credentials']['username']} to {new_username} by {updated_by}")
            return {'success': True, 'message': 'Username berhasil diubah'}
            
        except Exception as e:
            logger.error(f"Error changing username: {e}")
            return {'success': False, 'message': f'Error: {str(e)}'}
    
    def _validate_password(self, password):
        """Validate password strength"""
        min_length = self.config['security_settings']['min_password_length']
        
        if len(password) < min_length:
            return {'valid': False, 'message': f'Password minimal {min_length} karakter'}
        
        if self.config['security_settings']['require_special_chars']:
            if not any(char in "!@#$%^&*()_+-=[]{}|;:,.<>?" for char in password):
                return {'valid': False, 'message': 'Password harus mengandung karakter khusus'}
        
        return {'valid': True, 'message': 'Password valid'}
    
    def _validate_username(self, username):
        """Validate username"""
        if len(username) < 3:
            return {'valid': False, 'message': 'Username minimal 3 karakter'}
        
        if len(username) > 20:
            return {'valid': False, 'message': 'Username maksimal 20 karakter'}
        
        if not username.replace('_', '').replace('-', '').isalnum():
            return {'valid': False, 'message': 'Username hanya boleh mengandung huruf, angka, underscore (_), dan dash (-)'}
        
        return {'valid': True, 'message': 'Username valid'}
    
    def get_admin_info(self):
        """Get admin information (without password)"""
        try:
            return {
                'username': self.config['admin_credentials']['username'],
                'last_updated': self.config['admin_credentials']['last_updated'],
                'updated_by': self.config['admin_credentials']['updated_by'],
                'security_settings': self.config['security_settings']
            }
        except Exception as e:
            logger.error(f"Error getting admin info: {e}")
            return None
    
    def reload_config(self):
        """Reload config dari file"""
        self.config = self._load_config()
        logger.info("Admin config reloaded from file")

# Global instance
admin_credentials_manager = AdminCredentialsManager()
