-- Staging BPS: gabung tangkap laut + budidaya, normalisasi satuan.
-- Grain: 1 baris = year x province_raw x commodity_raw x subsector x measure
-- Satuan output: volume -> ton, nilai -> rupiah (SATU-SATUNYA tempat konversi satuan).

with tangkap as (
    select year, province, commodity, subsector, measure, unit, value, is_preliminary, _source_file, _loaded_at
    from {{ source('fish_raw', 'bps_tangkap_laut') }}
),

budidaya as (
    select year, province, commodity, subsector, measure, unit, value, is_preliminary, _source_file, _loaded_at
    from {{ source('fish_raw', 'bps_budidaya') }}
),

unioned as (
    select * from tangkap
    union all
    select * from budidaya
)

select
    cast(year as int64)                         as year,
    upper(trim(province))                       as province_raw,
    trim(commodity)                             as commodity_raw,
    subsector,
    lower(trim(measure))                        as measure,          -- volume / nilai

    -- Normalisasi: 2020-2022 pakai ton & ribu rupiah, 2023 pakai kg & rupiah
    case unit
        when 'ton'         then value
        when 'kg'          then value / 1000
        when 'rupiah'      then value
        when 'ribu_rupiah' then value * 1000
    end                                         as value,
    case lower(trim(measure))
        when 'volume' then 'ton'
        when 'nilai'  then 'rupiah'
    end                                         as unit,

    value                                       as value_original,
    unit                                        as unit_original,
    coalesce(is_preliminary, false)             as is_preliminary,
    _source_file,
    _loaded_at
from unioned
-- NULL = "data tidak tersedia" (tanda '...' di BPS) -> dibuang.
-- 0 ("tidak ada/nol", tanda '-') tetap disimpan.
where value is not null
