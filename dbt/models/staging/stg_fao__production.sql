-- Staging FAO Global Production.
-- Grain: country x species x area x production_source_detail x year
-- Hanya measure Q_tlw (ton berat hidup); Q_no_1 (jumlah ekor) dibuang.

select
    cast(country_un_code as int64)                  as country_code,
    species_alpha_3_code                            as species_code,
    cast(area_code as int64)                        as area_code,
    lower(production_source_det_code)               as production_source_detail,  -- capture/freshwater/marine/brackishwater
    case production_source_det_code
        when 'CAPTURE' then 'capture'
        else 'aquaculture'
    end                                             as production_source,
    cast(period as int64)                           as year,
    cast(value as float64)                          as quantity_tonnes,
    status                                          as status_code,
    _source_file,
    _loaded_at
from {{ source('fish_raw', 'fao_production') }}
where measure = 'Q_tlw'
