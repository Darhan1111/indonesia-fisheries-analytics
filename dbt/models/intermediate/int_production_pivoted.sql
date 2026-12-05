-- Grain: 1 baris = year x province x commodity x subsector
-- Long (baris volume & nilai terpisah) -> wide (volume_ton, value_idr, price_idr_per_kg), lalu diperkaya seed.

with prod as (
    select * from {{ ref('stg_bps__production') }}
),

prov as (
    select * from {{ ref('province_mapping') }}
),

com as (
    select * from {{ ref('commodity_mapping') }}
),

pivoted as (
    select
        year,
        province_raw,
        commodity_raw,
        subsector,
        -- NULL (bukan 0) kalau salah satu measure tidak tersedia, supaya harga/kg tidak jadi 0 palsu
        sum(if(measure = 'volume', value, null)) as volume_ton,
        sum(if(measure = 'nilai',  value, null)) as value_idr,
        logical_or(is_preliminary)               as is_preliminary
    from prod
    group by 1, 2, 3, 4
)

select
    p.year,
    prov.province_clean                                        as province,
    prov.province_parent,
    prov.island_group,
    prov.latitude,
    prov.longitude,
    com.commodity_clean                                        as commodity,
    com.commodity_group,
    com.commodity_name_en,
    p.subsector,
    p.volume_ton,
    p.value_idr,
    {{ safe_price_per_kg('p.value_idr', 'p.volume_ton') }}     as price_idr_per_kg,
    p.is_preliminary
from pivoted as p
left join prov on p.province_raw = prov.province_raw
left join com  on p.commodity_raw = com.commodity_raw
