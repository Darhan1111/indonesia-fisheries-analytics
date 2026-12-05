-- Grain: 1 baris = country x year x production_source (capture / aquaculture)
-- Agregasi FAO dari level spesies x area ke level negara.

with prod as (
    select * from {{ ref('stg_fao__production') }}
),

country as (
    select * from {{ ref('stg_fao__country') }}
)

select
    prod.country_code,
    country.country_name,
    country.iso3_code,
    prod.year,
    prod.production_source,
    sum(prod.quantity_tonnes)               as quantity_tonnes,
    count(distinct prod.species_code)       as n_species
from prod
left join country using (country_code)
group by 1, 2, 3, 4, 5
