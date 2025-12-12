#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Script untuk menghapus semua regex dan keyword matching dari semua file
"""

import os
import re

def remove_regex_from_file(filepath):
    """Remove semua regex dari file"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original_content = content
        
        # Remove import re
        content = re.sub(r'^import re\s*$', '# import re  # REMOVED - NO REGEX MATCHING!', content, flags=re.MULTILINE)
        
        # Remove re.search, re.match, re.findall, re.sub
        content = re.sub(r're\.search\([^)]+\)', 'None  # REMOVED - NO REGEX MATCHING!', content)
        content = re.sub(r're\.match\([^)]+\)', 'None  # REMOVED - NO REGEX MATCHING!', content)
        content = re.sub(r're\.findall\([^)]+\)', '[]  # REMOVED - NO REGEX MATCHING!', content)
        content = re.sub(r're\.sub\([^)]+\)', 'text  # REMOVED - NO REGEX MATCHING!', content)
        
        # Remove keyword matching patterns
        content = re.sub(r'any\([^)]*keyword[^)]*\)', 'False  # REMOVED - NO KEYWORD MATCHING!', content)
        content = re.sub(r'for keyword in \[[^\]]+\]', 'for item in []  # REMOVED - NO KEYWORD MATCHING!', content)
        
        # Remove location_indicators, weather_keywords, earthquake_keywords
        content = re.sub(r'location_indicators\s*=\s*\[[^\]]+\]', 'location_indicators = []  # REMOVED - NO KEYWORD MATCHING!', content)
        content = re.sub(r'weather_keywords\s*=\s*\[[^\]]+\]', 'weather_keywords = []  # REMOVED - NO KEYWORD MATCHING!', content)
        content = re.sub(r'earthquake_keywords\s*=\s*\[[^\]]+\]', 'earthquake_keywords = []  # REMOVED - NO KEYWORD MATCHING!', content)
        
        # Only write if content changed
        if content != original_content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            return True
        
        return False
        
    except Exception as e:
        print(f"Error processing {filepath}: {e}")
        return False

def main():
    """Main function"""
    try:
        print("=== REMOVING ALL REGEX AND KEYWORD MATCHING ===")
        
        core_dir = "core"
        if not os.path.exists(core_dir):
            print("❌ Core directory tidak ditemukan!")
            return
        
        files_processed = 0
        files_changed = 0
        
        for filename in os.listdir(core_dir):
            if filename.endswith('.py'):
                filepath = os.path.join(core_dir, filename)
                files_processed += 1
                
                print(f"Processing {filename}...")
                
                if remove_regex_from_file(filepath):
                    print(f"✅ Changed: {filename}")
                    files_changed += 1
                else:
                    print(f"⚪ No changes: {filename}")
        
        print(f"\n=== SUMMARY ===")
        print(f"Files processed: {files_processed}")
        print(f"Files changed: {files_changed}")
        
        if files_changed > 0:
            print("🎉 SUCCESS: Regex and keyword matching removed!")
        else:
            print("ℹ️  No changes needed")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
