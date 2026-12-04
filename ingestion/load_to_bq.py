"""Block 4 - Ingest BPS (xlsx) & FAO (csv) ke BigQuery dataset fish_raw.

Prinsip:
- Wide -> long/tidy: 1 baris = tahun x provinsi x komoditas x measure (volume/nilai).
- Raw tetap "jujur" ke sumber: angka disimpan apa adanya + kolom `unit`.
  Normalisasi satuan (kg -> ton, ribu rupiah -> rupiah) dilakukan di dbt staging.
- Kolom audit: _source_file, _loaded_at.
- delete_table lalu load -> tabel dibuat ulang -> umur expire sandbox 60 hari ikut reset.
- Idempotent: dijalankan berkali-kali hasilnya sama.

Pakai:
    python ingestion/load_to_bq.py --dry-run   # parse + validasi saja, TIDAK upload
    python ingestion/load_to_bq.py             # parse + upload ke BigQuery
"""
import argparse
import re
from pathlib import Path

import pandas as pd

PROJECT = "darhan-portfolio"
DATASET = "fish_raw"
BPS_DIR = Path("data/raw/bps")
FAO_DIR = Path("data/raw/fao")

# Baris di kolom Provinsi yang BUKAN provinsi
NON_PROVINCE = {"INDONESIA", "KETERANGAN", "ANGKA TETAP", "-", "NAN", ""}
# Kolom total di tabel tangkap laut (= jumlah semua komoditas) -> dibuang supaya tidak double counting
TOTAL_COMMODITY = "Tangkap Di Laut"


# ---------------------------------------------------------------- BPS ----
def parse_header(col: str) -> dict:
    """'Nilai Produksi Perikanan Budidaya - Komoditas Patin (ribu rupiah) (Ribu Rp)'
    -> {'measure': 'nilai', 'commodity': 'Patin', 'unit': 'ribu_rupiah'}"""
    low = col.lower()
    measure = "nilai" if low.startswith("nilai") else "volume"
    m = re.search(r"Komoditas\s+(.+?)\s*\(", col)
    if not m:
        raise ValueError(f"Nama komoditas tidak ketemu di header: {col!r}")
    commodity = m.group(1).strip().title()          # 'udang' -> 'Udang'
    # Satuan dibaca dari isi teks (bukan posisi), karena header BPS ada typo,
    # mis. Nila "(ton) (Km)" atau nilai Ikan Lainnya 2023 "(kg) ... (Rp)".
    if measure == "volume":
        unit = "kg" if "(kg)" in low else "ton"
    else:
        unit = "ribu_rupiah" if "ribu" in low else "rupiah"
    return {"measure": measure, "commodity": commodity, "unit": unit}


def clean_value(s: pd.Series) -> pd.DataFrame:
    """Aturan dari Keterangan Data BPS:
    '...' = data tidak tersedia -> NULL
    '–' / '-' = tidak ada atau nol -> 0
    '(*)' = angka sementara -> dibuang tandanya, ditandai is_preliminary
    """
    s = s.astype("string").str.strip()
    is_prelim = s.str.contains(r"\(\*\)", regex=True, na=False)
    s = s.str.replace(r"\s*\(\*\)", "", regex=True)
    s = s.replace({"...": pd.NA, "…": pd.NA, "–": "0", "-": "0", "—": "0"})
    value = pd.to_numeric(s, errors="coerce").astype("Float64")   # tipe konsisten tiap run -> FLOAT64 di BigQuery
    return pd.DataFrame({"value": value, "is_preliminary": is_prelim})


def parse_bps(path: Path, subsector: str) -> pd.DataFrame:
    year = int(re.search(r"(\d{4})", path.stem).group(1))
    raw = pd.read_excel(path, header=0, dtype=str)
    raw = raw.rename(columns={raw.columns[0]: "province"})
    raw["province"] = raw["province"].astype("string").str.strip()
    raw = raw[~raw["province"].fillna("").str.upper().isin(NON_PROVINCE)]

    frames = []
    for col in raw.columns[1:]:
        meta = parse_header(col)
        # Budidaya: volume ditulis 'Ikan Lainnya', nilai ditulis 'Lainnya' -> samakan
        if subsector == "budidaya" and meta["commodity"] == "Lainnya":
            meta["commodity"] = "Ikan Lainnya"
        vals = clean_value(raw[col])
        frames.append(pd.DataFrame({
            "year": year,
            "province": raw["province"].values,
            "commodity": meta["commodity"],
            "measure": meta["measure"],
            "unit": meta["unit"],
            "value": vals["value"].values,
            "is_preliminary": vals["is_preliminary"].values,
        }))
    long = pd.concat(frames, ignore_index=True)

    # Validasi tangkap laut: jumlah komoditas harus = kolom total, lalu kolom total dibuang
    if subsector == "tangkap_laut":
        is_total = long["commodity"] == TOTAL_COMMODITY
        tot = long[is_total].groupby(["province", "measure"])["value"].sum()
        parts = long[~is_total].groupby(["province", "measure"])["value"].sum()
        diff = ((parts - tot).abs() / tot.where(tot != 0)).fillna(0)
        n_bad = int((diff > 0.01).sum())
        print(f"   cek total {path.name}: {n_bad} provinsi x measure selisih > 1%")
        long = long[~is_total]

    long["subsector"] = subsector
    long["_source_file"] = path.name
    return long


def load_bps() -> tuple[pd.DataFrame, pd.DataFrame]:
    tangkap = pd.concat(parse_bps(p, "tangkap_laut") for p in sorted(BPS_DIR.glob("tangkap_*.xlsx")))
    budidaya = pd.concat(parse_bps(p, "budidaya") for p in sorted(BPS_DIR.glob("budidaya_*.xlsx")))
    return tangkap.reset_index(drop=True), budidaya.reset_index(drop=True)


# ---------------------------------------------------------------- FAO ----
def safe_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Nama kolom BigQuery: huruf kecil, hanya a-z0-9_, tidak boleh diawali angka.
    'COUNTRY.UN_CODE' -> 'country_un_code', '3A_Code' -> 'x_3a_code'"""
    new = []
    for c in df.columns:
        c = re.sub(r"[^0-9a-zA-Z_]", "_", str(c)).strip("_").lower()
        new.append(f"x_{c}" if c[:1].isdigit() else c)
    df.columns = new
    return df


def load_fao() -> dict[str, pd.DataFrame]:
    prod = safe_columns(pd.read_csv(FAO_DIR / "fao_production_asean.csv"))
    tables = {"fao_production": prod}
    for name in ["fao_species", "fao_production_source", "fao_country"]:
        df = pd.read_csv(FAO_DIR / f"{name}.csv", dtype=str, encoding="utf-8-sig")
        tables[name] = safe_columns(df)
    for name, df in tables.items():
        df["_source_file"] = f"{name}.csv" if name != "fao_production" else "fao_production_asean.csv"
    return tables


# ---------------------------------------------------------- BigQuery ----
def upload(df: pd.DataFrame, table: str, client) -> None:
    from google.cloud import bigquery

    table_id = f"{PROJECT}.{DATASET}.{table}"
    client.delete_table(table_id, not_found_ok=True)   # reset umur expire sandbox
    df = df.copy()
    df["_loaded_at"] = pd.Timestamp.now(tz="UTC")
    job = client.load_table_from_dataframe(
        df, table_id, job_config=bigquery.LoadJobConfig(write_disposition="WRITE_TRUNCATE")
    )
    job.result()
    print(f"   ✔ {table_id}: {len(df):,} rows")


def summarize(name: str, df: pd.DataFrame) -> None:
    print(f"\n== {name}: {len(df):,} baris")
    if "year" in df.columns:
        s = df.groupby("year").agg(
            n=("value", "size"),
            n_prov=("province", "nunique"),
            n_null=("value", lambda v: int(v.isna().sum())),
            n_prelim=("is_preliminary", "sum"),
        )
        print(s.to_string())
        print("   komoditas:", sorted(df["commodity"].unique()))
        units = df.groupby(["year", "measure"])["unit"].agg(lambda u: ",".join(sorted(set(u)))).unstack()
        print("   satuan per tahun:\n" + units.to_string())


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true", help="parse & validasi saja, tanpa upload")
    args = ap.parse_args()

    print("1) Parse BPS ...")
    tangkap, budidaya = load_bps()
    summarize("bps_tangkap_laut", tangkap)
    summarize("bps_budidaya", budidaya)

    print("\n2) Baca FAO ...")
    fao = load_fao()
    for name, df in fao.items():
        print(f"   {name}: {len(df):,} baris, kolom = {list(df.columns)}")

    tables = {"bps_tangkap_laut": tangkap, "bps_budidaya": budidaya, **fao}

    if args.dry_run:
        print("\nDRY RUN: tidak ada yang di-upload. Jalankan tanpa --dry-run untuk load ke BigQuery.")
        return

    from google.cloud import bigquery

    print(f"\n3) Upload ke {PROJECT}.{DATASET} ...")
    client = bigquery.Client(project=PROJECT)
    for name, df in tables.items():
        upload(df, name, client)
    print("\nSelesai ✅")


if __name__ == "__main__":
    main()
