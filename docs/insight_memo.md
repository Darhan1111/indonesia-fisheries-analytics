# Insight Memo: Peluang Budidaya Perikanan Indonesia

**Untuk:** calon investor / pelaku usaha perikanan & pemerintah daerah · **Data:** BPS 2020–2023, FAO 2000–2024, Global Fishing Watch 2020–2024 · **Dashboard:** [Looker Studio](https://datastudio.google.com/reporting/b9c8ba87-8aa7-46fd-a05f-1c70f4272068)

## Konteks
Nilai produksi perikanan tangkap laut + budidaya Indonesia mencapai **Rp 411,7 triliun (22,7 juta ton) pada 2023**. Memo ini menjawab satu pertanyaan: *di mana dan pada komoditas apa peluang pertumbuhan terbesar?*

## 3 Temuan

**1. Budidaya adalah mesin pertumbuhan, sekaligus penghasil komoditas termahal.**
Sejak 2000, produksi budidaya Indonesia tumbuh **12,2% per tahun** (tercepat ke-2 dari 12 negara ASEAN + China + India, setelah Kamboja), sedangkan tangkap hanya **2,7% per tahun**. Tiga komoditas dengan harga per kg tertinggi pada 2023 semuanya hasil budidaya: **kerapu Rp 112 rb/kg, udang Rp 67 rb/kg, kakap Rp 63 rb/kg**. Sebagai pembanding, rumput laut hanya Rp 2,9 rb/kg (39x lebih murah).
*Artinya:* pertumbuhan ke depan ada di budidaya, dan nilai tambah terbesar ada pada komoditas bernilai tinggi, bukan sekadar volume.
![CAGR](../images/insight_5.png)

**2. Indonesia Timur: porsi budidaya masih kecil, tetapi tumbuh paling cepat.**
Budidaya menyumbang **±70% nilai perikanan di Bali & Nusa Tenggara dan 68% di Jawa**, tetapi hanya **12% di Maluku dan 8% di Papua**. Di sisi lain, nilai budidaya naik di **27 dari 33 provinsi** (2020–2023), dan **Maluku tumbuh paling cepat: +35% per tahun**.
*Artinya:* Indonesia Timur masih bergantung pada tangkapan laut, sehingga ruang pengembangan budidayanya paling besar, dan momentumnya sudah terlihat.
![Per pulau](../images/insight_4.png)

**3. Nilai produksi terkonsentrasi di sedikit provinsi.**
**5 dari 38 provinsi** (Jawa Barat, Sulawesi Selatan, Jawa Timur, Sumatera Utara, NTB) menyumbang **36%** nilai produksi 2023, dan 10 provinsi teratas ±**56%**.
*Artinya:* program pendukung (pakan, benih, cold storage) yang difokuskan ke 5 provinsi ini langsung menjangkau lebih dari sepertiga ekonomi perikanan nasional.
![Pareto](../images/insight_1.png)

## Rekomendasi

| Aksi | Bukti | Estimasi dampak | Effort |
|---|---|---|---|
| Pelaku usaha baru budidaya: prioritaskan **kerapu, udang, atau kakap** dibanding komoditas bernilai rendah | Harga Rp 63–112 rb/kg vs rumput laut Rp 2,9 rb/kg (Temuan 1) | Nilai per ton panen 22–39x lebih tinggi (harga rata-rata BPS 2023) | Tinggi: modal & keahlian lebih besar |
| Investor/pemda: jadikan **Maluku & Sulawesi** lokasi ekspansi budidaya | Maluku +35%/th, porsi budidaya baru 12% (Temuan 2) | Ruang tumbuh besar dari basis kecil; perlu studi kelayakan per lokasi | Sedang–Tinggi: infrastruktur & logistik |
| Pemasok input (pakan, benih, cold storage): mulai dari **5 provinsi teratas** | 36% nilai nasional di 5 provinsi (Temuan 3) | Jangkauan >1/3 pasar dengan cakupan wilayah terbatas | Rendah–Sedang |

## Keterbatasan
- Data BPS tahunan & level provinsi; nilai **nominal** (belum disesuaikan inflasi); data 2020 masih angka sementara; "tangkap" hanya tangkap laut.
- Satuan BPS berbeda antar tahun (ton/kg, ribu rupiah/rupiah), sudah dinormalisasi di pipeline dbt. Pemekaran Papua 2022 bisa memengaruhi kelengkapan data Papua.
- FAO dalam ton berat hidup dan **termasuk rumput laut**. Langkah lanjut: cek porsi rumput laut dalam volume budidaya Indonesia, karena volume besar belum tentu bernilai besar.
- Global Fishing Watch berbasis AIS: wilayah memakai kotak perkiraan (bukan batas ZEE) dan banyak kapal kecil tidak memakai AIS. Karena itu dipakai hanya sebagai konteks (kapal berbendera Indonesia = 27% jam penangkapan terdeteksi di kawasan pada 2023), bukan dasar rekomendasi.
