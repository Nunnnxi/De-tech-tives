# Sources

Every number in `reports/` is produced by a script in `src/`. No CSV here is hand-edited.

## Data sources

1. **Murder Accountability Project**, UCR homicide and clearance data (UCR65_25), murderdata.org, accessed 2026-11-04.
   Saved unchanged as `data/map_ucr.csv` by `src/get_data.py`.
   Used for: `dallas_series.csv` (Dallas Police Department, ORI `TXDPD00`, 1965-2025).

2. **The Washington Post**, Unsolved Homicide Database, github.com/washingtonpost/data-homicides, 2018. License: CC BY-NC-SA 4.0.
   Saved unchanged as `data/wapo_all.csv`; the Dallas extract `data/wapo_dallas.csv` has the victim name columns removed.
   Used for: `dallas_fbi_vs_wapo.csv` (stretch comparison). Covers 2007 to early 2017 (2017 is partial, 45 rows).

3. **City of Dallas OpenData**, Police Incidents (Dallas Police Department RMS), resource `qv6i-rri7`, dallasopendata.com, fetched 2026-11-11 with a per-user app token.
   Raw API response cached as `data/raw_incidents.json`, loaded into `data/case.db` by `src/fetch_city.py`. Covers June 1, 2014 to now, refreshed daily, so counts for recent years change.
   The portal calls it "published for research" and says rows are filtered for privacy; the DPD Crime Analytics Dashboard is the authoritative source.
   Used for: `dallas_city_vs_fbi.csv`, the Week 13 model files, `dallas_open_share_by_complainant.csv`.

4. **FRED, Federal Reserve Bank of St. Louis**, series `LAUMT481910000000003A`: unemployment rate, Dallas-Fort Worth-Arlington metro area, annual, not seasonally adjusted. Original source: U.S. Bureau of Labor Statistics, Local Area Unemployment Statistics. https://fred.stlouisfed.org/series/LAUMT481910000000003A, downloaded 2026-11-18 with a per-user API key.
   Raw API response cached as `data/fred_dfw_unemployment.json`; yearly table `data/dfw_unemployment.csv` (1990-2025) built by `src/get_fred.py`.
   Used for: `factor_merged.csv`, `factor_results.csv`, `factor_side_checks.csv`, `factor_writeup.md`.

5. **FHFA All-Transactions House Price Index, Dallas-Plano-Irving, TX (metropolitan division)**, via FRED, series `ATNHPIUS19124Q`. Quarterly, 1995 Q1 = 100. https://fred.stlouisfed.org/series/ATNHPIUS19124Q, downloaded 2026-12-07 with a per-user API key.
   Raw API response cached as `data/fred_dallas_hpi.json`. `src/get_housing.py` averages the four quarters of each complete year and joins them to `dallas_series.csv`.
   Used for: `home_prices_vs_clearance.csv` (the dashboard's real estate What-If). Context only, not a crime measure.

## Definitions (they are not the same)

- **FBI / UCR "cleared"** (MAP file, `CLR` column): a clearance by arrest **or** by exceptional means. A clearance is counted in the year it happens, even for a murder from an earlier year, so a yearly rate can exceed 100%.
- **Washington Post "Closed by arrest"**: arrest only. "Closed without arrest" is counted separately and is not included in our `wapo_arrests`.
- **City feed "murder"**: `offincident` contains MURDER or equals HOMICIDE. One row per incident record, grouped by `servyr` (service year). Not filtered on `nibrs_crime_category`, which is only filled in from 2017.

## Files in reports/

| File | Built by | Contents |
|---|---|---|
| `dallas_series.csv` | `src/series.py` | year, reported, cleared, clearance (FBI definition). Read by weeks 10, 12, 14; columns are fixed. |
| `dallas_fbi_vs_wapo.csv` | `src/series_stretch.py` | FBI series left-joined with WaPo per-year cases and arrests |
| `dallas_unsolved_pile.csv` | `src/series_stretch.py` | reported - cleared per year and its running total |
| `dallas_unsolved_by_decade.csv` | `src/series_stretch.py` | unsolved cases summed by decade |
| `clearance_trend.png` | `src/charts.py` | Week 10 newsroom chart: FBI clearance %, 1965-2025, 0-100 axis, 2025 marked partial, 2017/2018 annotated |
| `clearance_trend_rolling.png` | `src/charts.py` | same chart plus a centered 5-year rolling average (stretch) |
| `dallas_map.html` | `src/casemap.py` | Week 10 council map: one dot per WaPo Dallas case 2007-2017, orange = Open/No arrest, green = Closed by arrest, gray = Closed without arrest. No popups/tooltips. |
| `dallas_open_share_by_area.csv` | `src/casemap.py` | open-case share by 3x3 grid area, 2x2 quadrant, and the Forest Lane / Audelia corridor |
| `dallas_map_age.html` | `src/casemap.py` | same dots colored by victim age bucket (stretch). Age is "Unknown" for every Dallas record in the WaPo file, so all dots are gray. |
| `home_prices_vs_clearance.csv` | `src/get_housing.py` | year, home_price_index (FHFA, yearly average), reported, cleared, clearance (FBI), and both rescaled to 1990 = 100 (1990-2025; 2025 FBI partial) |
| `feature_importances.csv` | `src/predict.py` | Week 13: decision-tree importance per feature, sorted (Week 14 Model tab reads it) |
| `model_scores.csv` | `src/predict.py` | Week 13: train / test accuracy per model, majority baseline, test minus baseline |
| `logistic_coefficients.csv` | `src/predict.py` | Week 13: standardized logistic coefficients, + = more likely unsolved |
| `model_data_checks.csv` | `src/predict.py` | Week 13: row counts, target rule, and the WaPo Dallas "Unknown" demographics check |
| `dallas_open_share_by_complainant.csv` | `src/demographics.py` | City feed murders with a known status: count, number and share left open (status Open or Suspended, the `src/predict.py` rule), share of all cases, difference from the overall open share and an approximate 95% margin of error, by complainant sex and by complainant race. Categories under 20 rows are grouped as "Other (rare)". The complainant is usually, but not always, the victim. The Washington Post can't be used for this because its Dallas demographics are 100% "Unknown". Differences are associations, not causes. Counts move slightly as the live feed updates. |
| `model_notes.md` | hand-written from the files above | Week 13: three "associated with" sentences, limitations, anticipated cross-examination (the class session did not take place) |
| `factor_merged.csv` | `src/factor.py` | Week 12: year, reported, cleared, clearance, unemployment, unemployment_lag1 (1990-2025), the exact data the models used |
| `factor_results.csv` | `src/factor.py` | Week 12: coef, p_value, 95% CI, r_squared, n and years for the two pre-registered models |
| `factor_side_checks.csv` | `src/factor.py` | Week 12 descriptive checks (not models): correlations, means by decade, high- vs low-unemployment years. Backs the writeup's confounders and side notes. |
| `factor_writeup.md` | hand-written from `factor_results.csv` | Week 12 hypothesis, result, two confounders, verdict |
| `dallas_city_vs_fbi.csv` | `src/queries.py` | Week 11 reporting gap: year, city_murders (city feed), fbi_reported (MRD), city_share_of_fbi, note. 2014-2025; 2014 city and 2025 FBI are partial. |
| `reporting_gap.md` | hand-written from `dallas_city_vs_fbi.csv`, `dallas_series.csv`, `dallas_fbi_vs_wapo.csv` | Week 16 reporting-gap audit: year-by-year city feed vs FBI table, suspicious-year register (2017, 2018, partial 2014/2025), candidate explanations, what we tested and could not test |
| `dallas_map.png` | `src/map_screenshot.py` | headless-Chrome screenshot of `dallas_map.html` for the README (stretch) |

Map basemaps: OpenStreetMap (default; © OpenStreetMap contributors) and Esri World Light Gray Canvas (Tiles © Esri; Esri, DeLorme, NAVTEQ), switchable with the layer button. The lab specified CARTO Positron, but CARTO now requires an API key.

All outputs are aggregate counts. No victim names or victim-level records are published.
