#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test script untuk debug DeepSeek AI Handler secara langsung
"""

import sys
import os
sys.path.append('BMKG')

from core.chatbot import BMKGAIChatbot
from core.deepseek_ai_handler import DeepSeekAIHandler

def test_direct_handler():
    """Test DeepSeek handler secara langsung"""
    
    print("Testing DeepSeek AI Handler directly...")
    
    # Inisialisasi chatbot dan handler
    chatbot = BMKGAIChatbot()
    handler = DeepSeekAIHandler(chatbot)
    
    # Test pertanyaan cuaca
    test_questions = [
        "Bagaimana cuaca hari ini?",
        "Cuaca di Jakarta bagaimana?",
        "Ada gempa terbaru?",
        "Tentang BMKG",
        "Halo, apa kabar?"
    ]
    
    for i, question in enumerate(test_questions, 1):
        print(f"\n[{i}] Testing: {question}")
        print("-" * 50)
        
        try:
            # Test handle_casual_conversation
            response = handler.handle_casual_conversation(question, f"test_user_{i}")
            print(f"Response: {response[:200]}...")
            
        except Exception as e:
            print(f"ERROR: {str(e)}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    test_direct_handler()
