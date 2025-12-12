#!/usr/bin/env python3
"""
Test typo integration dengan city default handler
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_typo_integration():
    """Test typo integration dengan city default handler"""
    print("🚀 Testing Typo Integration dengan City Default Handler...")
    
    try:
        from core.city_default_handler import CityDefaultHandler
        
        # Initialize handler
        handler = CityDefaultHandler()
        print(f"✅ City handler initialized")
        
        # Test typo cases
        test_cases = [
            "cuaca jakrta",  # Jakarta typo
            "cuaca surabaya",  # Surabaya typo
            "cuaca bandung",  # Bandung typo
            "cuaca bogor",  # Bogor typo
            "cuaca medan",  # Medan typo
            "cuaca yogyakarta",  # Yogyakarta typo
            "cuaca jogja",  # Jogja typo
            "cuaca solo",  # Solo typo
            "cuaca surakarta",  # Surakarta typo
            "cuaca makassar",  # Makassar typo
            "cuaca palembang",  # Palembang typo
            "cuaca denpasar",  # Denpasar typo
            "cuaca balikpapan",  # Balikpapan typo
            "cuaca samarinda",  # Samarinda typo
            "cuaca banjarmasin",  # Banjarmasin typo
            "cuaca pontianak",  # Pontianak typo
            "cuaca manado",  # Manado typo
            "cuaca jayapura",  # Jayapura typo
            "cuaca ambon",  # Ambon typo
            "cuaca mataram",  # Mataram typo
            "cuaca kupang",  # Kupang typo
            "cuaca pekanbaru",  # Pekanbaru typo
            "cuaca padang",  # Padang typo
            "cuaca palangkaraya",  # Palangkaraya typo
            "cuaca tanjung pinang",  # Tanjung Pinang typo
            "cuaca batam",  # Batam typo
            "cuaca bandar lampung",  # Bandar Lampung typo
            "cuaca serang",  # Serang typo
            "cuaca cilegon",  # Cilegon typo
            "cuaca sukabumi",  # Sukabumi typo
            "cuaca cirebon",  # Cirebon typo
            "cuaca tasikmalaya",  # Tasikmalaya typo
            "cuaca magelang",  # Magelang typo
            "cuaca salatiga",  # Salatiga typo
            "cuaca pekalongan",  # Pekalongan typo
            "cuaca tegal",  # Tegal typo
            "cuaca malang",  # Malang typo
            "cuaca probolinggo",  # Probolinggo typo
            "cuaca pasuruan",  # Pasuruan typo
            "cuaca mojokerto",  # Mojokerto typo
            "cuaca madiun",  # Madiun typo
            "cuaca batu",  # Batu typo
            "cuaca blitar",  # Blitar typo
            "cuaca kediri",  # Kediri typo
            "cuaca jember",  # Jember typo
            "cuaca banyuwangi",  # Banyuwangi typo
            "cuaca gresik",  # Gresik typo
            "cuaca sidoarjo",  # Sidoarjo typo
            "cuaca lamongan",  # Lamongan typo
            "cuaca purwokerto",  # Purwokerto typo
            "cuaca banyumas",  # Banyumas typo
            "cuaca garut",  # Garut typo
            "cuaca cianjur",  # Cianjur typo
            "cuaca subang",  # Subang typo
            "cuaca karawang",  # Karawang typo
            "cuaca purwakarta",  # Purwakarta typo
            "cuaca indramayu",  # Indramayu typo
            "cuaca majalengka",  # Majalengka typo
            "cuaca sumedang",  # Sumedang typo
            "cuaca kuningan",  # Kuningan typo
            "cuaca brebes",  # Brebes typo
            "cuaca pemalang",  # Pemalang typo
            "cuaca kendal",  # Kendal typo
            "cuaca demak",  # Demak typo
            "cuaca grobogan",  # Grobogan typo
            "cuaca blora",  # Blora typo
            "cuaca rembang",  # Rembang typo
            "cuaca pati",  # Pati typo
            "cuaca kudus",  # Kudus typo
            "cuaca jepara",  # Jepara typo
            "cuaca wonosobo",  # Wonosobo typo
            "cuaca temanggung",  # Temanggung typo
            "cuaca banjarnegara",  # Banjarnegara typo
            "cuaca purbalingga",  # Purbalingga typo
            "cuaca cilacap",  # Cilacap typo
            "cuaca bengkulu",  # Bengkulu typo
            "cuaca jambi",  # Jambi typo
            "cuaca pangkal pinang",  # Pangkal Pinang typo
            "cuaca tanjung balai karimun",  # Tanjung Balai Karimun typo
            "cuaca dumai",  # Dumai typo
            "cuaca binjai",  # Binjai typo
            "cuaca pematangsiantar",  # Pematangsiantar typo
            "cuaca sibolga",  # Sibolga typo
            "cuaca padangsidempuan",  # Padangsidempuan typo
            "cuaca lubuklinggau",  # Lubuklinggau typo
            "cuaca prabumulih",  # Prabumulih typo
            "cuaca metro",  # Metro typo
            "cuaca bandar jaya",  # Bandar Jaya typo
            "cuaca curup",  # Curup typo
            "cuaca bengkulu utara",  # Bengkulu Utara typo
            "cuaca bengkulu selatan",  # Bengkulu Selatan typo
            "cuaca bengkulu tengah",  # Bengkulu Tengah typo
            "cuaca muko muko",  # Muko Muko typo
            "cuaca kaur",  # Kaur typo
            "cuaca seluma",  # Seluma typo
            "cuaca lebong",  # Lebong typo
            "cuaca kepahiang"  # Kepahiang typo
        ]
        
        print(f"\n🧪 Testing {len(test_cases)} typo cases:")
        
        success_count = 0
        for i, test_case in enumerate(test_cases, 1):
            result = handler.process_city_query(test_case)
            if result:
                print(f"✅ {i:2d}. '{test_case}' → '{result['city']}' ({result['code']}) - {result['confidence']:.2f}")
                success_count += 1
            else:
                print(f"❌ {i:2d}. '{test_case}' → No match")
        
        print(f"\n📊 Results: {success_count}/{len(test_cases)} successful ({success_count/len(test_cases)*100:.1f}%)")
        print(f"🎉 Typo Integration Test completed!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_typo_integration()
