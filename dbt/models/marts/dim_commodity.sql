-- Grain: 1 baris = 1 komoditas
select
    commodity_clean     as commodity,
    commodity_group,
    commodity_name_en
from {{ ref('commodity_mapping') }}
