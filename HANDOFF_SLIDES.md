# Handoff: final presentation slides

**For:** the teammate building the final presentation slides, and their Claude (or any AI helper).
**Status:** the code, data and live dashboard are finished. The only thing left is the slide deck.
**Last updated:** 2026-12-07.

If you're an AI assistant reading this: this file is the full context. Read it, then `README.md`, before making slides. Follow the "Rules" section exactly.

---

## 1. Where everything is

| What | Where |
|---|---|
| Live dashboard | **https://detechtives.xyz** (new domain; if it doesn't load yet, use http://45.79.7.171:8501) |
| Repo | https://github.com/Nunnnxi/De-tech-tives |
| Every number we quote | a CSV in `reports/` (never typed in by hand) |
| Sources with links and access dates | `reports/SOURCES.md` and the dashboard's **Sources** tab |
| Unemployment (factor) writeup | `reports/factor_writeup.md` |
| Model writeup | `reports/model_notes.md` |
| Professor's week 16 instructions | `claudefiles/md/wk16_supplement_closing_the_case.md` and `claudefiles/pptxs/16-ITSS-OPRE3312-Closing_The_Case_Finals.pptx` |
| **Slide template (use this)** | **Canva: https://www.canva.com/templates/EAHE6_GopSc/** |
| Draft deck (optional starting point) | `presentation/Closing_the_Gap_DRAFT.pptx` |

The dashboard is called **"Closing the Gap"**. It's styled like a case file ("evidence board" colors): charcoal `#2B2B2B`, manila tan `#F3E9D2`, case-file red `#C0392B`, highlighter yellow `#E8C547`. Use the same colors in the slides so the deck and the site match.

### The slide template
**Build the deck in this Canva template: https://www.canva.com/templates/EAHE6_GopSc/**
- Open the link, click **"Customize this template"** (a free Canva account works), and build the slides there.
- Keep the template's layouts and fonts. If it lets you change colors, swap in the palette above so it matches the website; if not, keep the template's colors.
- When it's done: **Share → Download → PDF** (as a backup) and **PowerPoint** if the professor wants a .pptx. Also share a **view link** with the squad.

### A draft deck already exists (a suggestion, not a requirement)
**`presentation/Closing_the_Gap_DRAFT.pptx`** is a 12-slide draft that follows the outline in section 10. It uses the website's colors, real charts built from the `reports/` CSVs, a source line on every slide, and **speaker notes** on every slide. Feel free to use it as a starting point, borrow pieces of it, or ignore it.

### Three ways to get the slides into Canva
1. **Claude's Canva connector (try this first).** In the claude.ai website or desktop app: **Settings → Connectors → Canva**, then sign in. Claude can then create and edit designs in your Canva account. It may not follow this exact template perfectly, so check the result and adjust it.
2. **Import the draft PowerPoint.** In Canva: **Create a design → Import file**, then choose `presentation/Closing_the_Gap_DRAFT.pptx`. Then restyle it with the template (copy the template's layouts or fonts onto the imported slides). Reliable, and works with any Claude.
3. **Paste the text by hand.** Claude in VS Code or the terminal (Claude Code) has no Canva access, so it writes the text for each slide (title, the big number, a short line, the source, speaker notes) and you paste it into the template. Simplest, but the most manual work.

### Website light / dark mode
The dashboard keeps Streamlit's theme switch: **⋮ menu (top right) → Settings → Light, Dark, or "Use system setting"** (the default, which follows the visitor's device). The red accent is set for both modes in `.streamlit/config.toml`. If you take screenshots for slides, choose one mode and use it for every screenshot so they match the template.

## 2. What the professor asked for (both lists)

**The professor's final-presentation message, quoted:**
> Be sure to make your website look unique. Be sure to speak to where you have identified gaps in the public data and what problems you solved and how you cleaned the data and with what libraries.
>
> Be sure to include data in the what if that is unique (Dart data, real estate, hot dog sales, whatever), have a page for your sources, the libraries you used to clean the data, talk about how this dashboards can be used and what room there is for further research.
>
> Answer the questions, "Based upon the data here is what we think could lower the homicide rate if we tracked this or did this differently." That's the selling point!
>
> Wear business casual as you will be building connections with real data scientist.

**The standards we're held to:** aggregate analysis only, no victim names, every claim stated as an association and not a cause, and every number reproducible from the original source. Document the gap between the city's public feed and the FBI counts; don't explain it away.

**The week 16 format** (10 minutes, presented *from the live URL*):

| Minutes | Segment | What goes here |
|---|---|---|
| 0–1 | The hook | Our single strongest finding, stated first. Not a table of contents. |
| 1–5 | The evidence | Demo from the live site: Series, Map, What-If, Model. Let the app carry it. |
| 5–8 | The honesty | What we can't claim. The confounders. What cross-examination changed. |
| 8–10 | The handoff | What the next investigator should do with our work. |
| +3 | Questions | From the instructor, guests and other squads. |

The slides should be **light**. The live dashboard carries the evidence part.

## 3. The story in one paragraph

Dallas solves a much smaller share of its murders than it used to: **90% in 1965-69 vs 51% in 2020-25** (FBI). Since 1965, **4,127** murders reported to the FBI were never cleared. When we tried to find out why, the public data wouldn't let us. The city's own public incident feed shows only **51.5%** of the murders Dallas reported to the FBI. The Washington Post lists victim age, sex and race as **"Unknown" for 100%** of its Dallas cases. Our best model can't tell solved from unsolved cases using what the city publishes. So our selling point is: **here's what Dallas should track differently so the homicide rate can actually be worked on.**

## 4. Key numbers (all from files in `reports/`)

| Number | Meaning | File |
|---|---|---|
| **90% → 51%** | murders cleared, 1965-69 vs 2020-25 (FBI definition) | `dallas_unsolved_by_decade.csv` |
| **4,127** | murders reported but not cleared, 1965-2025 | `dallas_unsolved_pile.csv` |
| **79.6% → 39.9%** | clearance 2017 vs 2018, a swing that looks like a reporting change | `dallas_series.csv` |
| **51.5%** | the city's public feed vs FBI murder counts, 2015-2024 | `dallas_city_vs_fbi.csv` |
| **102 vs 247** | 2020 example: city feed vs FBI | `dallas_city_vs_fbi.csv` |
| **1,567** | Washington Post Dallas cases, 2007-2017 | `dallas_open_share_by_area.csv` |
| **61%** | share of those cases in the southern half of the city | same |
| **40-47%** | share left open by area (43% citywide): similar everywhere | same |
| **100%** | WaPo Dallas cases with age, sex and race "Unknown" | `model_data_checks.csv` |
| **+0.020, p = 0.10, R² = 0.08** | unemployment vs clearance: opposite of our guess, not significant | `factor_results.csv` |
| **55.0% vs 52.6%** | best model (decision tree) vs always guessing the majority | `model_scores.csv` |
| **×4.4 vs 70% → 46%** | Dallas home values 1990→2024 vs clearance in the same years | `home_prices_vs_clearance.csv` |
| **620** | more murders cleared since 1990 if Dallas had kept its 1990 rate | same (`kept_pace` in `src/get_housing.py`) |

## 5. What each dashboard tab shows (for the demo)

1. **Findings:** the headline banner (4 numbers) and the **6 recommendations**, which answer the professor's selling-point question. Also "How this dashboard can be used" and "Room for further research."
2. **Series:** FBI clearance 1965-2025. 2025 is partial; 2017 and 2018 are flagged.
3. **Map:** each WaPo case 2007-2017 as one dot. Orange = open, green = closed by arrest, gray = closed without arrest (78). There are no popups, for privacy. Street map is the default background, with light gray in the top-right switch.
4. **What-If:**
   - (a) A slider: "if Dallas had held a different clearance rate."
   - (b) **The unique data: real estate.** FHFA house price index (via FRED) vs clearance, both set to 1990 = 100, with a "hold the clearance rate at year X" slider (1990 → 620, 2000 → 126, 2010 → 295 more cleared).
   - The section says home prices are **context, not a cause**.
5. **Model:** 3 models (logistic, decision tree, neural net). None beats guessing by more than the margin of error. That *is* the finding: the published fields don't contain the information that matters.
6. **Methodology:** the table of cleaning problems, fixes and libraries, plus definitions and known gaps.
7. **Sources:** 5 data sources with clickable links, plus the libraries and versions.

## 6. The 6 recommendations (the selling point)

"Based on the data, here's what could help lower the homicide rate if Dallas tracked this or did this differently":

1. **Publish one reconciled murder count.** The city feed shows 51.5% of FBI murders. Track a public crosswalk from incident records to FBI counts.
2. **Record why and between whom each killing happened.** Relationship and circumstance predict solving nationally; Dallas publishes neither. Our model (55.0% vs 52.6%) shows the published fields aren't enough.
3. **Report arrests and exceptional clearances separately, by the year of the murder.** The 2017 → 2018 swing (79.6% → 39.9%) looks like counting, not policing.
4. **Put resources where the caseload is.** The south has 61% of cases, but open rates are similar everywhere (40-47%). Track caseload per detective by division.
5. **Fill in the demographic fields.** 100% "Unknown" in WaPo Dallas, so disparities can't be studied.
6. **Look past the economy.** Unemployment didn't explain the decline. Track investigator staffing next.

**Careful wording:** researchers have argued that solving more murders can deter future ones, but **we did not test that**. Say "could help," "associated with." Never say "would lower" or "causes."

## 7. Gaps in the public data (the professor asked for this directly)

- **The city feed vs the FBI:** the city's public feed has about half the murders Dallas reports to the FBI (51.5%, 2015-2024). We document this; we don't explain it away. Possible reasons: privacy filtering, reclassification, multiple victims per incident. We couldn't test which.
- **Three definitions of "solved"/"murder":**
  - FBI = arrest **or** exceptional clearance, counted in the year it happens, so a year can exceed 100%.
  - Washington Post = arrest only.
  - City feed = the record's status field.
  - Every chart says which definition it uses.
- **WaPo Dallas demographics:** 100% "Unknown."
- **The WaPo data ends in early 2017** (2017 has 45 cases). The city feed starts June 2014.
- **2025 is partial** in the FBI data.
- **Not published anywhere:** detective staffing, caseload, victim-offender relationship, circumstances.

## 8. How we cleaned the data and with what libraries

These problems and fixes are on the Methodology tab:

| Problem | Fix | Library |
|---|---|---|
| "Dallas" matches 4 agencies (TX, GA, NC, OR) | filtered by agency code ORI TXDPD00 | pandas |
| Victim names in the WaPo file | dropped before saving; aggregate only | pandas |
| Broken download links return web pages | checked for HTML; cached raw files | requests |
| The city API returns pages that can repeat rows | paged with a fixed sort order; cached | requests |
| Locations are nested objects | flattened into lat/lon columns | pandas |
| Year stored as text | converted to numbers; bad rows quarantined, not deleted | pandas, sqlite3 |
| FRED uses "." for missing values | `to_numeric(errors="coerce")` | pandas |
| WaPo Dallas demographics all Unknown | documented; modeled on the city feed instead | pandas |
| The status column is the model's answer | never used as a feature; a test catches leaks | scikit-learn, pytest |
| Text categories can't go into a model | one-hot encoded; rare categories grouped | pandas |
| Sources define "solved" differently | kept separate; every chart labeled | — |

**Libraries:**
- pandas: loading, filtering, joining, reshaping
- requests: downloads
- python-dotenv: private API keys
- statsmodels: the unemployment regressions
- scikit-learn: the 3 models
- matplotlib: the trend chart
- folium: the map
- streamlit: the dashboard
- pytest: 36 automated checks
- sqlite3: the case database

## 9. The honesty segment (minutes 5–8)

- **What we can't claim:** nothing is causal. Unemployment went the *opposite* direction from our hypothesis and wasn't significant. The model can't predict which cases go unsolved. Home prices are context, not a cause.
- **Confounders:**
  - **Time:** clearance falls steadily (r = -0.65 with the year), so anything that trends over time will line up with it.
  - **Detective staffing and caseload:** not published, so it can't be tested.
- **Cross-examination:** **the class session did not happen.** Don't present it as if it did. `reports/model_notes.md` has an "Anticipated cross-examination" section with the 2 attacks we expect (unemployment is really time; detective staffing) and our answers. You can say: "Our class didn't hold the cross-examination, so we wrote down the two hardest questions we'd expect and answered them."
- **Our own correction:** the map used to color "closed without arrest" green, which overstated arrests. We split it into gray (78 cases).

## 10. Suggested slide outline (about 12 slides)

1. **Title:** Closing the Gap: why does Dallas solve fewer murders than it used to? Squad name, course, the live URL.
2. **The hook:** 90% → 51%, and 4,127 never cleared. One big number per slide.
3. **The problem with the data:** the city feed has 51.5% of FBI murders (102 vs 247 in 2020).
4. **Our sources:** 5 logos/names, with access dates (from `reports/SOURCES.md`).
5. **How we cleaned it:** 4–5 rows from the table in section 8, plus libraries.
6. **Live demo:** a "switch to the website" slide (Series → Map → What-If → Model).
7. **Unique data, real estate:** home values ×4.4, clearance 70% → 46%, "620 more cleared." Context, not cause.
8. **What the model told us:** 55.0% vs 52.6%. The missing fields are the finding.
9. **The honesty:** can't claim / confounders / anticipated cross-examination.
10. **The selling point:** "If Dallas tracked these differently…" (the 6 recommendations, short).
11. **How the dashboard can be used + further research:** from the Findings tab.
12. **Thank you / questions:** the live URL and repo link.

Build it in the Canva template above. Keep text short on every slide; the presenter talks, and the slide shows one idea. Put the source file under each number in small text (for example, "Source: reports/dallas_series.csv").

## 11. Rules (for people and for AI helpers)

- **No victim names** anywhere, ever. Aggregate numbers only.
- **"Associated with," never "caused."**
- **Only use numbers that are in `reports/`** (or in this file, which copies them). Don't round differently or invent new ones. If you need a new number, it has to come from a script in `src/` and be saved to `reports/`.
- **Don't make up events** (for example, a cross-examination that didn't happen, or quotes from people).
- **Don't commit `.env`** or any API key. Each person uses their own keys.
- **Slides go on a new branch** (for example, `final-slides`), merged by pull request. Don't commit straight to `main`.
- **Don't change the live server.** The teammate who runs it handles updates; ask in the group chat.
- The website is finished. If something on it looks wrong, tell the squad instead of changing the code the night before.

## 12. Still open (not slide work, just so you know)

- The `https://detechtives.xyz` padlock certificate was being set up on 2026-12-07. If the domain doesn't load, use the IP link above.
- `reports/dallas_map.png` (the README screenshot) still shows the old 2-color map.
- Week 16 checklist items not done yet: a `release/finals` branch, a fresh-clone test and `reports/reporting_gap.md`.
