#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script untuk menghapus semua emoji dari file deepseek_ai_handler.py
"""

import re

def remove_emojis_from_file(file_path):
    """Hapus semua emoji dari file"""
    
    # Baca file
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Pattern untuk emoji Unicode
    emoji_pattern = re.compile(
        "["
        "\U0001F600-\U0001F64F"  # emoticons
        "\U0001F300-\U0001F5FF"  # symbols & pictographs
        "\U0001F680-\U0001F6FF"  # transport & map symbols
        "\U0001F1E0-\U0001F1FF"  # flags (iOS)
        "\U00002702-\U000027B0"  # dingbats
        "\U000024C2-\U0001F251"  # enclosed characters
        "]+", 
        flags=re.UNICODE
    )
    
    # Hapus emoji
    cleaned_content = emoji_pattern.sub('', content)
    
    # Tulis kembali file
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(cleaned_content)
    
    print(f"Emoji removed from {file_path}")

if __name__ == "__main__":
    remove_emojis_from_file("core/deepseek_ai_handler.py")
