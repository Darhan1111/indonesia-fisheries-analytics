-- Grain: 1 baris = 1 provinsi (38 provinsi setelah pemekaran Papua 2022)
select
    province_clean                                  as province,
    province_parent,
    island_group,
    latitude,
    longitude,
    -- Lat & long digabung jadi "lat,long" -> di Looker Studio set tipe field = Latitude, Longitude
    concat(cast(latitude as string), ',', cast(longitude as string)) as lat_long,
    province_clean != province_parent               as is_new_province
from {{ ref('province_mapping') }}
