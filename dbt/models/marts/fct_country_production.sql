-- Grain: 1 baris = country x year x production_source (capture / aquaculture)
-- Fakta benchmark ASEAN + China + India dari FAO, 2000-2024, dalam ton.

select
    {{ dbt_utils.generate_surrogate_key(['country_code', 'year', 'production_source']) }} as country_production_id,
    country_code,
    country_name,
    iso3_code,
    year,
    production_source,
    quantity_tonnes,
    n_species,
    country_name = 'Indonesia'      as is_indonesia
from {{ ref('int_country_production_yearly') }}
