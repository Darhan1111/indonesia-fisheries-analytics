-- Singular test: grain staging BPS harus unik.
-- Gagal (mengembalikan baris) kalau ada kombinasi yang dobel, mis. komoditas tertulis 2x di header BPS.
select
    year, province_raw, commodity_raw, subsector, measure,
    count(*) as n_rows
from {{ ref('stg_bps__production') }}
group by 1, 2, 3, 4, 5
having count(*) > 1
