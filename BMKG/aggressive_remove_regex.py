#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Script AGGRESSIVE untuk menghapus SEMUA regex dan keyword matching
"""

import os
import re

def aggressive_remove_regex(filepath):
    """Aggressively remove semua regex dari file"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        new_lines = []
        changed = False
        
        for line in lines:
            original_line = line
            
            # Remove import re lines completely
            if re.match(r'^\s*import re\s*$', line.strip()):
                new_lines.append('# import re  # REMOVED - NO REGEX MATCHING!\n')
                changed = True
                continue
            
            # Remove lines with re.search, re.match, re.findall, re.sub
            if re.search(r're\.(search|match|findall|sub)', line):
                new_lines.append('# ' + line.rstrip() + '  # REMOVED - NO REGEX MATCHING!\n')
                changed = True
                continue
            
            # Remove keyword matching patterns
            if re.search(r'any\([^)]*keyword[^)]*\)', line):
                new_lines.append('# ' + line.rstrip() + '  # REMOVED - NO KEYWORD MATCHING!\n')
                changed = True
                continue
            
            if re.search(r'for keyword in', line):
                new_lines.append('# ' + line.rstrip() + '  # REMOVED - NO KEYWORD MATCHING!\n')
                changed = True
                continue
            
            # Remove location_indicators, weather_keywords, earthquake_keywords
            if re.search(r'(location_indicators|weather_keywords|earthquake_keywords)\s*=', line):
                new_lines.append('# ' + line.rstrip() + '  # REMOVED - NO KEYWORD MATCHING!\n')
                changed = True
                continue
            
            # Keep the line as is
            new_lines.append(line)
        
        # Only write if content changed
        if changed:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.writelines(new_lines)
            return True
        
        return False
        
    except Exception as e:
        print(f"Error processing {filepath}: {e}")
        return False

def main():
    """Main function"""
    try:
        print("=== AGGRESSIVE REMOVAL OF ALL REGEX AND KEYWORD MATCHING ===")
        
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
                
                if aggressive_remove_regex(filepath):
                    print(f"✅ Changed: {filename}")
                    files_changed += 1
                else:
                    print(f"⚪ No changes: {filename}")
        
        print(f"\n=== SUMMARY ===")
        print(f"Files processed: {files_processed}")
        print(f"Files changed: {files_changed}")
        
        if files_changed > 0:
            print("🎉 SUCCESS: All regex and keyword matching aggressively removed!")
        else:
            print("ℹ️  No changes needed")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
