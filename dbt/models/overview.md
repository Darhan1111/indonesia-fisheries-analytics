{% docs __overview__ %}
# 🐟 Indonesia Fisheries Analytics

Pipeline data perikanan Indonesia: **BPS (Excel) + FAO FishStat (CSV) → Python ingestion → BigQuery → dbt → Looker Studio**.

**Pertanyaan bisnis:** provinsi & komoditas mana yang paling bernilai, dan bagaimana posisi Indonesia di ASEAN?

## Layer
| Layer | Isi | Materialization |
|---|---|---|
| `fish_raw` (source) | Data mentah hasil `ingestion/load_to_bq.py` | table (Python) |
| seeds | `province_mapping`, `commodity_mapping` | table |
| staging | Pembersihan & **normalisasi satuan** (ton, rupiah) | view |
| intermediate | Pivot volume/nilai, harga per kg, agregasi FAO | view |
| marts | `fct_fish_production`, `dim_province`, `dim_commodity`, `fct_country_production` | table |

## Aturan data penting
- Satuan BPS berubah di 2023 (kg & rupiah vs ton & ribu rupiah) → dinormalisasi **hanya** di `stg_bps__production`.
- `...` (tidak tersedia) = NULL, `–` (tidak ada/nol) = 0. NULL ≠ 0.
- Data 2020 = angka sementara (`is_preliminary`).
- Pemekaran Papua 2022 → pakai `province_parent` untuk deret waktu.
- FAO hanya satuan ton (`Q_tlw`); data "jumlah ekor" dibuang.
{% enddocs %}
