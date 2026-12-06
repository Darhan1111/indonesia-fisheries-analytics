# 🐟 Indonesia Fisheries Analytics: Automated Pipeline from Government Data to Insights

> Messy BPS Excel + FAO global statistics + Global Fishing Watch → Python ingestion → dbt on BigQuery → GitHub Actions (CI + weekly refresh) → Looker Studio.
> Question: **Which provinces and commodities create the most value in Indonesian fisheries, and how does Indonesia compare with its neighbours?**

**🔗 Live dashboard:** [Looker Studio](https://datastudio.google.com/reporting/b9c8ba87-8aa7-46fd-a05f-1c70f4272068) · **📄 Insight memo (ID):** [docs/insight_memo.md](docs/insight_memo.md) · **✅ CI:** ![CI](https://github.com/Darhan1111/indonesia-fisheries-analytics/actions/workflows/ci.yml/badge.svg)

## 1. TL;DR

|                |                                                                                                                                                                                                                                                                        |
| -------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Problem        | Indonesia's fisheries data is public but scattered across inconsistent government Excel files, so it is hard to see where value and growth actually are.                                                                                                               |
| Data           | BPS marine capture & aquaculture by province × commodity (2020–2023), FAO FishStat (12 countries, 2000–2024), Global Fishing Watch AIS fishing effort (2020–2024)                                                                                                      |
| What I built   | Python ingestion of messy Excel → dbt on BigQuery (12 models, 2 seeds, 70+ data tests, 2 unit tests, exposure) → CI on every PR + weekly scheduled rebuild → 3-page public dashboard                                                                                   |
| Top insights   | 1. Aquaculture grew **12.2%/yr** since 2000 (#2 of 12 countries) vs capture **2.7%/yr** 2. The 3 most valuable commodities per kg are all farmed: grouper **Rp 112K/kg** = 39x seaweed 3. **5 of 38 provinces** produce **36%** of the Rp 411.7T national value (2023) |
| Recommendation | Prioritise high-value farmed species (grouper, shrimp, snapper) and expand aquaculture in Eastern Indonesia (Maluku +35%/yr, aquaculture only 12% of value). Value per tonne is 22–39x higher than low-value commodities.                                              |

![dashboard](images/dashboard_preview.png)

## 2. Why this project

I studied fisheries at university, then spent 3 years as a data analyst in a tech startup. This project combines both: Indonesia is the #2 fish producer among the 12 Asian countries I analysed (after China), yet its official data comes as messy spreadsheets with changing units and province names. I wanted to build the kind of pipeline a real analytics team would run: automated, tested, documented, and answering a business question rather than just plotting data.

## 3. Architecture

```
BPS xlsx ─┐
FAO csv ──┼─▶ data/raw/ ─▶ Python ingest ─▶ fish_raw ─▶ dbt (staging → intermediate → marts) ─▶ Looker Studio
          │                                            ▲      + seeds, tests, unit tests, docs, exposure
GFW (BQ public dataset) ───────────────────────────────┘
              GitHub Actions: CI on every pull request + weekly schedule (ingest + dbt build)
```

Stack: **Python (pandas) · BigQuery · dbt Core (dbt_utils) · GitHub Actions · Looker Studio · Google Colab**

## 4. Data quality challenges & how I solved them

| Challenge                                                                             | Solution                                                                                    |
| ------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------- |
| Units change between years (ton & thousand Rupiah in 2020–2022, kg & Rupiah in 2023)  | Raw layer keeps original values + unit column; normalised to tonnes & Rupiah in dbt staging |
| Different empty markers: `...` (not available), `–` / `-` (zero), `(*)` (preliminary) | Parser maps them to NULL, 0 and an `is_preliminary` flag                                    |
| Column order differs between years (e.g. aquaculture 2023)                            | Parse by header name, never by position                                                     |
| Papua province split in 2022 (34 → 38 provinces)                                      | `province_mapping` seed with parent province, so trends stay comparable                     |
| New or misspelled province/commodity names                                            | `relationships` tests to the seeds fail loudly instead of silently dropping rows            |
| Averaging prices gives wrong answers                                                  | Weighted price = Σ value / Σ volume, only on rows that have both (tested with a unit test)  |
| GFW is a multi-TB global dataset                                                      | Partition (date) filter + bounding box, `maximum_bytes_billed` guardrail; ~5.3 GB per build |

## 5. Data model

| Layer        | Models                                                                                                         | Purpose                                              |
| ------------ | -------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------- |
| Seeds        | `province_mapping` (38), `commodity_mapping` (15)                                                              | Clean names, island group, parent province, lat/long |
| Staging      | `stg_bps__production`, `stg_fao__*` (3), `stg_gfw__fishing_effort`                                             | Rename, cast, normalise units, filter                |
| Intermediate | `int_production_pivoted`, `int_country_production_yearly`                                                      | Pivot volume/value, join seeds, price per kg macro   |
| Marts        | `fct_fish_production`, `dim_province`, `dim_commodity`, `fct_country_production`, `fct_fishing_effort_monthly` | Tables used by the dashboard and notebook            |

![lineage](images/dbt_lineage.png)

## 6. Automation

- **CI:** every pull request runs `dbt build` (models + data tests + unit tests) in an isolated dataset `fish_ci`.
  ![ci](images/ci_check.png)
- **Scheduled:** every Monday 05:00 WIB, GitHub Actions re-ingests the raw data and rebuilds the warehouse, so it is fully reproducible (and BigQuery sandbox tables never expire).
  ![weekly](images/weekly_refresh.png)

## 7. Key insights

### 1. Aquaculture is the growth engine: 12.2%/yr vs 2.7%/yr for capture (2000–2024)

Indonesia's aquaculture growth is the 2nd fastest of 12 countries (after Cambodia). Capture volume has been flat since around 2015.
![CAGR](images/insight_5.png)

### 2. Eastern Indonesia has the most room to grow

Aquaculture is ~70% of fisheries value in Bali & Nusa Tenggara but only 12% in Maluku and 8% in Papua. It is growing in 27 of 33 provinces, fastest in Maluku (+35%/yr, 2020–2023).
![Island groups](images/insight_4.png)

### 3. Value is concentrated: 5 provinces = 36% of national value

West Java, South Sulawesi, East Java, North Sumatra and West Nusa Tenggara produce 36% of the Rp 411.7T (22.7M tonnes) value in 2023. The top 10 produce ~56%.
![Pareto](images/insight_1.png)

## 8. Recommendations

| #   | Action                                                                           | Evidence                                   | Est. impact                                                  | Effort                  |
| --- | -------------------------------------------------------------------------------- | ------------------------------------------ | ------------------------------------------------------------ | ----------------------- |
| 1   | New fish farmers: prioritise grouper, shrimp or snapper                          | Rp 63–112K/kg vs seaweed Rp 2.9K/kg        | 22–39x more value per tonne harvested                        | High (capital & skills) |
| 2   | Investors / local government: target Maluku & Sulawesi for aquaculture expansion | Maluku +35%/yr, aquaculture share only 12% | Large growth from a small base; needs site feasibility study | Medium–High             |
| 3   | Input suppliers (feed, seed, cold storage): start with the top 5 provinces       | 36% of national value in 5 provinces       | Reach >1/3 of the market with limited coverage               | Low–Medium              |

## 9. How to reproduce

```powershell
git clone https://github.com/Darhan1111/indonesia-fisheries-analytics.git
cd indonesia-fisheries-analytics
py -V:3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
gcloud auth application-default login      # needs a GCP project with BigQuery (sandbox is fine)
python ingestion/load_to_bq.py             # load BPS & FAO files into fish_raw
cd dbt
dbt deps --profiles-dir .
dbt build --profiles-dir .                 # seeds + models + all tests
```

## 10. Limitations & next steps

- BPS data is yearly, province-level and **nominal** (not inflation-adjusted); 2020 figures are preliminary; "capture" covers marine capture only.
- FAO volumes are live weight and include seaweed. Next step: measure seaweed's share of Indonesian aquaculture volume using species data.
- GFW relies on AIS: the area is an approximate bounding box (includes some Malaysian waters) and many small boats carry no AIS, so it is used as context only (Indonesian-flagged vessels = 27% of detected fishing hours in the area, 2023). The 2022 jump likely reflects AIS adoption, not real activity.
- Next: add export data (trade value by commodity) and a forecast of aquaculture output.

## Data sources & license

BPS (Statistics Indonesia) · FAO FishStatJ Global Production (2026.1.0) · Global Fishing Watch, `fishing_effort_v3` (CC BY-NC 4.0). This is a non-commercial portfolio project.
