# Reporting-gap audit: the city's public feed vs the FBI

Week 16 deliverable "The Reporting-Gap Audit." Every number below is copied from a CSV in `reports/` (file named next to it) or is simple arithmetic on those rows, shown in full. Nothing here is "fixed" by scaling: the gap is documented, not explained away.

**Definitions (they are not the same):**
- **City feed "murder"**: a row in the City of Dallas Police Incidents feed (`qv6i-rri7`) whose `offincident` contains MURDER or equals HOMICIDE, counted by service year (`servyr`). Built by `src/fetch_city.py` and `src/queries.py`.
- **FBI "reported"**: `MRD` in the Murder Accountability Project copy of the FBI UCR file, Dallas Police Department (ORI `TXDPD00`). Built by `src/series.py`.
- **FBI "cleared"**: arrest **or** exceptional clearance, counted in the year the clearance happens (so it can include murders from earlier years).

## 1. Year by year

Source: `reports/dallas_city_vs_fbi.csv` (built by `src/queries.py`). City feed counts are as of the 2026-11-11 fetch. The feed updates daily, so a newer fetch gives slightly different counts, mostly for the latest year (2025).

| Year | City feed murders | FBI reported | City share of FBI | Note |
|---|---|---|---|---|
| 2014 | 44 | 116 | 37.9% | partial: city feed starts 2014-06-01 |
| 2015 | 70 | 136 | 51.5% | |
| 2016 | 122 | 171 | 71.3% | |
| 2017 | 119 | 167 | 71.3% | |
| 2018 | 74 | 153 | 48.4% | |
| 2019 | 86 | 201 | 42.8% | |
| 2020 | 102 | 247 | 41.3% | |
| 2021 | 92 | 206 | 44.7% | |
| 2022 | 111 | 206 | 53.9% | |
| 2023 | 115 | 242 | 47.5% | |
| 2024 | 93 | 180 | 51.7% | |
| 2025 | 85 | 139 | 61.2% | partial: FBI year still being reported |

**Full years 2015-2024:** 984 city feed murders vs 1,909 FBI reported = **51.5%** (sum of the 2015-2024 rows above).

The FBI count is backed up by a third source: for 2007-2016 the Washington Post's Dallas case count is within 6 of the FBI count every year (`cases_gap` column in `reports/dallas_fbi_vs_wapo.csv`: 6, 2, 2, 1, -2, 3, 4, -5, 5, -1). So the city feed is the outlier, not the FBI.

## 2. Suspicious-year register

| Year | What looks wrong | Numbers | Source file |
|---|---|---|---|
| **2017** | FBI clearance jumps to a level not seen since 2006 | 133 cleared of 167 reported = **79.6%** (2016: 49.7%) | `dallas_series.csv` |
| **2018** | FBI clearance hits its record low for 1965-2025 | 61 cleared of 153 reported = **39.9%** | `dallas_series.csv` |
| 2017 + 2018 together | the two years average out close to their neighbors | (133 + 61) / (167 + 153) = 194 / 320 = 60.6% (2016: 49.7%, 2019: 59.2%) | `dallas_series.csv` |
| **2018** | city feed coverage drops sharply | city share of FBI falls from **71.3%** (2017) to **48.4%** (2018); city rows 119 → 74 while FBI reported 167 → 153 | `dallas_city_vs_fbi.csv` |
| **2014** | partial year in the city feed | feed starts 2014-06-01; 44 rows vs 116 FBI (37.9%) | `dallas_city_vs_fbi.csv` |
| **2025** | partial year in the FBI data | 139 reported so far; city share 61.2% is not comparable | `dallas_city_vs_fbi.csv`, `dallas_series.csv` |
| 2017 (WaPo) | partial year in the Washington Post data | 45 WaPo cases vs 167 FBI | `dallas_fbi_vs_wapo.csv` |

The 2017 jump and 2018 low look like a change in **when** clearances were counted, not in policing. That's a hypothesis, not a finding (see section 4).

## 3. Candidate explanations for the city-vs-FBI gap

1. **Privacy filtering.** The portal calls the feed "published for research" and says rows are filtered for privacy (`reports/SOURCES.md`). Some murders may be withheld.
2. **Later reclassification.** A case first logged under another offense (for example, an assault where the victim dies later) may keep its original `offincident` and miss our MURDER/HOMICIDE filter.
3. **Not the system of record.** The portal points to the DPD Crime Analytics Dashboard as the authoritative source, so the feed may be an incomplete research copy.
4. **Counting unit.** The FBI counts victims; the feed has one row per incident record. If one row covered several victims, the feed would undercount.
5. **Year assignment.** The feed groups by service year (`servyr`); the FBI groups by reporting year. This could shift cases between neighboring years, but it can't explain a gap of about half over ten years.
6. **Field changes around 2017.** `nibrs_crime_category` is only filled in from 2017 on (`reports/SOURCES.md`), which suggests the record format changed around then. The 2018 coverage drop could be connected to that. This is untested.

## 4. What we tested, and what we couldn't

**Tested:**
- **Counting unit (explanation 4).** We compared the number of feed rows with the number of distinct case numbers (`incidentnum`). The feed has *more* rows than distinct cases, so it already has extra rows per incident, not fewer. One-row-per-incident does not explain the gap. (The counts are printed by `python -m src.queries`; they are quoted in the README but not saved to a file in `reports/`.)
- **Which source is the outlier.** FBI and Washington Post counts agree within 6 cases a year for 2007-2016 (section 1), so the shortfall is in the city feed.
- **Filter scope.** We did not filter on `nibrs_crime_category`, because it is empty before 2017. A NIBRS-only filter would have created an artificial drop at 2017.

**Couldn't test (the data to do it isn't public):**
- **Privacy filtering:** the portal doesn't publish how many rows it withholds, or why.
- **Reclassification:** the feed shows only the current offense, not a history of changes.
- **System of record:** we did not get counts from the DPD Crime Analytics Dashboard to compare with the feed.
- **The 2017/2018 swing:** our FBI series doesn't split arrests from exceptional clearances, and it counts clearances in the year they happen, not the year of the murder. So we can't tell whether 2017 included a batch of older cases.
- **The 2018 coverage drop:** we have no documentation of a records-system change in 2017-2018.

## 5. What would close the gap

Publish one reconciled murder count: a public crosswalk from incident records to the numbers reported to the FBI, with arrests and exceptional clearances listed separately and tied to the year of the murder. That is recommendations 1 and 3 on the dashboard's Findings tab.
