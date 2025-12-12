#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test script untuk menguji berbagai jenis pertanyaan pada BMKG AI Chatbot
dan mengidentifikasi pertanyaan yang tidak bisa dijawab dengan baik.
"""

import requests
import json
import time
import sys
from datetime import datetime

# Konfigurasi
BASE_URL = "http://localhost:5000"
TEST_USER_ID = "test_user_123"

# Daftar pertanyaan untuk diuji
TEST_QUESTIONS = [
    # === CUACA ===
    "Bagaimana cuaca hari ini?",
    "Cuaca di Jakarta bagaimana?",
    "Apakah akan hujan di Bandung?",
    "Suhu di Surabaya berapa?",
    "Prakiraan cuaca besok di Yogyakarta",
    "Cuaca di tempat yang tidak ada di database",
    "Cuaca di Mars",
    "Cuaca di koordinat 100.123, -6.456",
    
    # === GEMPA ===
    "Ada gempa terbaru?",
    "Gempa terakhir kapan?",
    "Di mana lokasi gempa terakhir?",
    "Magnitudo gempa terbaru berapa?",
    "Apakah tadi ada gempa di Jakarta?",
    "Gempa di Indonesia hari ini",
    "Data gempa terkini",
    
    # === BMKG INFO ===
    "Tentang BMKG",
    "Apa itu BMKG?",
    "Fungsi BMKG apa?",
    "Data apa yang disediakan BMKG?",
    "Jelaskan tentang meteorologi",
    "Apa itu seismologi?",
    
    # === PERTANYAAN UMUM ===
    "Halo, apa kabar?",
    "Terima kasih",
    "Siapa kamu?",
    "Apa yang bisa kamu lakukan?",
    "Bantuan",
    "Help",
    
    # === PERTANYAAN ANEH/EDGE CASES ===
    "asdfghjkl",
    "123456789",
    "!@#$%^&*()",
    "Pertanyaan dengan karakter khusus: éñçü",
    "Pertanyaan sangat panjang " * 50,
    "",
    "   ",
    "Cuaca di kota yang tidak ada",
    "Gempa di planet lain",
    "Data cuaca tahun 1900",
    "Prediksi cuaca 10 tahun ke depan",
    
    # === PERTANYAAN TEKNIS ===
    "Bagaimana cara kerja radar cuaca?",
    "Apa itu El Nino?",
    "Jelaskan tentang La Nina",
    "Apa perbedaan cuaca dan iklim?",
    "Bagaimana BMKG memprediksi cuaca?",
    
    # === PERTANYAAN LOKASI SPESIFIK ===
    "Cuaca di Monas",
    "Cuaca di Bundaran HI",
    "Cuaca di TMII",
    "Cuaca di Ancol",
    "Cuaca di tempat wisata Jakarta",
    "Cuaca di Bandara Soekarno-Hatta",
    "Cuaca di Pelabuhan Tanjung Priok",
]

def test_question(question, question_num):
    """Test satu pertanyaan dan return hasil"""
    try:
        print(f"\n{'='*60}")
        print(f"TEST #{question_num}: {question}")
        print(f"{'='*60}")
        
        # Kirim request ke chatbot
        payload = {
            "message": question,
            "user_id": TEST_USER_ID,
            "location": None
        }
        
        start_time = time.time()
        response = requests.post(f"{BASE_URL}/chat", json=payload, timeout=30)
        end_time = time.time()
        
        if response.status_code == 200:
            data = response.json()
            response_text = data.get('response', '')
            status = data.get('status', 'unknown')
            
            print(f"Status: {status}")
            print(f"Response time: {end_time - start_time:.2f}s")
            print(f"Response length: {len(response_text)} characters")
            print(f"Response preview: {response_text[:200]}...")
            
            # Analisis kualitas response
            quality_score = analyze_response_quality(question, response_text)
            print(f"Quality score: {quality_score}/10")
            
            return {
                'question': question,
                'status': status,
                'response_time': end_time - start_time,
                'response_length': len(response_text),
                'response_text': response_text,
                'quality_score': quality_score,
                'success': True
            }
        else:
            print(f"HTTP Error: {response.status_code}")
            print(f"Response: {response.text}")
            return {
                'question': question,
                'status': 'error',
                'response_time': end_time - start_time,
                'response_length': 0,
                'response_text': '',
                'quality_score': 0,
                'success': False,
                'error': f"HTTP {response.status_code}"
            }
            
    except requests.exceptions.Timeout:
        print(f"Timeout setelah 30 detik")
        return {
            'question': question,
            'status': 'timeout',
            'response_time': 30,
            'response_length': 0,
            'response_text': '',
            'quality_score': 0,
            'success': False,
            'error': 'Timeout'
        }
    except Exception as e:
        print(f"Error: {str(e)}")
        return {
            'question': question,
            'status': 'error',
            'response_time': 0,
            'response_length': 0,
            'response_text': '',
            'quality_score': 0,
            'success': False,
            'error': str(e)
        }

def analyze_response_quality(question, response):
    """Analisis kualitas response berdasarkan pertanyaan"""
    if not response or len(response.strip()) < 10:
        return 1  # Response terlalu pendek
    
    # Check untuk response error/generic
    error_indicators = [
        "maaf", "error", "kesalahan", "gagal", "tidak dapat",
        "sorry", "failed", "unable", "cannot"
    ]
    
    response_lower = response.lower()
    if any(indicator in response_lower for indicator in error_indicators):
        return 2  # Response mengandung error
    
    # Check untuk response kosong atau tidak relevan
    if len(response.strip()) < 20:
        return 3  # Response terlalu pendek
    
    # Check untuk pertanyaan cuaca
    if any(word in question.lower() for word in ["cuaca", "hujan", "suhu", "prakiraan"]):
        if any(word in response_lower for word in ["cuaca", "hujan", "suhu", "derajat", "°c"]):
            return 8  # Response relevan untuk cuaca
        else:
            return 4  # Response tidak relevan untuk cuaca
    
    # Check untuk pertanyaan gempa
    if any(word in question.lower() for word in ["gempa", "seismik", "magnitudo"]):
        if any(word in response_lower for word in ["gempa", "magnitudo", "kedalaman", "lokasi"]):
            return 8  # Response relevan untuk gempa
        else:
            return 4  # Response tidak relevan untuk gempa
    
    # Check untuk pertanyaan BMKG
    if any(word in question.lower() for word in ["bmkg", "meteorologi", "seismologi"]):
        if any(word in response_lower for word in ["bmkg", "meteorologi", "seismologi", "cuaca", "gempa"]):
            return 7  # Response relevan untuk BMKG
        else:
            return 4  # Response tidak relevan untuk BMKG
    
    # Default score untuk pertanyaan umum
    return 6

def main():
    """Main function untuk menjalankan semua test"""
    print("BMKG AI Chatbot - Comprehensive Question Testing")
    print(f"Test started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Testing against: {BASE_URL}")
    print(f"Total questions to test: {len(TEST_QUESTIONS)}")
    
    # Check if server is running
    try:
        health_response = requests.get(f"{BASE_URL}/health", timeout=5)
        if health_response.status_code != 200:
            print("Server tidak sehat, keluar...")
            return
    except:
        print("Server tidak berjalan, keluar...")
        return
    
    print("Server is running, starting tests...")
    
    results = []
    failed_questions = []
    
    for i, question in enumerate(TEST_QUESTIONS, 1):
        result = test_question(question, i)
        results.append(result)
        
        if not result['success'] or result['quality_score'] < 5:
            failed_questions.append(result)
        
        # Delay antar request untuk menghindari rate limiting
        time.sleep(1)
    
    # Summary
    print(f"\n{'='*80}")
    print("TEST SUMMARY")
    print(f"{'='*80}")
    
    total_tests = len(results)
    successful_tests = len([r for r in results if r['success']])
    high_quality_tests = len([r for r in results if r['quality_score'] >= 7])
    
    print(f"Total tests: {total_tests}")
    print(f"Successful tests: {successful_tests} ({successful_tests/total_tests*100:.1f}%)")
    print(f"High quality responses: {high_quality_tests} ({high_quality_tests/total_tests*100:.1f}%)")
    print(f"Failed/Low quality: {len(failed_questions)} ({len(failed_questions)/total_tests*100:.1f}%)")
    
    if failed_questions:
        print(f"\nQUESTIONS THAT FAILED OR HAD LOW QUALITY RESPONSES:")
        print(f"{'='*80}")
        for i, result in enumerate(failed_questions, 1):
            print(f"{i}. {result['question']}")
            print(f"   Status: {result['status']}")
            print(f"   Quality: {result['quality_score']}/10")
            if 'error' in result:
                print(f"   Error: {result['error']}")
            print()
    
    # Save detailed results
    with open('test_results.json', 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    
    print(f"Detailed results saved to: test_results.json")
    print(f"Test completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

if __name__ == "__main__":
    main()
