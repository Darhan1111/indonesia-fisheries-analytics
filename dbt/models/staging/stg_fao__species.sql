-- Code list FAO punya kolom multi-bahasa; ambil versi Inggris saja.
select
    x_3a_code               as species_code,
    name_en                 as species_name,
    scientific_name,
    major_group,
    isscaap_group_en        as isscaap_group
from {{ source('fish_raw', 'fao_species') }}
