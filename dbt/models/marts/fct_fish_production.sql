-- Grain: 1 baris = year x province x commodity x subsector
-- Fakta utama untuk dashboard Indonesia: volume (ton), nilai (Rp), harga per kg.
-- Block 14: + kolom siap-BI (label subsektor, koordinat peta, volume/nilai "berpasangan" untuk harga tertimbang)
-- supaya Looker Studio tidak perlu blend tabel atau rumus CASE yang rumit.

select
    {{ dbt_utils.generate_surrogate_key(['year', 'province', 'commodity', 'subsector']) }} as production_id,
    year,
    province,
    province_parent,
    island_group,
    latitude,
    longitude,
    concat(cast(latitude as string), ',', cast(longitude as string))   as lat_long,
    commodity,
    commodity_group,
    subsector,
    case subsector
        when 'tangkap_laut' then 'Tangkap laut'
        when 'budidaya'     then 'Budidaya'
    end                                                                 as subsector_label,
    volume_ton,
    value_idr,
    price_idr_per_kg,
    -- Hanya terisi kalau volume DAN nilai sama-sama ada -> pembilang & penyebut harga sebanding
    if(volume_ton is not null and value_idr is not null, volume_ton, null) as volume_ton_priced,
    if(volume_ton is not null and value_idr is not null, value_idr,  null) as value_idr_priced,
    is_preliminary
from {{ ref('int_production_pivoted') }}
