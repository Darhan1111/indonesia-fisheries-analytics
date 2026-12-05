-- Singular test: harga rata-rata nasional per subsektor x tahun harus masuk akal (Rp 1.000 - 200.000 per kg).
-- Kalau normalisasi satuan salah (mis. kg tidak dibagi 1000), harga akan meleset ribuan kali lipat dan test gagal.
with totals as (
    select
        year,
        subsector,
        sum(if(measure = 'nilai',  value, 0)) as value_idr,
        sum(if(measure = 'volume', value, 0)) as volume_ton
    from {{ ref('stg_bps__production') }}
    group by 1, 2
)
select *, safe_divide(value_idr, volume_ton * 1000) as price_idr_per_kg
from totals
where safe_divide(value_idr, volume_ton * 1000) not between 1000 and 200000
