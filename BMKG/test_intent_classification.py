#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test script untuk debug intent classification
"""

import sys
import os
sys.path.append('BMKG')

from core.chatbot import BMKGAIChatbot
from core.deepseek_ai_handler import DeepSeekAIHandler

def test_intent_classification():
    """Test intent classification secara langsung"""
    
    print("Testing Intent Classification...")
    
    # Inisialisasi chatbot dan handler
    chatbot = BMKGAIChatbot()
    handler = DeepSeekAIHandler(chatbot)
    
    test_questions = [
        "Bagaimana cuaca hari ini?",
        "Cuaca di Jakarta bagaimana?", 
        "Ada gempa terbaru?",
        "Tentang BMKG",
        "Halo, apa kabar?"
    ]
    
    for i, question in enumerate(test_questions, 1):
        print(f"\n[{i}] Testing Intent Classification: {question}")
        print("-" * 60)
        
        try:
            # Test intent classification langsung
            intent_result = handler.stage1_intent_classification(question, f"test_user_{i}")
            intent = intent_result.get('intent', 'Unknown')
            confidence = intent_result.get('confidence', 0.0)
            reasoning = intent_result.get('reasoning', 'No reasoning')
            
            print(f"Intent: {intent}")
            print(f"Confidence: {confidence}")
            print(f"Reasoning: {reasoning}")
            
            if intent == "General":
                print("WARNING: Intent classified as General!")
            else:
                print("SUCCESS: Intent classified correctly!")
                
        except Exception as e:
            print(f"ERROR: {str(e)}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    test_intent_classification()
