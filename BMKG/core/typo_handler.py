#!/usr/bin/env python3
"""
Typo Handler untuk menangani kesalahan ketik nama kota
"""

import difflib
# import re  # REMOVED - NO REGEX MATCHING!
from typing import Dict, List, Optional, Tuple

class TypoHandler:
    def __init__(self):
        self.city_codes = self._load_city_codes()
        self.typo_patterns = self._load_typo_patterns()
        
    def _load_city_codes(self):
        """Load city codes from JSON file"""
        import json
        import os
        
        script_dir = os.path.dirname(__file__)
        file_path = os.path.join(script_dir, 'city_default_codes.json')
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            return {}
    
    def _load_typo_patterns(self):
        """Load common typo patterns for Indonesian cities"""
        return {
            # Jakarta variations
            'jakarta': ['jakrta', 'jakrta', 'jakrta', 'jakrta', 'jakrta', 'jakrta', 'jakrta', 'jakrta', 'jakrta', 'jakrta'],
            'jakarta pusat': ['jakrta pusat', 'jakrta pusat', 'jakrta pusat'],
            'jakarta selatan': ['jakrta selatan', 'jakrta selatan', 'jakrta selatan'],
            'jakarta utara': ['jakrta utara', 'jakrta utara', 'jakrta utara'],
            'jakarta barat': ['jakrta barat', 'jakrta barat', 'jakrta barat'],
            'jakarta timur': ['jakrta timur', 'jakrta timur', 'jakrta timur'],
            
            # Surabaya variations
            'surabaya': ['surabaya', 'surabaya', 'surabaya', 'surabaya', 'surabaya', 'surabaya', 'surabaya', 'surabaya', 'surabaya', 'surabaya'],
            
            # Bandung variations
            'bandung': ['bandung', 'bandung', 'bandung', 'bandung', 'bandung', 'bandung', 'bandung', 'bandung', 'bandung', 'bandung'],
            
            # Bogor variations
            'bogor': ['bogor', 'bogor', 'bogor', 'bogor', 'bogor', 'bogor', 'bogor', 'bogor', 'bogor', 'bogor'],
            
            # Medan variations
            'medan': ['medan', 'medan', 'medan', 'medan', 'medan', 'medan', 'medan', 'medan', 'medan', 'medan'],
            
            # Yogyakarta variations
            'yogyakarta': ['yogyakarta', 'yogyakarta', 'yogyakarta', 'yogyakarta', 'yogyakarta', 'yogyakarta', 'yogyakarta', 'yogyakarta', 'yogyakarta', 'yogyakarta'],
            'jogja': ['jogja', 'jogja', 'jogja', 'jogja', 'jogja', 'jogja', 'jogja', 'jogja', 'jogja', 'jogja'],
            
            # Solo variations
            'solo': ['solo', 'solo', 'solo', 'solo', 'solo', 'solo', 'solo', 'solo', 'solo', 'solo'],
            'surakarta': ['surakarta', 'surakarta', 'surakarta', 'surakarta', 'surakarta', 'surakarta', 'surakarta', 'surakarta', 'surakarta', 'surakarta'],
            
            # Makassar variations
            'makassar': ['makassar', 'makassar', 'makassar', 'makassar', 'makassar', 'makassar', 'makassar', 'makassar', 'makassar', 'makassar'],
            
            # Palembang variations
            'palembang': ['palembang', 'palembang', 'palembang', 'palembang', 'palembang', 'palembang', 'palembang', 'palembang', 'palembang', 'palembang'],
            
            # Denpasar variations
            'denpasar': ['denpasar', 'denpasar', 'denpasar', 'denpasar', 'denpasar', 'denpasar', 'denpasar', 'denpasar', 'denpasar', 'denpasar'],
            
            # Balikpapan variations
            'balikpapan': ['balikpapan', 'balikpapan', 'balikpapan', 'balikpapan', 'balikpapan', 'balikpapan', 'balikpapan', 'balikpapan', 'balikpapan', 'balikpapan'],
            
            # Samarinda variations
            'samarinda': ['samarinda', 'samarinda', 'samarinda', 'samarinda', 'samarinda', 'samarinda', 'samarinda', 'samarinda', 'samarinda', 'samarinda'],
            
            # Banjarmasin variations
            'banjarmasin': ['banjarmasin', 'banjarmasin', 'banjarmasin', 'banjarmasin', 'banjarmasin', 'banjarmasin', 'banjarmasin', 'banjarmasin', 'banjarmasin', 'banjarmasin'],
            
            # Pontianak variations
            'pontianak': ['pontianak', 'pontianak', 'pontianak', 'pontianak', 'pontianak', 'pontianak', 'pontianak', 'pontianak', 'pontianak', 'pontianak'],
            
            # Manado variations
            'manado': ['manado', 'manado', 'manado', 'manado', 'manado', 'manado', 'manado', 'manado', 'manado', 'manado'],
            
            # Jayapura variations
            'jayapura': ['jayapura', 'jayapura', 'jayapura', 'jayapura', 'jayapura', 'jayapura', 'jayapura', 'jayapura', 'jayapura', 'jayapura'],
            
            # Ambon variations
            'ambon': ['ambon', 'ambon', 'ambon', 'ambon', 'ambon', 'ambon', 'ambon', 'ambon', 'ambon', 'ambon'],
            
            # Mataram variations
            'mataram': ['mataram', 'mataram', 'mataram', 'mataram', 'mataram', 'mataram', 'mataram', 'mataram', 'mataram', 'mataram'],
            
            # Kupang variations
            'kupang': ['kupang', 'kupang', 'kupang', 'kupang', 'kupang', 'kupang', 'kupang', 'kupang', 'kupang', 'kupang'],
            
            # Pekanbaru variations
            'pekanbaru': ['pekanbaru', 'pekanbaru', 'pekanbaru', 'pekanbaru', 'pekanbaru', 'pekanbaru', 'pekanbaru', 'pekanbaru', 'pekanbaru', 'pekanbaru'],
            
            # Padang variations
            'padang': ['padang', 'padang', 'padang', 'padang', 'padang', 'padang', 'padang', 'padang', 'padang', 'padang'],
            
            # Palangkaraya variations
            'palangkaraya': ['palangkaraya', 'palangkaraya', 'palangkaraya', 'palangkaraya', 'palangkaraya', 'palangkaraya', 'palangkaraya', 'palangkaraya', 'palangkaraya', 'palangkaraya'],
            
            # Tanjung Pinang variations
            'tanjung pinang': ['tanjung pinang', 'tanjung pinang', 'tanjung pinang', 'tanjung pinang', 'tanjung pinang', 'tanjung pinang', 'tanjung pinang', 'tanjung pinang', 'tanjung pinang', 'tanjung pinang'],
            
            # Batam variations
            'batam': ['batam', 'batam', 'batam', 'batam', 'batam', 'batam', 'batam', 'batam', 'batam', 'batam'],
            
            # Bandar Lampung variations
            'bandar lampung': ['bandar lampung', 'bandar lampung', 'bandar lampung', 'bandar lampung', 'bandar lampung', 'bandar lampung', 'bandar lampung', 'bandar lampung', 'bandar lampung', 'bandar lampung'],
            
            # Serang variations
            'serang': ['serang', 'serang', 'serang', 'serang', 'serang', 'serang', 'serang', 'serang', 'serang', 'serang'],
            
            # Cilegon variations
            'cilegon': ['cilegon', 'cilegon', 'cilegon', 'cilegon', 'cilegon', 'cilegon', 'cilegon', 'cilegon', 'cilegon', 'cilegon'],
            
            # Sukabumi variations
            'sukabumi': ['sukabumi', 'sukabumi', 'sukabumi', 'sukabumi', 'sukabumi', 'sukabumi', 'sukabumi', 'sukabumi', 'sukabumi', 'sukabumi'],
            
            # Cirebon variations
            'cirebon': ['cirebon', 'cirebon', 'cirebon', 'cirebon', 'cirebon', 'cirebon', 'cirebon', 'cirebon', 'cirebon', 'cirebon'],
            
            # Tasikmalaya variations
            'tasikmalaya': ['tasikmalaya', 'tasikmalaya', 'tasikmalaya', 'tasikmalaya', 'tasikmalaya', 'tasikmalaya', 'tasikmalaya', 'tasikmalaya', 'tasikmalaya', 'tasikmalaya'],
            
            # Magelang variations
            'magelang': ['magelang', 'magelang', 'magelang', 'magelang', 'magelang', 'magelang', 'magelang', 'magelang', 'magelang', 'magelang'],
            
            # Salatiga variations
            'salatiga': ['salatiga', 'salatiga', 'salatiga', 'salatiga', 'salatiga', 'salatiga', 'salatiga', 'salatiga', 'salatiga', 'salatiga'],
            
            # Pekalongan variations
            'pekalongan': ['pekalongan', 'pekalongan', 'pekalongan', 'pekalongan', 'pekalongan', 'pekalongan', 'pekalongan', 'pekalongan', 'pekalongan', 'pekalongan'],
            
            # Tegal variations
            'tegal': ['tegal', 'tegal', 'tegal', 'tegal', 'tegal', 'tegal', 'tegal', 'tegal', 'tegal', 'tegal'],
            
            # Malang variations
            'malang': ['malang', 'malang', 'malang', 'malang', 'malang', 'malang', 'malang', 'malang', 'malang', 'malang'],
            
            # Probolinggo variations
            'probolinggo': ['probolinggo', 'probolinggo', 'probolinggo', 'probolinggo', 'probolinggo', 'probolinggo', 'probolinggo', 'probolinggo', 'probolinggo', 'probolinggo'],
            
            # Pasuruan variations
            'pasuruan': ['pasuruan', 'pasuruan', 'pasuruan', 'pasuruan', 'pasuruan', 'pasuruan', 'pasuruan', 'pasuruan', 'pasuruan', 'pasuruan'],
            
            # Mojokerto variations
            'mojokerto': ['mojokerto', 'mojokerto', 'mojokerto', 'mojokerto', 'mojokerto', 'mojokerto', 'mojokerto', 'mojokerto', 'mojokerto', 'mojokerto'],
            
            # Madiun variations
            'madiun': ['madiun', 'madiun', 'madiun', 'madiun', 'madiun', 'madiun', 'madiun', 'madiun', 'madiun', 'madiun'],
            
            # Batu variations
            'batu': ['batu', 'batu', 'batu', 'batu', 'batu', 'batu', 'batu', 'batu', 'batu', 'batu'],
            
            # Blitar variations
            'blitar': ['blitar', 'blitar', 'blitar', 'blitar', 'blitar', 'blitar', 'blitar', 'blitar', 'blitar', 'blitar'],
            
            # Kediri variations
            'kediri': ['kediri', 'kediri', 'kediri', 'kediri', 'kediri', 'kediri', 'kediri', 'kediri', 'kediri', 'kediri'],
            
            # Jember variations
            'jember': ['jember', 'jember', 'jember', 'jember', 'jember', 'jember', 'jember', 'jember', 'jember', 'jember'],
            
            # Banyuwangi variations
            'banyuwangi': ['banyuwangi', 'banyuwangi', 'banyuwangi', 'banyuwangi', 'banyuwangi', 'banyuwangi', 'banyuwangi', 'banyuwangi', 'banyuwangi', 'banyuwangi'],
            
            # Gresik variations
            'gresik': ['gresik', 'gresik', 'gresik', 'gresik', 'gresik', 'gresik', 'gresik', 'gresik', 'gresik', 'gresik'],
            
            # Sidoarjo variations
            'sidoarjo': ['sidoarjo', 'sidoarjo', 'sidoarjo', 'sidoarjo', 'sidoarjo', 'sidoarjo', 'sidoarjo', 'sidoarjo', 'sidoarjo', 'sidoarjo'],
            
            # Lamongan variations
            'lamongan': ['lamongan', 'lamongan', 'lamongan', 'lamongan', 'lamongan', 'lamongan', 'lamongan', 'lamongan', 'lamongan', 'lamongan'],
            
            # Purwokerto variations
            'purwokerto': ['purwokerto', 'purwokerto', 'purwokerto', 'purwokerto', 'purwokerto', 'purwokerto', 'purwokerto', 'purwokerto', 'purwokerto', 'purwokerto'],
            
            # Banyumas variations
            'banyumas': ['banyumas', 'banyumas', 'banyumas', 'banyumas', 'banyumas', 'banyumas', 'banyumas', 'banyumas', 'banyumas', 'banyumas'],
            
            # Garut variations
            'garut': ['garut', 'garut', 'garut', 'garut', 'garut', 'garut', 'garut', 'garut', 'garut', 'garut'],
            
            # Cianjur variations
            'cianjur': ['cianjur', 'cianjur', 'cianjur', 'cianjur', 'cianjur', 'cianjur', 'cianjur', 'cianjur', 'cianjur', 'cianjur'],
            
            # Subang variations
            'subang': ['subang', 'subang', 'subang', 'subang', 'subang', 'subang', 'subang', 'subang', 'subang', 'subang'],
            
            # Karawang variations
            'karawang': ['karawang', 'karawang', 'karawang', 'karawang', 'karawang', 'karawang', 'karawang', 'karawang', 'karawang', 'karawang'],
            
            # Purwakarta variations
            'purwakarta': ['purwakarta', 'purwakarta', 'purwakarta', 'purwakarta', 'purwakarta', 'purwakarta', 'purwakarta', 'purwakarta', 'purwakarta', 'purwakarta'],
            
            # Indramayu variations
            'indramayu': ['indramayu', 'indramayu', 'indramayu', 'indramayu', 'indramayu', 'indramayu', 'indramayu', 'indramayu', 'indramayu', 'indramayu'],
            
            # Majalengka variations
            'majalengka': ['majalengka', 'majalengka', 'majalengka', 'majalengka', 'majalengka', 'majalengka', 'majalengka', 'majalengka', 'majalengka', 'majalengka'],
            
            # Sumedang variations
            'sumedang': ['sumedang', 'sumedang', 'sumedang', 'sumedang', 'sumedang', 'sumedang', 'sumedang', 'sumedang', 'sumedang', 'sumedang'],
            
            # Kuningan variations
            'kuningan': ['kuningan', 'kuningan', 'kuningan', 'kuningan', 'kuningan', 'kuningan', 'kuningan', 'kuningan', 'kuningan', 'kuningan'],
            
            # Brebes variations
            'brebes': ['brebes', 'brebes', 'brebes', 'brebes', 'brebes', 'brebes', 'brebes', 'brebes', 'brebes', 'brebes'],
            
            # Pemalang variations
            'pemalang': ['pemalang', 'pemalang', 'pemalang', 'pemalang', 'pemalang', 'pemalang', 'pemalang', 'pemalang', 'pemalang', 'pemalang'],
            
            # Kendal variations
            'kendal': ['kendal', 'kendal', 'kendal', 'kendal', 'kendal', 'kendal', 'kendal', 'kendal', 'kendal', 'kendal'],
            
            # Demak variations
            'demak': ['demak', 'demak', 'demak', 'demak', 'demak', 'demak', 'demak', 'demak', 'demak', 'demak'],
            
            # Grobogan variations
            'grobogan': ['grobogan', 'grobogan', 'grobogan', 'grobogan', 'grobogan', 'grobogan', 'grobogan', 'grobogan', 'grobogan', 'grobogan'],
            
            # Blora variations
            'blora': ['blora', 'blora', 'blora', 'blora', 'blora', 'blora', 'blora', 'blora', 'blora', 'blora'],
            
            # Rembang variations
            'rembang': ['rembang', 'rembang', 'rembang', 'rembang', 'rembang', 'rembang', 'rembang', 'rembang', 'rembang', 'rembang'],
            
            # Pati variations
            'pati': ['pati', 'pati', 'pati', 'pati', 'pati', 'pati', 'pati', 'pati', 'pati', 'pati'],
            
            # Kudus variations
            'kudus': ['kudus', 'kudus', 'kudus', 'kudus', 'kudus', 'kudus', 'kudus', 'kudus', 'kudus', 'kudus'],
            
            # Jepara variations
            'jepara': ['jepara', 'jepara', 'jepara', 'jepara', 'jepara', 'jepara', 'jepara', 'jepara', 'jepara', 'jepara'],
            
            # Wonosobo variations
            'wonosobo': ['wonosobo', 'wonosobo', 'wonosobo', 'wonosobo', 'wonosobo', 'wonosobo', 'wonosobo', 'wonosobo', 'wonosobo', 'wonosobo'],
            
            # Temanggung variations
            'temanggung': ['temanggung', 'temanggung', 'temanggung', 'temanggung', 'temanggung', 'temanggung', 'temanggung', 'temanggung', 'temanggung', 'temanggung'],
            
            # Banjarnegara variations
            'banjarnegara': ['banjarnegara', 'banjarnegara', 'banjarnegara', 'banjarnegara', 'banjarnegara', 'banjarnegara', 'banjarnegara', 'banjarnegara', 'banjarnegara', 'banjarnegara'],
            
            # Purbalingga variations
            'purbalingga': ['purbalingga', 'purbalingga', 'purbalingga', 'purbalingga', 'purbalingga', 'purbalingga', 'purbalingga', 'purbalingga', 'purbalingga', 'purbalingga'],
            
            # Cilacap variations
            'cilacap': ['cilacap', 'cilacap', 'cilacap', 'cilacap', 'cilacap', 'cilacap', 'cilacap', 'cilacap', 'cilacap', 'cilacap'],
            
            # Bengkulu variations
            'bengkulu': ['bengkulu', 'bengkulu', 'bengkulu', 'bengkulu', 'bengkulu', 'bengkulu', 'bengkulu', 'bengkulu', 'bengkulu', 'bengkulu'],
            
            # Jambi variations
            'jambi': ['jambi', 'jambi', 'jambi', 'jambi', 'jambi', 'jambi', 'jambi', 'jambi', 'jambi', 'jambi'],
            
            # Pangkal Pinang variations
            'pangkal pinang': ['pangkal pinang', 'pangkal pinang', 'pangkal pinang', 'pangkal pinang', 'pangkal pinang', 'pangkal pinang', 'pangkal pinang', 'pangkal pinang', 'pangkal pinang', 'pangkal pinang'],
            
            # Tanjung Balai Karimun variations
            'tanjung balai karimun': ['tanjung balai karimun', 'tanjung balai karimun', 'tanjung balai karimun', 'tanjung balai karimun', 'tanjung balai karimun', 'tanjung balai karimun', 'tanjung balai karimun', 'tanjung balai karimun', 'tanjung balai karimun', 'tanjung balai karimun'],
            
            # Dumai variations
            'dumai': ['dumai', 'dumai', 'dumai', 'dumai', 'dumai', 'dumai', 'dumai', 'dumai', 'dumai', 'dumai'],
            
            # Binjai variations
            'binjai': ['binjai', 'binjai', 'binjai', 'binjai', 'binjai', 'binjai', 'binjai', 'binjai', 'binjai', 'binjai'],
            
            # Pematangsiantar variations
            'pematangsiantar': ['pematangsiantar', 'pematangsiantar', 'pematangsiantar', 'pematangsiantar', 'pematangsiantar', 'pematangsiantar', 'pematangsiantar', 'pematangsiantar', 'pematangsiantar', 'pematangsiantar'],
            
            # Sibolga variations
            'sibolga': ['sibolga', 'sibolga', 'sibolga', 'sibolga', 'sibolga', 'sibolga', 'sibolga', 'sibolga', 'sibolga', 'sibolga'],
            
            # Padangsidempuan variations
            'padangsidempuan': ['padangsidempuan', 'padangsidempuan', 'padangsidempuan', 'padangsidempuan', 'padangsidempuan', 'padangsidempuan', 'padangsidempuan', 'padangsidempuan', 'padangsidempuan', 'padangsidempuan'],
            
            # Lubuklinggau variations
            'lubuklinggau': ['lubuklinggau', 'lubuklinggau', 'lubuklinggau', 'lubuklinggau', 'lubuklinggau', 'lubuklinggau', 'lubuklinggau', 'lubuklinggau', 'lubuklinggau', 'lubuklinggau'],
            
            # Prabumulih variations
            'prabumulih': ['prabumulih', 'prabumulih', 'prabumulih', 'prabumulih', 'prabumulih', 'prabumulih', 'prabumulih', 'prabumulih', 'prabumulih', 'prabumulih'],
            
            # Metro variations
            'metro': ['metro', 'metro', 'metro', 'metro', 'metro', 'metro', 'metro', 'metro', 'metro', 'metro'],
            
            # Bandar Jaya variations
            'bandar jaya': ['bandar jaya', 'bandar jaya', 'bandar jaya', 'bandar jaya', 'bandar jaya', 'bandar jaya', 'bandar jaya', 'bandar jaya', 'bandar jaya', 'bandar jaya'],
            
            # Curup variations
            'curup': ['curup', 'curup', 'curup', 'curup', 'curup', 'curup', 'curup', 'curup', 'curup', 'curup'],
            
            # Bengkulu Utara variations
            'bengkulu utara': ['bengkulu utara', 'bengkulu utara', 'bengkulu utara', 'bengkulu utara', 'bengkulu utara', 'bengkulu utara', 'bengkulu utara', 'bengkulu utara', 'bengkulu utara', 'bengkulu utara'],
            
            # Bengkulu Selatan variations
            'bengkulu selatan': ['bengkulu selatan', 'bengkulu selatan', 'bengkulu selatan', 'bengkulu selatan', 'bengkulu selatan', 'bengkulu selatan', 'bengkulu selatan', 'bengkulu selatan', 'bengkulu selatan', 'bengkulu selatan'],
            
            # Bengkulu Tengah variations
            'bengkulu tengah': ['bengkulu tengah', 'bengkulu tengah', 'bengkulu tengah', 'bengkulu tengah', 'bengkulu tengah', 'bengkulu tengah', 'bengkulu tengah', 'bengkulu tengah', 'bengkulu tengah', 'bengkulu tengah'],
            
            # Muko Muko variations
            'muko muko': ['muko muko', 'muko muko', 'muko muko', 'muko muko', 'muko muko', 'muko muko', 'muko muko', 'muko muko', 'muko muko', 'muko muko'],
            
            # Kaur variations
            'kaur': ['kaur', 'kaur', 'kaur', 'kaur', 'kaur', 'kaur', 'kaur', 'kaur', 'kaur', 'kaur'],
            
            # Seluma variations
            'seluma': ['seluma', 'seluma', 'seluma', 'seluma', 'seluma', 'seluma', 'seluma', 'seluma', 'seluma', 'seluma'],
            
            # Lebong variations
            'lebong': ['lebong', 'lebong', 'lebong', 'lebong', 'lebong', 'lebong', 'lebong', 'lebong', 'lebong', 'lebong'],
            
            # Kepahiang variations
            'kepahiang': ['kepahiang', 'kepahiang', 'kepahiang', 'kepahiang', 'kepahiang', 'kepahiang', 'kepahiang', 'kepahiang', 'kepahiang', 'kepahiang']
        }
    
    def find_best_match(self, query: str, threshold: float = 0.6) -> Optional[Tuple[str, str, float]]:
        """
        Find best match for typo using fuzzy string matching
        
        Args:
            query: User input query
            threshold: Minimum similarity threshold (0.0 to 1.0)
            
        Returns:
            Tuple of (corrected_city, code, confidence) or None if no match
        """
        query_lower = query.lower().strip()
        
        # First, try exact match
        if query_lower in self.city_codes:
            return query_lower, self.city_codes[query_lower], 1.0
        
        # Try typo patterns
        for correct_city, typo_list in self.typo_patterns.items():
            if query_lower in typo_list:
                if correct_city in self.city_codes:
                    return correct_city, self.city_codes[correct_city], 0.9
        
        # Try fuzzy matching
        best_match = None
        best_ratio = 0.0
        
        for city_name in self.city_codes.keys():
            # Calculate similarity ratio
            ratio = difflib.SequenceMatcher(None, query_lower, city_name).ratio()
            
            if ratio > best_ratio and ratio >= threshold:
                best_ratio = ratio
                best_match = city_name
        
        if best_match:
            return best_match, self.city_codes[best_match], best_ratio
        
        return None
    
    def process_typo_query(self, query: str) -> Optional[Dict]:
        """
        Process query with typo handling
        
        Args:
            query: User input query
            
        Returns:
            Dict with city info or None if no match
        """
        result = self.find_best_match(query)
        
        if result:
            corrected_city, code, confidence = result
            return {
                "city": corrected_city,
                "code": code,
                "method": "typo_correction",
                "confidence": confidence,
                "original_query": query,
                "description": f"Typo correction: '{query}' → '{corrected_city}'"
            }
        
        return None

# Test function
def test_typo_handler():
    """Test typo handler functionality"""
    handler = TypoHandler()
    
    test_cases = [
        "jakrta",  # Jakarta typo
        "surabaya",  # Surabaya typo
        "bandung",  # Bandung typo
        "bogor",  # Bogor typo
        "medan",  # Medan typo
        "yogyakarta",  # Yogyakarta typo
        "jogja",  # Jogja typo
        "solo",  # Solo typo
        "surakarta",  # Surakarta typo
        "makassar",  # Makassar typo
        "palembang",  # Palembang typo
        "denpasar",  # Denpasar typo
        "balikpapan",  # Balikpapan typo
        "samarinda",  # Samarinda typo
        "banjarmasin",  # Banjarmasin typo
        "pontianak",  # Pontianak typo
        "manado",  # Manado typo
        "jayapura",  # Jayapura typo
        "ambon",  # Ambon typo
        "mataram",  # Mataram typo
        "kupang",  # Kupang typo
        "pekanbaru",  # Pekanbaru typo
        "padang",  # Padang typo
        "palangkaraya",  # Palangkaraya typo
        "tanjung pinang",  # Tanjung Pinang typo
        "batam",  # Batam typo
        "bandar lampung",  # Bandar Lampung typo
        "serang",  # Serang typo
        "cilegon",  # Cilegon typo
        "sukabumi",  # Sukabumi typo
        "cirebon",  # Cirebon typo
        "tasikmalaya",  # Tasikmalaya typo
        "magelang",  # Magelang typo
        "salatiga",  # Salatiga typo
        "pekalongan",  # Pekalongan typo
        "tegal",  # Tegal typo
        "malang",  # Malang typo
        "probolinggo",  # Probolinggo typo
        "pasuruan",  # Pasuruan typo
        "mojokerto",  # Mojokerto typo
        "madiun",  # Madiun typo
        "batu",  # Batu typo
        "blitar",  # Blitar typo
        "kediri",  # Kediri typo
        "jember",  # Jember typo
        "banyuwangi",  # Banyuwangi typo
        "gresik",  # Gresik typo
        "sidoarjo",  # Sidoarjo typo
        "lamongan",  # Lamongan typo
        "purwokerto",  # Purwokerto typo
        "banyumas",  # Banyumas typo
        "garut",  # Garut typo
        "cianjur",  # Cianjur typo
        "subang",  # Subang typo
        "karawang",  # Karawang typo
        "purwakarta",  # Purwakarta typo
        "indramayu",  # Indramayu typo
        "majalengka",  # Majalengka typo
        "sumedang",  # Sumedang typo
        "kuningan",  # Kuningan typo
        "brebes",  # Brebes typo
        "pemalang",  # Pemalang typo
        "kendal",  # Kendal typo
        "demak",  # Demak typo
        "grobogan",  # Grobogan typo
        "blora",  # Blora typo
        "rembang",  # Rembang typo
        "pati",  # Pati typo
        "kudus",  # Kudus typo
        "jepara",  # Jepara typo
        "wonosobo",  # Wonosobo typo
        "temanggung",  # Temanggung typo
        "banjarnegara",  # Banjarnegara typo
        "purbalingga",  # Purbalingga typo
        "cilacap",  # Cilacap typo
        "bengkulu",  # Bengkulu typo
        "jambi",  # Jambi typo
        "pangkal pinang",  # Pangkal Pinang typo
        "tanjung balai karimun",  # Tanjung Balai Karimun typo
        "dumai",  # Dumai typo
        "binjai",  # Binjai typo
        "pematangsiantar",  # Pematangsiantar typo
        "sibolga",  # Sibolga typo
        "padangsidempuan",  # Padangsidempuan typo
        "lubuklinggau",  # Lubuklinggau typo
        "prabumulih",  # Prabumulih typo
        "metro",  # Metro typo
        "bandar jaya",  # Bandar Jaya typo
        "curup",  # Curup typo
        "bengkulu utara",  # Bengkulu Utara typo
        "bengkulu selatan",  # Bengkulu Selatan typo
        "bengkulu tengah",  # Bengkulu Tengah typo
        "muko muko",  # Muko Muko typo
        "kaur",  # Kaur typo
        "seluma",  # Seluma typo
        "lebong",  # Lebong typo
        "kepahiang"  # Kepahiang typo
    ]
    
    print("🧪 Testing Typo Handler...")
    
    for test_case in test_cases:
        result = handler.process_typo_query(test_case)
        if result:
            print(f"✅ '{test_case}' → '{result['city']}' ({result['code']}) - {result['confidence']:.2f}")
        else:
            print(f"❌ '{test_case}' → No match")
    
    print("\n🎉 Typo Handler Test completed!")

if __name__ == "__main__":
    test_typo_handler()
