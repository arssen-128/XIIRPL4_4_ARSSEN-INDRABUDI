#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Script untuk menghapus SEMUA import re dari semua file Python
"""

import os
import re

def remove_all_import_re():
    """Remove semua import re dari semua file Python"""
    try:
        print("=== REMOVING ALL IMPORT RE ===")
        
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
                
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    original_content = content
                    
                    # Remove import re lines
                    lines = content.split('\n')
                    new_lines = []
                    
                    for line in lines:
                        # Check if line is just "import re" (with optional whitespace)
                        if re.match(r'^\s*import re\s*$', line):
                            new_lines.append('# import re  # REMOVED - NO REGEX MATCHING!')
                            print(f"  Removed: {line.strip()}")
                        else:
                            new_lines.append(line)
                    
                    new_content = '\n'.join(new_lines)
                    
                    if new_content != original_content:
                        with open(filepath, 'w', encoding='utf-8') as f:
                            f.write(new_content)
                        print(f"✅ Changed: {filename}")
                        files_changed += 1
                    else:
                        print(f"⚪ No changes: {filename}")
                        
                except Exception as e:
                    print(f"❌ Error processing {filename}: {e}")
        
        print(f"\n=== SUMMARY ===")
        print(f"Files processed: {files_processed}")
        print(f"Files changed: {files_changed}")
        
        if files_changed > 0:
            print("🎉 SUCCESS: All import re removed!")
        else:
            print("ℹ️  No import re found")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    remove_all_import_re()
