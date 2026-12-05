-- Grain: 1 baris = year x province x commodity x subsector
-- Fakta utama untuk dashboard Indonesia: volume (ton), nilai (Rp), harga per kg.

select
    {{ dbt_utils.generate_surrogate_key(['year', 'province', 'commodity', 'subsector']) }} as production_id,
    year,
    province,
    province_parent,
    island_group,
    commodity,
    commodity_group,
    subsector,
    volume_ton,
    value_idr,
    price_idr_per_kg,
    is_preliminary
from {{ ref('int_production_pivoted') }}
