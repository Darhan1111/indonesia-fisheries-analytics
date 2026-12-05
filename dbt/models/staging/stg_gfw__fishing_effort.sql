-- Staging GFW: potong tabel global ke periode & kotak perairan Indonesia.
-- Grain: bulan x sel grid 0,1 derajat x flag x geartype
-- Filter `date` WAJIB ada supaya BigQuery hanya membaca partisi yang perlu (hemat kuota).

select
    date                                    as month_start,
    year,
    month,
    cell_ll_lat                             as lat,
    cell_ll_lon                             as lon,
    coalesce(flag, 'UNKNOWN')               as flag,        -- ISO3, mis. IDN
    coalesce(geartype, 'unknown')           as geartype,
    hours                                   as ais_hours,   -- jam kapal terlihat di sel (semua aktivitas)
    fishing_hours,                                          -- jam yang dideteksi model GFW sebagai menangkap ikan
    mmsi_present
from {{ source('gfw', 'fleet_monthly_10_v3') }}
where date between '{{ var("gfw_start_date") }}' and '{{ var("gfw_end_date") }}'
  and cell_ll_lat >= {{ var("gfw_lat_min") }} and cell_ll_lat < {{ var("gfw_lat_max") }}
  and cell_ll_lon >= {{ var("gfw_lon_min") }} and cell_ll_lon < {{ var("gfw_lon_max") }}
