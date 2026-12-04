"""Block 3 - Filter FAO Global Production ke negara ASEAN + benchmark (China, India).

Input : data/raw/fao/extract/  (hasil extract ZIP FAO, TIDAK di-commit)
Output: data/raw/fao/fao_production_asean.csv          (data produksi terfilter)
        data/raw/fao/fao_species.csv                    (code list spesies, hanya yang dipakai)
        data/raw/fao/fao_production_source.csv          (code list sumber produksi)
        data/raw/fao/fao_country.csv                    (code list negara, 12 negara)

Hemat RAM: hanya kolom yang dibutuhkan yang dibaca, dibaca per potongan (chunk).
"""
from pathlib import Path

import pandas as pd

EXTRACT = Path("data/raw/fao/extract")
OUT_DIR = Path("data/raw/fao")
MIN_YEAR = 2000

# Kode negara UN M49 (dipakai FAO di kolom COUNTRY.UN_CODE)
COUNTRIES = {
    360: "Indonesia", 458: "Malaysia", 608: "Philippines", 764: "Thailand",
    704: "Viet Nam", 104: "Myanmar", 116: "Cambodia", 418: "Lao PDR",
    702: "Singapore", 96: "Brunei Darussalam", 156: "China", 356: "India",
}


def find_file(keyword: str) -> Path:
    """Cari 1 file CSV di folder extract yang namanya mengandung keyword (tidak peduli huruf besar/kecil)."""
    hits = [p for p in EXTRACT.rglob("*.csv") if keyword.lower() in p.name.lower()]
    if not hits:
        raise FileNotFoundError(f"Tidak ada CSV berisi '{keyword}' di {EXTRACT}")
    return sorted(hits, key=lambda p: len(p.name))[0]  # ambil nama terpendek = paling umum


def find_col(columns, *keywords) -> str:
    """Cari nama kolom yang mengandung semua keyword."""
    for c in columns:
        if all(k.lower() in c.lower() for k in keywords):
            return c
    raise KeyError(f"Kolom dengan kata {keywords} tidak ditemukan. Kolom yang ada: {list(columns)}")


def main() -> None:
    data_file = find_file("quantity")
    header = pd.read_csv(data_file, nrows=0, encoding="utf-8-sig").columns
    print("File data :", data_file.name)
    print("Kolom     :", list(header))

    col_country = find_col(header, "country")
    col_year = find_col(header, "period")
    col_value = find_col(header, "value")

    chunks, total = [], 0
    for chunk in pd.read_csv(data_file, chunksize=200_000, encoding="utf-8-sig", low_memory=False):
        total += len(chunk)
        country = pd.to_numeric(chunk[col_country], errors="coerce")
        year = pd.to_numeric(chunk[col_year], errors="coerce")
        chunks.append(chunk[country.isin(COUNTRIES.keys()) & (year >= MIN_YEAR)])
    out = pd.concat(chunks, ignore_index=True)

    out_file = OUT_DIR / "fao_production_asean.csv"
    out.to_csv(out_file, index=False)
    print(f"Produksi  : {total:,} baris -> {len(out):,} baris -> {out_file}")

    # Cek cepat: jumlah baris per negara
    summary = out.groupby(pd.to_numeric(out[col_country]).map(COUNTRIES))[col_value].count()
    print("\nBaris per negara:\n", summary.sort_values(ascending=False).to_string())
    years = pd.to_numeric(out[col_year])
    print(f"\nRentang tahun: {years.min()} - {years.max()}")

    # ---- Code lists ----
    col_species = find_col(header, "species")
    species = pd.read_csv(find_file("species"), encoding="utf-8-sig", low_memory=False)
    sp_key = find_col(species.columns, "3")  # kolom kode 3 huruf, mis. "3A_Code" / "3Alpha_Code"
    species = species[species[sp_key].isin(out[col_species].unique())]
    species.to_csv(OUT_DIR / "fao_species.csv", index=False)
    print(f"Spesies   : {len(species):,} baris (hanya yang muncul di data)")

    source = pd.read_csv(find_file("source"), encoding="utf-8-sig")
    source.to_csv(OUT_DIR / "fao_production_source.csv", index=False)
    print(f"Source    : {len(source):,} baris")

    country = pd.read_csv(find_file("country"), encoding="utf-8-sig", low_memory=False)
    un_key = find_col(country.columns, "un")
    country = country[pd.to_numeric(country[un_key], errors="coerce").isin(COUNTRIES.keys())]
    country.to_csv(OUT_DIR / "fao_country.csv", index=False)
    print(f"Negara    : {len(country):,} baris")


if __name__ == "__main__":
    main()
