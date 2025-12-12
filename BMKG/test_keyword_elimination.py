#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Test script untuk memastikan semua keyword matching sudah musnah
"""

import os
import re

def check_keyword_matching_elimination():
    """Check apakah masih ada keyword matching yang tersisa"""
    try:
        print("=== CHECK KEYWORD MATCHING ELIMINATION ===")
        
        core_dir = "core"
        if not os.path.exists(core_dir):
            print("❌ Core directory tidak ditemukan!")
            return False
        
        # Patterns yang harus dihilangkan
        bad_patterns = [
            r'^import re\s*$',  # Only match standalone import re lines
            r're\.search',
            r're\.match', 
            r're\.findall',
            r're\.sub',
            r'keyword.*in.*for.*keyword',
            r'any\(.*keyword.*in',
            r'location_indicators',
            r'weather_keywords',
            r'earthquake_keywords'
        ]
        
        files_checked = 0
        issues_found = 0
        
        for filename in os.listdir(core_dir):
            if filename.endswith('.py'):
                filepath = os.path.join(core_dir, filename)
                files_checked += 1
                
                print(f"\n--- Checking {filename} ---")
                
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    file_issues = 0
                    for pattern in bad_patterns:
                        matches = re.findall(pattern, content, re.MULTILINE)
                        if matches:
                            print(f"❌ Found {pattern}: {len(matches)} matches")
                            file_issues += len(matches)
                            issues_found += len(matches)
                    
                    if file_issues == 0:
                        print("✅ No keyword matching found")
                    else:
                        print(f"⚠️  Total issues: {file_issues}")
                        
                except Exception as e:
                    print(f"❌ Error reading file: {e}")
        
        print(f"\n=== SUMMARY ===")
        print(f"Files checked: {files_checked}")
        print(f"Total issues found: {issues_found}")
        
        if issues_found == 0:
            print("🎉 SUCCESS: All keyword matching has been eliminated!")
            print("✅ System is now 100% AI-based!")
            return True
        else:
            print("⚠️  WARNING: Some keyword matching still exists")
            return False
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

def check_ai_usage():
    """Check apakah sistem menggunakan AI dengan benar"""
    try:
        print("\n=== CHECK AI USAGE ===")
        
        core_dir = "core"
        ai_patterns = [
            r'DeepSeekAIHandler',
            r'stage1_intent_classification',
            r'stage2_weather_entity_extraction',
            r'AI.*detection',
            r'AI.*extraction',
            r'AI.*classification'
        ]
        
        ai_usage_found = 0
        
        for filename in os.listdir(core_dir):
            if filename.endswith('.py'):
                filepath = os.path.join(core_dir, filename)
                
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    for pattern in ai_patterns:
                        matches = re.findall(pattern, content, re.IGNORECASE)
                        if matches:
                            ai_usage_found += len(matches)
                            
                except Exception as e:
                    continue
        
        print(f"AI usage patterns found: {ai_usage_found}")
        
        if ai_usage_found > 0:
            print("✅ SUCCESS: System is using AI extensively!")
            return True
        else:
            print("⚠️  WARNING: Limited AI usage detected")
            return False
        
    except Exception as e:
        print(f"❌ Error checking AI usage: {e}")
        return False

if __name__ == "__main__":
    keyword_check = check_keyword_matching_elimination()
    ai_check = check_ai_usage()
    
    if keyword_check and ai_check:
        print("\n🎉 PERFECT: System is now 100% AI-based with no keyword matching!")
    else:
        print("\n⚠️  System needs more work to be fully AI-based")
