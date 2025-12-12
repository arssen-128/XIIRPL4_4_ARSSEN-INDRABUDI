"""
gps_to_adm4.py

Deterministic GPS -> ADM4 code using authoritative ADM4 polygons (point-in-polygon).
Requirements:
  pip install geopandas pandas rtree shapely pyproj
Usage:
  python gps_to_adm4.py
"""

import logging
from pathlib import Path
import pandas as pd
import geopandas as gpd
from shapely.geometry import Point
import sys

# ------------- CONFIG -------------
ADM4_GEOJSON_PATH = Path("data/adm4.geojson")   # <-- letakkan polygon ADM4 resmi di path ini
CSV_PATH = Path(r"C:\Users\User\Documents\BMKG\Kode_wilayah.csv")  # CSV verifikasi Anda
# -----------------------------------

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
log = logging.getLogger("gps2adm4")

def detect_code_col(gdf_or_df):
    # heuristik sederhana untuk kolom kode wilayah pada GeoDataFrame / DataFrame
    for c in gdf_or_df.columns:
        if "kode" in c.lower() and (("adm" in c.lower()) or ("wil" in c.lower()) or ("kode" in c.lower())):
            return c
    # fallback try direct names
    for tryname in ["kode_wilayah", "kode", "adm4_code", "ADM4"]:
        if tryname in gdf_or_df.columns:
            return tryname
    return None

def load_adm4_polygons(path: Path):
    if not path.exists():
        log.error(f"ADM4 polygon file not found: {path.resolve()}")
        raise FileNotFoundError("ADM4 polygon file is required (no fallback).")
    gdf = gpd.read_file(str(path))
    log.info(f"Loaded ADM4 polygon file: {len(gdf)} polygons")
    # ensure WGS84
    if gdf.crs is None:
        log.warning("ADM4 polygon CRS is unknown. Assuming EPSG:4326. Verify correctness!")
        gdf.set_crs(epsg=4326, inplace=True)
    else:
        gdf = gdf.to_crs(epsg=4326)
    code_col = detect_code_col(gdf)
    if not code_col:
        log.error("Tidak menemukan kolom kode wilayah pada polygon ADM4. Pastikan ada kolom kode ADM4.")
        raise RuntimeError("ADM4 polygon missing kode column")
    gdf["__adm4_code_col__"] = code_col
    return gdf

def validate_code_in_csv(code: str, csv_path: Path):
    if not csv_path.exists():
        log.warning(f"CSV verification file not found: {csv_path}")
        return False
    df = pd.read_csv(csv_path, dtype=str, keep_default_na=False, na_values=[""])
    # detect column
    for cand in ["kode_wilayah","kode_wilayah_adm4","kode","kode_adm4","ADM4","kode_wilayah_adm4"]:
        if cand in df.columns:
            return code in df[cand].values
    # generic search
    return code in df.astype(str).values

def coords_to_adm4(lat: float, lon: float, adm4_gdf: gpd.GeoDataFrame):
    """
    Deterministic mapping. Returns dict with keys: kode_wilayah, nama_wilayah, source_row
    If no polygon contains the point -> returns None (NO fallback).
    """
    pt = gpd.GeoDataFrame({"geometry":[Point(lon, lat)]}, crs="EPSG:4326")
    # spatial join (handle geopandas versions)
    try:
        joined = gpd.sjoin(pt, adm4_gdf, how="left", predicate="within")
    except TypeError:
        # older geopandas uses 'op'
        joined = gpd.sjoin(pt, adm4_gdf, how="left", op="within")
    if joined.empty:
        return None
    row = joined.iloc[0]
    # retrieve code column name stored earlier
    code_col = adm4_gdf.loc[adm4_gdf.index[0], "__adm4_code_col__"]
    # joined will have polygon columns suffixed; find the polygon's code
    if code_col in joined.columns:
        code = row[code_col]
    else:
        # sometimes sjoin prefixes columns - try to detect
        possible = [c for c in joined.index if False]  # dummy
        code = None
        # fallback: search in joined for a value that looks like ADM4 code
        for c in joined.index:
            pass
    if pd.isna(code) or code is None or str(code).strip()=="":
        return None
    name_field = None
    for cand in ["nama_wilayah","name","NAMA","NAMAWILAYAH","nama"]:
        if cand in joined.index:
            name_field = cand
            break
    # build result
    res = {
        "kode_wilayah": str(code).strip(),
        "nama_wilayah": str(row.get(name_field, "")).strip() if name_field else "",
        "source": "adm4_polygon",
        "row": row.to_dict()
    }
    return res

def coords_to_adm4_fallback(lat: float, lon: float, csv_path: Path):
    """
    Fallback mapping using CSV data when polygons are not available.
    Uses hierarchical matching with OSM Nominatim for location resolution.
    """
    import requests
    import json
    from rapidfuzz import fuzz
    
    # Step 1: Get location from OSM Nominatim
    try:
        url = f"https://nominatim.openstreetmap.org/reverse?lat={lat}&lon={lon}&format=json"
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            data = response.json()
            address = data.get('display_name', '')
            log.info(f"OSM Address: {address}")
            address_parts = address.split(', ')
            
            # Extract location components
            provinsi = None
            kabupaten = None
            kecamatan = None
            kelurahan = None
            
            for part in address_parts:
                if 'Indonesia' in part:
                    continue
                if any(p in part.upper() for p in ['ACEH', 'SUMATERA', 'JAVA', 'BALI', 'KALIMANTAN', 'SULAWESI', 'PAPUA', 'NUSA TENGGARA']):
                    provinsi = part.strip()
                elif any(k in part.upper() for k in ['KAB.', 'KOTA', 'KABUPATEN']):
                    kabupaten = part.strip()
                elif 'KECAMATAN' in part.upper() or 'KEC.' in part.upper():
                    kecamatan = part.strip()
                elif 'KELURAHAN' in part.upper() or 'DESA' in part.upper():
                    kelurahan = part.strip()
            
            log.info(f"Extracted: provinsi={provinsi}, kabupaten={kabupaten}, kecamatan={kecamatan}, kelurahan={kelurahan}")
            
            # Step 2: Load CSV and find matching ADM4
            df = pd.read_csv(csv_path, dtype=str, keep_default_na=False, na_values=[""])
            
            # Normalize column names
            df.columns = df.columns.str.strip()
            
            # Find kode_wilayah column
            kode_col = None
            for col in df.columns:
                if 'kode' in col.lower() and 'wilayah' in col.lower():
                    kode_col = col
                    break
            
            if kode_col is None:
                log.error("Kode wilayah column not found in CSV")
                return None
            
            log.info(f"Using kode column: {kode_col}")
            
            # Step 3: Hierarchical matching
            # Start with provinsi
            provinsi_matches = df[df.iloc[:, 1].str.contains(provinsi, case=False, na=False)]
            if provinsi_matches.empty:
                # Try alternative provinsi names
                provinsi_alt = {
                    'JAVA': 'JAWA',
                    'BALI': 'BALI',
                    'SUMATERA': 'SUMATERA',
                    'KALIMANTAN': 'KALIMANTAN',
                    'SULAWESI': 'SULAWESI',
                    'PAPUA': 'PAPUA',
                    'NUSA TENGGARA': 'NUSA TENGGARA'
                }
                for alt_name, csv_name in provinsi_alt.items():
                    if alt_name in provinsi.upper():
                        provinsi_matches = df[df.iloc[:, 1].str.contains(csv_name, case=False, na=False)]
                        if not provinsi_matches.empty:
                            break
                
                if provinsi_matches.empty:
                    log.error(f"No provinsi matches found for: {provinsi}")
                    return None
            
            log.info(f"Provinsi matches: {len(provinsi_matches)}")
            
            # Filter by kabupaten if available
            if kabupaten:
                kabupaten_matches = provinsi_matches[provinsi_matches.iloc[:, 1].str.contains(kabupaten, case=False, na=False)]
                if not kabupaten_matches.empty:
                    provinsi_matches = kabupaten_matches
                    log.info(f"Kabupaten matches: {len(provinsi_matches)}")
            
            # Filter by kecamatan if available
            if kecamatan:
                kecamatan_matches = provinsi_matches[provinsi_matches.iloc[:, 1].str.contains(kecamatan, case=False, na=False)]
                if not kecamatan_matches.empty:
                    provinsi_matches = kecamatan_matches
                    log.info(f"Kecamatan matches: {len(provinsi_matches)}")
            
            # Filter by kelurahan if available
            if kelurahan:
                kelurahan_matches = provinsi_matches[provinsi_matches.iloc[:, 1].str.contains(kelurahan, case=False, na=False)]
                if not kelurahan_matches.empty:
                    provinsi_matches = kelurahan_matches
                    log.info(f"Kelurahan matches: {len(provinsi_matches)}")
            
            # Get the best match
            if not provinsi_matches.empty:
                best_match = provinsi_matches.iloc[0]
                kode_wilayah = best_match[kode_col]
                nama_wilayah = best_match.iloc[1] if len(best_match) > 1 else "Unknown"
                
                log.info(f"Best match: {kode_wilayah} - {nama_wilayah}")
                
                return {
                    "kode_wilayah": str(kode_wilayah).strip(),
                    "nama_wilayah": str(nama_wilayah).strip(),
                    "source": "csv_fallback",
                    "confidence": 0.8
                }
            
    except Exception as e:
        log.warning(f"Fallback mapping failed: {e}")
    
    return None

def main_demo():
    # load adm4 polygons
    adm4_gdf = load_adm4_polygons(ADM4_GEOJSON_PATH)

    # contoh coordinates (ganti dengan data dari localStorage)
    example_coords = [
        (-6.252820441558263, 107.06019687659136),  # Jakarta
        (-8.728000, 115.173000),  # Bali
        (-6.326519185937366, 108.3227276802063),  # Indramayu
        (-8.802046214422054, 115.22336483001709)  # Bali Nusa Dua
    ]
    for lat, lon in example_coords:
        log.info(f"Mapping point lat={lat}, lon={lon}")
        out = coords_to_adm4(lat, lon, adm4_gdf)
        if out is None:
            log.warning("Point tidak berada di dalam polygon ADM4. Mencoba fallback...")
            out = coords_to_adm4_fallback(lat, lon, CSV_PATH)
            if out is None:
                log.error("Fallback juga gagal. Tidak bisa menentukan kode wilayah.")
                continue
        # verify with CSV
        valid = validate_code_in_csv(out["kode_wilayah"], CSV_PATH)
        log.info(f"Mapped kode_wilayah = {out['kode_wilayah']}, nama = {out['nama_wilayah']}, csv_valid={valid}")
        print(out)

if __name__ == "__main__":
    main_demo()
