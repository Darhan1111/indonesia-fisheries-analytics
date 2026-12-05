-- Jam menangkap ikan tidak mungkin lebih besar dari total jam kapal terlihat (toleransi 0,1 jam pembulatan).
-- Query mengembalikan baris yang SALAH -> test lulus kalau hasilnya 0 baris.
select effort_id, fishing_hours, ais_hours
from {{ ref('fct_fishing_effort_monthly') }}
where fishing_hours > ais_hours + 0.1
