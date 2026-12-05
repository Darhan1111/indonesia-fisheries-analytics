select
    cast(un_code as int64)  as country_code,
    iso3_code,
    name_en                 as country_name
from {{ source('fish_raw', 'fao_country') }}
