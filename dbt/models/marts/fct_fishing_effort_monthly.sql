-- Grain: 1 baris = bulan x flag x geartype
-- Fakta aktivitas penangkapan ikan (jam) di kotak perairan Indonesia, sumber Global Fishing Watch.

with effort as (
    select * from {{ ref('stg_gfw__fishing_effort') }}
)

select
    {{ dbt_utils.generate_surrogate_key(['month_start', 'flag', 'geartype']) }} as effort_id,
    month_start,
    year,
    month,
    flag,
    flag = 'IDN'                                                as is_indonesian_flag,
    geartype,
    sum(fishing_hours)                                          as fishing_hours,
    sum(ais_hours)                                              as ais_hours,
    count(distinct if(fishing_hours > 0, concat(cast(lat as string), ',', cast(lon as string)), null))
                                                                as n_fishing_cells,
    year >= 2024                                                as is_provisional
from effort
group by month_start, year, month, flag, geartype
