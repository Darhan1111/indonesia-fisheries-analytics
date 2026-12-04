# Data Sources

## 1. BPS (Badan Pusat Statistik)

Diunduh dari bps.go.id → Tabel Statistik → Perikanan, tanggal **2026-12-04**, format xlsx (1 sheet, `Sheet1`).

| File                                        | Tabel BPS                                                                                                                           | Tahun | Satuan volume | Satuan nilai | Jumlah provinsi | Penanda kosong | Catatan                                                         |
| ------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------- | ----- | ------------- | ------------ | --------------- | -------------- | --------------------------------------------------------------- |
| `tangkap_laut_provinsi_komoditas_2020.xlsx` | Volume Produksi dan Nilai Produksi Perikanan Tangkap di Laut Menurut Provinsi dan Komoditas Utama**1** (versi lama)                 | 2020  | ton           | ribu rupiah  | 34              | `–`            | **Semua angka diberi akhiran ` (*)`**; tanpa footer             |
| `tangkap_laut_provinsi_komoditas_2021.xlsx` | Volume Produksi dan Nilai Produksi Perikanan Tangkap di Laut Menurut Provinsi dan Komoditas Utama**1** (versi lama)                 | 2021  | ton           | ribu rupiah  | 34              | `–`            | Footer "Keterangan: Angka Tetap"                                |
| `tangkap_laut_provinsi_komoditas_2022.xlsx` | idem (versi lama)                                                                                                                   | 2022  | ton           | ribu rupiah  | 38              | `–`            | Footer "Keterangan: -"                                          |
| `tangkap_laut_provinsi_komoditas_2023.xlsx` | Volume Produksi dan Nilai Produksi Perikanan Tangkap di Laut Menurut Provinsi dan Komoditas Utama (versi baru, "Interoperabilitas") | 2023  | **kg**        | **rupiah**   | 38              | `-`            | Tanpa footer                                                    |
| `budidaya_provinsi_komoditas_2020.xlsx`     | Volume Produksi dan Nilai Produksi Perikanan Budidaya Menurut Provinsi dan Komoditas Utama**1** (versi lama)                        | 2020  | ton           | ribu rupiah  | 34              | `–`, `...`     | Semua angka berakhiran ` (*)`; ada Gurame (total nasional `–`)  |
| `budidaya_provinsi_komoditas_2021.xlsx`     | Volume Produksi dan Nilai Produksi Perikanan Budidaya Menurut Provinsi dan Komoditas Utama**1** (versi lama)                        | 2021  | ton           | ribu rupiah  | 34              | `–`, `...`     | Ada komoditas **Gurame** (semua `...`), tidak ada di tahun lain |
| `budidaya_provinsi_komoditas_2022.xlsx`     | idem (versi lama)                                                                                                                   | 2022  | ton           | ribu rupiah  | 38              | `–`            |                                                                 |
| `budidaya_provinsi_komoditas_2023.xlsx`     | Volume Produksi dan Nilai Produksi Perikanan Budidaya Menurut Provinsi dan Komoditas Utama (versi baru)                             | 2023  | kg            | rupiah       | 38              | `-`            | Urutan kolom Udang & Ikan Lainnya tertukar                      |

URL tabel (pilih tahun lewat dropdown di halaman tabel):

- Tangkap laut 2020–2022 (Utama1): https://www.bps.go.id/id/statistics-table/3/ZEdwWFFXUmFSSFJoVXpobGJURTJUek5WVTBwVFVUMDkjMyMwMDAw/volume-produksi-dan-nilai-produksi-perikanan-tangkap-di-laut-menurut-provinsi-dan-komoditas-utama1.html
- Tangkap laut 2023 (versi baru): https://www.bps.go.id/id/statistics-table/3/TjJkWFl6SnFUakppTVVSbFZGVnhNWFZxVWtWcWR6MDkjMyMwMDAw/volume-produksi-dan-nilai-produksi-perikanan-tangkap-di-laut-menurut-provinsi-dan-komoditas-utama.html
- Budidaya 2020–2022 (Utama1): https://www.bps.go.id/id/statistics-table/3/TkdGeFN5OUJVVmxVTjBSclZrbFROalUzVW5KQmR6MDkjMyMwMDAw/volume-produksi-dan-nilai-produksi-perikanan-budidaya-menurut-provinsi-dan-komoditas-utama1.html
- Budidaya 2023 (versi baru): https://www.bps.go.id/id/statistics-table/3/YUVSTWJDOUlaRFpXYWsxcmVUY3hkMWxpY0hoVFVUMDkjMyMwMDAw/volume-produksi-dan-nilai-produksi-perikanan-budidaya-menurut-provinsi-dan-komoditas-utama.html

### Struktur file

- Header **1 baris** (baris 0). Kolom 0 = `Provinsi`, sisanya berpasangan: `Produksi ... - Komoditas <X> (<satuan>)` lalu `Nilai Produksi ... - Komoditas <X> (<satuan>)`.
- Komoditas tangkap laut: Cakalang, Tongkol, Tuna, Udang, Lainnya, + kolom **"Tangkap di Laut" = TOTAL** semua komoditas.
- Komoditas budidaya: (Gurame 2020–2021 saja), Patin, Lele, Nila, Ikan Mas, Kakap, Bandeng, Rumput Laut, Kerapu, Udang, Ikan Lainnya. Tidak ada kolom total.
- Baris **"Indonesia"** = total nasional, di bawah daftar provinsi.

## 2. Data quality notes (bahan README)

| #   | Masalah                                                                                                                                                                              | Dampak                                                                                                        | Penanganan (Block 4 / dbt)                                                                                                |
| --- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------- |
| 1   | **Satuan berubah 2023**: ton & ribu rupiah (2021–2022) → kg & rupiah (2023–2024)                                                                                                     | Volume 2023 terlihat 1.000× lebih besar                                                                       | Normalisasi di ingest/staging: volume → ton, nilai → rupiah. Parser membaca satuan dari teks header, bukan hardcode tahun |
| 2   | Kolom "Komoditas Tangkap di Laut" = total                                                                                                                                            | Double counting kalau ikut dijumlah                                                                           | Buang kolom total; simpan hanya untuk validasi (sum komoditas = total)                                                    |
| 3   | Baris "Indonesia" = total nasional                                                                                                                                                   | Double counting                                                                                               | Buang saat ingest                                                                                                         |
| 4   | Penanda kosong beda-beda, dan **artinya beda** (Keterangan Data BPS): `...` = data tidak tersedia; `–` = tidak ada atau nol; `-` (tabel versi baru 2023) diasumsikan sama dengan `–` | Gagal konversi angka; kalau semua dijadikan NULL, provinsi yang memang produksinya nol jadi "tidak diketahui" | `...` → NULL; `–` dan `-` → 0                                                                                             |
| 4b  | Data 2020: setiap angka diberi akhiran catatan kaki ` (*)` (mis. `38348 (*)`). Arti (\*) menurut Keterangan Data BPS: **angka sementara**                                            | Seluruh kolom terbaca teks, gagal jadi angka                                                                  | Hapus ` (*)` dengan regex sebelum konversi; simpan flag `is_preliminary = true` untuk data 2020                           |
| 5   | Pemekaran Papua: 34 provinsi (2020–2021) → 38 (2022+)                                                                                                                                | Deret waktu Papua tidak sebanding                                                                             | Seed `province_mapping` → `province_parent`                                                                               |
| 6   | Urutan kolom budidaya 2023 berbeda (Udang ↔ Ikan Lainnya)                                                                                                                            | Salah komoditas kalau parsing pakai posisi                                                                    | Parsing berdasarkan **nama komoditas di header**                                                                          |
| 7   | Komoditas Gurame hanya ada 2020–2021 (hampir/seluruhnya kosong)                                                                                                                      | Komoditas tidak konsisten antar tahun                                                                         | Dibuang / dibiarkan NULL, dicatat                                                                                         |
| 8   | Typo header: Nila "(ton) (Km)", nilai Ikan Lainnya 2023 "(kg) ... (Rp)", "Interoprabilitas"                                                                                          | Regex satuan bisa salah tangkap                                                                               | Ambil satuan dari kurung **terakhir** header                                                                              |
| 9   | Baris footer "Keterangan" + "Angka Tetap" / "-" (2021–2022; 2020 tanpa footer)                                                                                                       | Terbaca sebagai provinsi                                                                                      | Buang baris non-provinsi                                                                                                  |
| 10  | Sumber berganti tabel: 2020–2022 dari tabel versi lama ("Utama1"), 2023 dari versi baru ("Interoperabilitas")                                                                        | Definisi bisa sedikit berbeda                                                                                 | Dicatat sebagai keterbatasan                                                                                              |
| 11  | Data 2024 di BPS identik dengan 2023 (dicek dengan file hash, 2026-12-04)                                                                                                            | Kalau dipakai, tren 2023→2024 palsu (0%)                                                                      | Tahun 2024 **tidak dipakai**; rentang analisis **2020–2023**                                                              |

### Cek kewajaran (harga per kg)

- Cakalang Aceh 2021: 23.399 ton, Rp 649,6 miliar → ±Rp 27.800/kg
- Cakalang Aceh 2023: 51.068 ton, Rp 1,19 triliun → ±Rp 23.400/kg
  → Setelah normalisasi satuan, harga per kg konsisten antar tahun. ✅

## 3. FAO FishStat

- Sumber: FAO Global Production, rilis GlobalProduction_2026.1.0 (30 Maret 2026)
- URL: https://www.fao.org/fishery/static/Data/GlobalProduction_2026.1.0.zip
- Tanggal download: 2026-12-04
- Script: ingestion/filter_fao.py (baca per chunk 200 ribu baris, hemat RAM)
- Filter: 12 negara (ASEAN-10 + China + India), tahun 2000-2024
- Hasil: 1.159.616 -> 44.106 baris (fao_production_asean.csv, 1,69 MB)
- Code list: fao_species.csv (590 spesies yang dipakai), fao_production_source.csv, fao_country.csv
- ZIP & folder extract tidak di-commit (53,8 MB); unduh ulang dari URL di atas

### Data quality notes (FAO)

| #   | Masalah                                                                                             | Penanganan                                         |
| --- | --------------------------------------------------------------------------------------------------- | -------------------------------------------------- |
| F1  | MEASURE campur: Q_tlw = ton (43.842 baris), Q_no_1 = jumlah ekor (264 baris)                        | Filter MEASURE = 'Q_tlw' di staging dbt            |
| F2  | Budidaya dipecah 3 sumber: FRESHWATER, MARINE, BRACKISHWATER                                        | Kelompokkan jadi 'aquaculture' vs 'capture' di dbt |
| F3  | Jumlah baris per negara tidak mencerminkan volume (detail pelaporan spesies beda-beda antar negara) | Bandingkan pakai SUM(VALUE), bukan COUNT           |
