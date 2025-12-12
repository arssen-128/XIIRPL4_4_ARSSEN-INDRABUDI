#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test script untuk debug stage processing
"""

import sys
import os
sys.path.append('BMKG')

from core.chatbot import BMKGAIChatbot
from core.deepseek_ai_handler import DeepSeekAIHandler

def test_stage_processing():
    """Test stage processing secara langsung"""
    
    print("Testing Stage Processing...")
    
    # Inisialisasi chatbot dan handler
    chatbot = BMKGAIChatbot()
    handler = DeepSeekAIHandler(chatbot)
    
    test_questions = [
        "Bagaimana cuaca hari ini?",
        "Cuaca di Jakarta bagaimana?", 
        "Ada gempa terbaru?",
    ]
    
    for i, question in enumerate(test_questions, 1):
        print(f"\n[{i}] Testing Stage Processing: {question}")
        print("-" * 60)
        
        try:
            # Test stage processing langsung
            result = handler.stage_weather_processing(question, f"test_user_{i}")
            
            print(f"Result type: {type(result)}")
            print(f"Result length: {len(str(result))}")
            
            # Handle encoding issues
            try:
                result_preview = str(result)[:200]
                print(f"Result preview: {result_preview}...")
            except UnicodeEncodeError:
                result_preview = str(result)[:200].encode('ascii', 'ignore').decode('ascii')
                print(f"Result preview: {result_preview}...")
            
            if "Saya siap membantu Anda dengan informasi cuaca" in str(result):
                print("WARNING: Generic fallback response detected!")
            else:
                print("SUCCESS: Specific response detected!")
                
        except Exception as e:
            print(f"ERROR: {str(e)}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    test_stage_processing()
