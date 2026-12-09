# Model notes: De-tech-tives

**Question:** using only what the City of Dallas publishes about each murder, can a model tell which cases stay unsolved?

**Short answer:** no, not meaningfully. The best of three models beats "always guess the majority" by 2.4 percentage points, which is smaller than the test set's margin of error. That is our finding.

## Data and target

- **Source:** `data/case.db`, the City of Dallas OpenData police incidents feed, murders June 2014 to now (built by `src/fetch_city.py`). 1,168 incident records; 1,153 modeled after dropping 15 with no map location.
- **Data as of:** every number in these notes comes from the city feed fetched on 2026-11-11. The feed updates daily (new cases, and status changes on old ones), so a newer fetch gives slightly different counts and scores. The committed files in `reports/` are the record.
- **Target, exact rule:** *unsolved* = the city's `status` is **Open** or **Suspended**. *Solved* = **Clear by Arrest**, **Clear by Exceptional Arrest** or **Closed/Cleared**. 48.0% of modeled cases are unsolved.
  - This follows the FBI-style definition (arrest **or** exceptional clearance counts as solved), not the Washington Post's arrest-only definition.
  - `status` and `ucr_disp` are the answer, so neither is used as a feature.
- **Features (31 after one-hot encoding):** year, month, latitude, longitude, patrol division, premise, weapon, and complainant sex and race. Categories with fewer than 20 cases are grouped as "Other (rare)".
- **Split:** 75% train / 25% test (289 test cases), `random_state=42`.

### Why not the Washington Post file (the supplement's Option A)?

In the Post's own data, **victim age, sex and race are "Unknown" for all 1,567 Dallas cases** (as they are for Kansas City and Phoenix; most other cities are about 99.9% complete). The supplement's code drops rows with unknown age, which leaves **zero** Dallas cases. What remains (date, location, disposition) is a thinner version of what the city feed already has. Numbers: `reports/model_data_checks.csv`.

## Results

| Model | Train | **Test** | Baseline | Test minus baseline |
|---|---|---|---|---|
| Logistic regression | 0.604 | **0.526** | 0.526 | 0.000 |
| Decision tree (depth 4) | 0.571 | **0.550** | 0.526 | +0.024 |
| Neural network (MLP 32-16) | 0.969 | **0.522** | 0.526 | -0.004 |

- **Baseline** = always predict the more common outcome in the test set (here, "solved", 52.6%).
- With 289 test cases, one standard error of accuracy is about 2.9 points, so the tree's +2.4 is within noise.
- The neural network scores 96.9% on training data and 52.2% on test data: it **memorized** the training cases rather than learning a pattern. This is overfitting.

Files: `reports/model_scores.csv`, `reports/feature_importances.csv` (tree), `reports/logistic_coefficients.csv`.

## Three careful sentences

1. **Weapon recorded as a handgun** is associated with a **lower** probability of a case remaining unsolved than "Firearm (Type Not Stated)" in the 2014-2026 Dallas city data (standardized logistic coefficient -0.26; 45.8% vs 55.5% unsolved; test accuracy 0.526 vs baseline 0.526). This is consistent with the national finding that weapon matters, but it may reflect **how much investigators knew when the record was written** (a specific weapon type suggests more information) rather than **the weapon itself**.

2. **Location (latitude and longitude)** carries the most weight in the decision tree (importances 0.37 and 0.19; test accuracy 0.550 vs baseline 0.526). This echoes the Week 10 map, but because the gain over baseline is within noise, it may reflect **neighborhood differences in caseload or witness cooperation** rather than **place itself**, and we do not treat it as a reliable signal.

3. **Taken together, the case details the city publishes** are associated with almost **no** improvement in predicting whether a Dallas murder stays unsolved (best test accuracy 0.550 vs baseline 0.526). Nationally, the **victim-offender relationship** and the circumstances of the killing are among the strongest predictors, and **neither field is in the city feed or in the Post's Dallas file.** Our models cannot find what they were not given, so the weak result likely reflects **missing information** rather than **clearance being random**.

## What we can't claim, and why

- **Nothing here is causal.** Every statement is "associated with". A feature that predicts unsolved cases does not make cases go unsolved.
- **Complainant race appears among the tree's splits** (`race_White`, importance 0.10). With test accuracy at baseline, this is not a reliable signal, and race in this data is likely standing in for neighborhood and case circumstances. We do not interpret it as an effect of race. The city's `comprace`/`compsex` fields describe the **complainant**, which for a murder is usually, but not always, the victim.
- **Reference categories matter.** Each logistic coefficient compares against a dropped category: division CENTRAL, premise "Apartment Complex/Building", weapon "Firearm (Type Not Stated)", sex Female, race Black.
- **Recent cases have had less time to be solved.** We kept year as a feature. The unsolved rate does not climb steadily in recent years (2025: 38%, 2026 so far: 51%), but a 2026 case and a 2015 case are not equally "finished."
- **The city feed is about half the FBI count** (Week 11), so these 1,153 cases are not all Dallas murders. If the missing cases differ systematically, the model would not see it.

## Anticipated cross-examination

The Week 13 cross-examination between squads did not take place in our class, so nothing below was said to us by another squad. These are the two attacks we expect our Week 12 unemployment finding to be most open to, using the supplement's list of legal attacks, with our responses. Numbers: `reports/factor_results.csv` and `reports/factor_side_checks.csv`.

**Attack 1: "Your factor is really a proxy for time."** Clearance fell for decades, and unemployment happened to drift slightly lower over the same years, so any line between them could just be two trends sharing a calendar.

*Our response:* we agree, and our writeup says so. Clearance is strongly correlated with the calendar year (r = -0.65), unemployment only weakly (r = -0.19), and the slope came out positive, the opposite of our hypothesis. The primary model is not significant (p = 0.10, R² = 0.08), and the lag-1 model only just crosses p < 0.05 (p = 0.048, confidence interval touching zero, correlated yearly errors). We report an association only and did not support our hypothesis. Adding a time-trend control is the first follow-up we recommend.

**Attack 2: "An unnamed confounder: detective staffing."** Fewer detectives or heavier caseloads could lower clearance on their own, whatever the economy is doing.

*Our response:* this is plausible, and we cannot test it, because Dallas does not publish homicide-unit staffing or caseload per detective in any of our sources. Murder volume, the closest proxy we have, barely moves with unemployment (r = 0.13). That gap is why tracking investigator staffing and caseload is one of the recommendations on the dashboard's Findings tab.
