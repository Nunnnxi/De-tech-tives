# De-tech-tives

ITSS 3312 squad repo.

## Live dashboard: [Closing the Gap](http://45.79.7.171:8501)

**http://45.79.7.171:8501** works from any phone or browser. It covers why Dallas solves fewer murders than it used to: the clearance series, the case map, a what-if calculator, the model and the methodology.

**Building the final presentation?** Start with [`HANDOFF_SLIDES.md`](HANDOFF_SLIDES.md): key numbers, the professor's requirements, a slide outline and the rules.

- `src/` - package code, one `python -m src.<module>` script per step (see each week below)
- `tests/` - pytest tests, run `pytest` from the repo root
- `data/` - raw inputs
- `reports/` - outputs (CSVs, charts, maps)
- `claudefiles/` - course materials
  - `md/` - weekly supplements, data sources overview, build roadmap
  - `pptxs/` - weekly lecture decks

Each week, add the new supplement `.md` files to `claudefiles/md/` and the new decks to `claudefiles/pptxs/`.

## What the data says so far

The project uses three sources on Dallas homicides. Each defines "solved" differently, and they don't all agree.

| Source | Years | "Solved" means | Used for |
|---|---|---|---|
| FBI / Murder Accountability Project | 1965-2025 | arrest **or** exceptional clearance | `dallas_series.csv`, trend chart |
| Washington Post | 2007-early 2017 | arrest only | case map, week 13 model |
| City of Dallas live feed | June 2014-now | (no clearance used) | `case.db`, reporting-gap audit |

**1. Dallas solves a smaller share of murders than it used to.** FBI clearance fell every decade:

| Decade | Murders | Cleared |
|---|---|---|
| 1960s (from 1965) | 790 | 90% |
| 1970s | 2,295 | 86% |
| 1980s | 3,173 | 73% |
| 1990s | 3,091 | 71% |
| 2000s | 2,066 | 63% |
| 2010s | 1,522 | 59% |
| 2020s (to 2025) | 1,220 | 51% |

Murders peaked in 1991 (500). 2018 is the record-low clearance year (39.9%), and 2017 is a suspicious jump to 79.6%. Reported minus cleared, summed since 1965, leaves about 4,127 cases (`dallas_unsolved_pile.csv`).

**2. FBI and Washington Post counts agree.** For 2007-2016 the two case counts are within about 5 per year. WaPo's arrest rate is always lower than the FBI clearance rate, because WaPo counts arrests only. WaPo's 2017 is a partial year (45 cases).

**3. Murders are concentrated in the south, but so are cases of every outcome.** On the WaPo map, 43% of 1,567 cases are open. The open share is fairly even across areas (40-47%), so the south has more unsolved cases mainly because it has more cases. The city feed agrees: 61.5% of its murders are in the Southeast, South Central and Southwest divisions.

**4. The city's public feed shows about half the murders it reports to the FBI.** For the full years 2015-2024, the feed has 51.5% of the FBI count (2020: 102 vs 247). Since the FBI and WaPo agree, the feed is the odd one out. Candidate reasons: privacy filtering, cases reclassified from another offense later, and the feed being a research copy rather than the system of record. We tested one more, one row per incident instead of per victim. The feed has 1,168 rows but only 1,133 distinct case numbers, so it already has extra rows, and that reason does not explain the gap. See `reports/dallas_city_vs_fbi.csv`.

**5. The economy doesn't explain the decline (Week 12).** We pre-registered that higher Dallas-Fort Worth unemployment would go with lower clearance. Over 1990-2025 it didn't: the relationship is weak, slightly positive and not significant (coef = +0.020, p = 0.10, R² = 0.08, n = 36). The long downward trend in clearance is the likely confounder. See `reports/factor_writeup.md`.

*Side note (tested after the result, not pre-registered):* the idea that bad times mean fewer murders, and so easier clearance, does not hold. High-unemployment years averaged **239** murders versus **200** in low-unemployment years, yet had higher clearance (65.2% vs 59.6%), because both move with the time trend. Details are in the writeup's "Side notes" section and `reports/factor_side_checks.csv`.

**6. The published case details can't predict which murders stay unsolved (Week 13).** Three models trained on the city feed (weapon, premise, location, division, date, complainant sex and race) reach a test accuracy of 0.52-0.55 against a 0.526 "always guess solved" baseline, a gain within the margin of error. The strongest national predictors (victim-offender relationship, circumstances) aren't published for Dallas. The Washington Post file couldn't be used at all: victim age, sex and race are "Unknown" for every Dallas case. See `reports/model_notes.md`.

## Methodology

Full source notes and every file in `reports/`: [`reports/SOURCES.md`](reports/SOURCES.md).

### Sources
- FBI Uniform Crime Report homicide and clearance counts, 1965-2025, via the Murder Accountability Project (UCR65_25, murderdata.org, accessed 2026-11-04). Agency filter: ORI `TXDPD00`. Built by `src/get_data.py` and `src/series.py`.
- Washington Post Unsolved Homicide Database, Dallas subset, 2007-early 2017 (1,567 cases), github.com/washingtonpost/data-homicides, published 2018, CC BY-NC-SA 4.0 (no access date was recorded). Victim name columns are dropped before saving.
- City of Dallas OpenData, Police Incidents (`qv6i-rri7`), murders June 2014-present, fetched 2026-11-11 with the filter `offincident like '%MURDER%' OR offincident = 'HOMICIDE'` and a per-user app token. The feed is refreshed daily, so a new fetch gives slightly different recent counts. `reports/dallas_open_share_by_complainant.csv` comes from a fetch on 2026-12-08.
- FRED (Federal Reserve Bank of St. Louis), DFW unemployment rate, series `LAUMT481910000000003A` (BLS LAUS), annual, not seasonally adjusted, downloaded 2026-11-18. Used for the Week 12 factor analysis.
- FRED, FHFA All-Transactions House Price Index, Dallas-Plano-Irving, series `ATNHPIUS19124Q`, downloaded 2026-12-07. Used for the real estate What-If (context only).

### Definitions
- FBI "cleared": arrest OR exceptional clearance, counted in the year the clearance happens (so a year can exceed 100%). Used in the Series tab, `dallas_series.csv` and the factor analysis.
- WaPo "closed by arrest": arrest only. Used in the Map tab; "closed without arrest" is shown separately in gray.
- City feed "unsolved": `status` is Open or Suspended. Used in the Model tab and `dallas_open_share_by_complainant.csv`.
- The three are not interchangeable. Where more than one appears, the label says which.

### Known gaps
- 2025 is a partial year in the FBI series. The city feed starts 2014-06-01, so 2014 is partial there.
- The city's public incident feed shows 51.5% of the murders reported to the FBI for 2015-2024. Candidate explanations: privacy filtering, later reclassification from another offense, the feed being a research copy rather than the system of record. We tested one row per incident vs per victim: the feed has more rows than distinct case numbers, so that doesn't explain it. We could not test the others. Full audit and suspicious-year register (2017 jump to 79.6%, 2018 record low of 39.9%, the 2018 drop in city feed coverage): [`reports/reporting_gap.md`](reports/reporting_gap.md).
- City feed numbers (the model scores and the city murder counts, including 2025) are as of the 2026-11-11 fetch. The feed updates daily, so a newer fetch gives slightly different counts. The committed files in `reports/` are the record. (The demographics table is the one exception: it comes from a 2026-12-08 fetch.)
- WaPo coverage ends early 2017; 2017 has 45 cases.
- WaPo victim age, sex and race are "Unknown" for 100% of Dallas cases. The only demographic breakdown is the city feed's *complainant* sex and race (usually, but not always, the victim): [`reports/dallas_open_share_by_complainant.csv`](reports/dallas_open_share_by_complainant.csv), built by `src/demographics.py`. Differences there are associations, not causes.
- Rows quarantined: `src/fetch_city.py` copies rows with a service year outside 2014-this year into a `quarantine` table instead of deleting them. For the model, 1,153 of 1,168 city rows were used; the rest had no map location or month (`reports/model_data_checks.csv`).
- Not published anywhere we could find: detective staffing, caseload, victim-offender relationship, circumstances.

### Reproduce (Mac/Linux)
    python3 -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt
    cp .env.example .env   # add your own DALLAS_APP_TOKEN and FRED_API_KEY
    python -m src.get_data && python -m src.series && python -m src.series_stretch && python -m src.charts
    python -m src.casemap && python -m src.fetch_city && python -m src.queries
    python -m src.get_fred && python -m src.factor && python -m src.get_housing
    python -m src.predict && python -m src.demographics
    python -m pytest
    streamlit run src/app.py

## Setup

```
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Week 9: Dallas clearance series

### Rebuild everything (Mac/Linux)

```
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m src.get_data         # downloads raw files into data/ (gitignored)
.venv/bin/python -m src.series           # writes reports/dallas_series.csv + sanity checks
.venv/bin/python -m src.series_stretch   # optional stretch outputs in reports/
.venv/bin/python -m pytest
```

### Definitions

- **FBI "cleared"** (used in `reports/dallas_series.csv`) = arrest **or** exceptional clearance.
- **WaPo "Closed by arrest"** = arrest only.

### Data sources

- Murder Accountability Project, UCR homicide and clearance data (UCR65_25), murderdata.org, accessed 2026-11-04.
- The Washington Post, Unsolved Homicide Database, github.com/washingtonpost/data-homicides, 2018 (license CC BY-NC-SA 4.0).

See `reports/SOURCES.md` for details.

## Week 10: The Picture

### Rebuild (after `src.get_data` and `src.series`)

```
.venv/bin/python -m src.charts           # reports/clearance_trend.png (+ _rolling.png)
.venv/bin/python -m src.casemap          # reports/dallas_map.html (+ dallas_map_age.html, area table)
.venv/bin/python -m src.map_screenshot   # optional: reports/dallas_map.png (needs Chrome + internet)
.venv/bin/python -m pytest
```

### What each artifact shows

- **`reports/clearance_trend.png`** (for a newsroom): Dallas Police Department homicide clearance rate for every year 1965-2025, on a 0-100% axis. 2017's jump and 2018's record low are annotated, and 2025 is marked as a partial year. Any missing year would show as a break in the line.
- **`reports/dallas_map.html`** (for a council office): every Washington Post Dallas homicide 2007-2017 as one dot. Orange = open / no arrest; green = closed by arrest; gray = closed without arrest. The legend gives the counts. The dots have no popups or tooltips.

![Dallas homicide map](reports/dallas_map.png)

### Definitions

- **Chart** uses the FBI "cleared" count: arrest **or** exceptional clearance (MAP / FBI UCR).
- **Map** uses Washington Post dispositions: "Open/No arrest" (orange), "Closed by arrest" (green) and "Closed without arrest" (gray, so green always means an arrest).

## Week 11: The Tap (live city data)

### Setup (each detective, once)

Get a free app token at dallasopendata.com (My Profile > Edit Profile > Developer Settings > Create New App Token) and put it in `.env` at the repo root. `.env` is gitignored; never commit it.

```
DALLAS_APP_TOKEN=paste_your_token_here
```

### Rebuild

```
.venv/bin/python -m src.fetch_city   # API -> data/raw_incidents.json (cache) -> data/case.db
.venv/bin/python -m src.queries      # three answers + reports/dallas_city_vs_fbi.csv
.venv/bin/python -m pytest
```

`fetch_city` only calls the API when `data/raw_incidents.json` is missing. Delete that file to re-fetch.

### Definition

- **City feed "murder"** = `offincident` contains MURDER or equals HOMICIDE (City of Dallas Police Incidents, `qv6i-rri7`, June 2014 to now).

### Squad slice

The percent of murders in the three southern patrol divisions (Southeast, South Central, Southwest). The Week 10 map showed most WaPo cases in the southern half of the city, and this checks whether that holds in the city's own feed after 2017.

### Reporting gap

For the full years 2015-2024, the city's public feed shows about half (51.5%) of the murders Dallas reported to the FBI. See `reports/dallas_city_vs_fbi.csv`. This is documented, not "fixed" by scaling.

## Week 12: The Factor (unemployment)

### Getting your keys (each detective, once)

Every detective uses their **own** keys. The code is shared; keys never are.

1. Copy `.env.example` to `.env` in the repo root (`.env` is gitignored).
2. Dallas token: dallasopendata.com > My Profile > Edit Profile > Developer Settings > Create New App Token.
3. FRED key: create an account at fredaccount.stlouisfed.org, then go to https://fredaccount.stlouisfed.org/apikeys > Request API Key.
4. Paste each one after its `=` sign, with no quotes or spaces, and save.

### Rebuild (after `src.series`)

```
.venv/bin/python -m src.get_fred   # FRED -> data/fred_dfw_unemployment.json (cache) -> data/dfw_unemployment.csv
.venv/bin/python -m src.factor     # merge + two OLS models -> reports/factor_merged.csv, factor_results.csv, factor_side_checks.csv
.venv/bin/python -m pytest
```

### Hypothesis (pre-registered)

> The Dallas-Fort Worth unemployment rate is associated with Dallas homicide clearance, in the negative direction.

### Models (exactly two, as pre-registered)

| Model | coef | p | R² | n |
|---|---|---|---|---|
| `clearance ~ unemployment` | +0.0197 | 0.100 | 0.078 | 36 (1990-2025) |
| `clearance ~ unemployment_lag1` | +0.0239 | 0.048 | 0.113 | 35 (1991-2025) |

The hypothesis is not supported: both slopes are positive, the opposite of what we predicted. The confounders (the long downward trend in clearance, and murder volume) and the verdict are in `reports/factor_writeup.md`.

### Definitions

- **Clearance** = FBI "cleared" (arrest **or** exceptional) / reported, from `dallas_series.csv`.
- **Unemployment** = annual unemployment rate (%) for the Dallas-Fort Worth-Arlington metro area, not seasonally adjusted (BLS LAUS via FRED, `LAUMT481910000000003A`).

## Week 13: The Model (which cases stay unsolved?)

### Rebuild (after `src.fetch_city`; `src.get_data` for the WaPo check)

```
.venv/bin/python -m src.predict   # 3 models -> reports/feature_importances.csv, model_scores.csv, logistic_coefficients.csv, model_data_checks.csv
.venv/bin/python -m pytest
```

### Data and target

- **Source:** `data/case.db` (city feed, 2014-now), the supplement's Option B. Option A (Washington Post) was impossible for Dallas: victim age, sex and race are "Unknown" for all 1,567 cases.
- **Unsolved** = city `status` is Open or Suspended. **Solved** = Clear by Arrest, Clear by Exceptional Arrest, or Closed/Cleared. `status` and `ucr_disp` are never features.
- **Split:** 75/25, `random_state=42`. Quote test scores only, next to the baseline.

### Results

| Model | Train | Test | Baseline |
|---|---|---|---|
| Logistic regression | 0.604 | 0.526 | 0.526 |
| Decision tree (depth 4) | 0.571 | 0.550 | 0.526 |
| Neural network | 0.969 | 0.522 | 0.526 |

None beats the baseline by more than the margin of error (about 2.9 points on 289 test cases). The three "associated with" sentences, limitations and the anticipated cross-examination (the class session did not take place) are in `reports/model_notes.md`.

## Week 14: The Dashboard, "Closing the Gap"

### Run it

```
.venv/bin/pip install -r requirements.txt
.venv/bin/streamlit run src/app.py      # opens http://localhost:8501
```

Run from the repo root. Windows: `.venv\Scripts\streamlit run src\app.py`.

### Tabs

| Tab | Shows | Reads |
|---|---|---|
| Findings | the headline banner and six "what Dallas could track differently" recommendations, how the dashboard can be used, room for further research | `src/findings.py` reads `reports/*.csv` |
| Series | clearance 1965-2025 with a year slider, totals, the 2017/2018 suspicious-year note, CSV download | `reports/dallas_series.csv` |
| Map | the Week 10 case map | `reports/dallas_map.html` |
| What-If | counterfactual clearance slider + the required honesty caption; **real estate What-If**: Dallas home values vs clearance since 1990, and "hold the clearance rate at year X" | `reports/dallas_series.csv`, `reports/home_prices_vs_clearance.csv` |
| Model | Week 13 accuracy vs baseline, top-10 importances, model notes | `reports/model_scores.csv`, `feature_importances.csv`, `model_notes.md` |
| Methodology | the three definitions, how we cleaned the data (problem / fix / library), the city-vs-FBI reporting gap, the factor result and writeup | `reports/dallas_city_vs_fbi.csv`, `factor_results.csv`, `factor_writeup.md` |
| Sources | every data source with clickable links (original data, documentation), years, definitions, access dates, our script, the libraries we used (versions from `requirements.txt`), and a link to this repo | `reports/SOURCES.md` (full notes) |

### Design decisions

- **The app reads only `reports/`.** It calls no API and does not need `data/case.db` or any token, so it runs on a fresh clone as long as `reports/` is there (it is committed). If a file is missing, the tab says which `python -m src...` script rebuilds it instead of crashing.
- **Nothing is copy-pasted.** File paths are imported from the `src` modules that write them (`src.series`, `src.casemap`, `src.queries`, `src.factor`, `src.predict`).
- **The What-If caption** says it is a model, treats the rate as a dial, and describes outcomes, not effort.

### Final presentation updates

- **Headline banner** under the title: the one-sentence hook and four numbers (clearance then vs now, uncleared murders since 1965, the city-vs-FBI reporting gap, missing victim demographics).
- **Findings tab (first tab):** "If Dallas tracked these things differently, the homicide rate would be easier to lower." Six recommendations, each tied to a gap we found, in association-only language, plus how the dashboard can be used and room for further research.
- **Every number on the banner and Findings tab is read from a committed file** in `reports/` by `src/findings.py` (`python -m src.findings` prints them). Nothing is typed in by hand.
- **Real estate What-If (unique data):** "Dallas got richer. Solving murders didn't keep up." From 1990 to 2024, Dallas-area home values grew 4.4x while clearance fell from 70% to 46%. A slider holds the clearance rate at any year's level and shows how many more murders would have been cleared since (1990's rate: 620 more, 1991-2025). Home prices are labeled as context, not a cause. Rebuild with `python -m src.get_housing` (needs `FRED_API_KEY`); the output `reports/home_prices_vs_clearance.csv` is committed.
- **Theme:** "evidence board" palette: charcoal banner, manila-folder tabs, case-file red accent (`.streamlit/config.toml` plus CSS in `src/app.py`). Tabs are pill buttons. The red accent is set for both light and dark mode, so visitors keep the Light / Dark / "Use system setting" choice in the ⋮ menu → Settings.

## Week 15: Go Live

**Live URL:** http://45.79.7.171:8501

### The server

| | |
|---|---|
| Host | Linode (Akamai) Nanode 1 GB, Ubuntu 24.04 LTS, Dallas TX, label `closing-the-gap` |
| Login | `ssh squad@45.79.7.171` with an SSH key. Root login and password login are disabled. |
| Firewall | `ufw` allows only OpenSSH (22) and the dashboard (8501) |
| App | `/home/squad/app` (a clone of this repo) with its own `.venv` |
| Service | systemd unit `clearance`: starts on boot, restarts on crash |

The app reads only the committed `reports/`, so the server needs no API keys. On the server we rebuilt `data/` and `reports/` with `get_data`, `series`, `charts` and `casemap`. Every CSV matched the committed files exactly. The map HTML differed only in Folium's random element IDs, and the PNGs differed only in font rendering.

Checked: loads from a phone on cellular and from another state, and comes back by itself after `sudo reboot`.

The live site on a phone:

<img src="reports/live_phone.png" alt="Closing the Gap dashboard on a phone, showing the headline banner" width="300">



### Getting access (each detective)

1. On your laptop, in PowerShell: `ssh-keygen -t ed25519` (press Enter for every question).
2. Show your public key: `type $env:USERPROFILE\.ssh\id_ed25519.pub`, and send that one line (it starts with `ssh-ed25519`) to whoever manages the server. It is safe to share. Never share the file without `.pub`.
3. Once it's added: `ssh squad@45.79.7.171`.

### Updating the live app

```
ssh squad@45.79.7.171
cd app && git pull
.venv/bin/pip install -r requirements.txt
sudo systemctl restart clearance
```

If the URL doesn't load: `sudo systemctl status clearance`, then `journalctl -u clearance -n 50`.

### Cost and cleanup

About $5/month, billed hourly. **Delete the Linode after grades post** (Cloud Manager > the Linode > ⋯ > Delete), or the card keeps being charged.
