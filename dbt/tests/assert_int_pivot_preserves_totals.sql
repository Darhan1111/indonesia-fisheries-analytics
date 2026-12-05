-- Singular test: pivot + join tidak boleh mengubah total.
-- Gagal kalau total volume/nilai per tahun x subsektor di intermediate beda dengan staging
-- (mis. join ke seed menggandakan baris karena ada nama dobel di seed).
with stg as (
    select
        year, subsector,
        sum(if(measure = 'volume', value, 0)) as volume_ton,
        sum(if(measure = 'nilai',  value, 0)) as value_idr
    from {{ ref('stg_bps__production') }}
    group by 1, 2
),

int_ as (
    select
        year, subsector,
        sum(coalesce(volume_ton, 0)) as volume_ton,
        sum(coalesce(value_idr, 0))  as value_idr
    from {{ ref('int_production_pivoted') }}
    group by 1, 2
)

select
    stg.year, stg.subsector,
    stg.volume_ton as stg_volume, int_.volume_ton as int_volume,
    stg.value_idr  as stg_value,  int_.value_idr  as int_value
from stg
full outer join int_ using (year, subsector)
where abs(coalesce(stg.volume_ton, 0) - coalesce(int_.volume_ton, 0)) > 0.01
   or abs(coalesce(stg.value_idr, 0)  - coalesce(int_.value_idr, 0))  > 1
