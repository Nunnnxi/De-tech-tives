"""Closing the Gap: the De-tech-tives dashboard (Week 14).

What it does:
    Shows the squad's findings in five tabs. It reads ONLY files that earlier
    weeks' scripts wrote to reports/, and computes nothing new except simple
    totals for display. It never calls an API and does not need data/case.db
    or any token, so a fresh clone can run it as soon as reports/ exists.

    Tab          Reads                                            Built by
    Series       reports/dallas_series.csv                        src.series (wk 9)
    Map          reports/dallas_map.html                          src.casemap (wk 10)
    What-If      reports/dallas_series.csv                        src.series (wk 9)
    Model        reports/feature_importances.csv, model_scores.csv,
                 model_notes.md                                   src.predict (wk 13)
    Methodology  reports/dallas_city_vs_fbi.csv, factor_results.csv,
                 factor_writeup.md                                src.queries / src.factor (wk 11-12)

If a file is missing, its tab shows which script to run instead of crashing.

How to run (from the repo root):
    streamlit run src/app.py
Then open http://localhost:8501
"""

import os
import sys
from pathlib import Path

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

# Run from the repo root no matter where streamlit was started, so the
# relative "reports/..." paths below and the src imports both work.
ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
sys.path.insert(0, str(ROOT))

from src.casemap import MAP_PATH  # noqa: E402  (needs sys.path above)
from src.factor import RESULTS_PATH as FACTOR_RESULTS_PATH  # noqa: E402
from src.findings import key_numbers, libraries  # noqa: E402
from src.get_housing import LAST_FULL_FBI_YEAR, OUT_PATH as HOMES_PATH, kept_pace  # noqa: E402
from src.predict import IMPORTANCES_PATH, SCORES_PATH  # noqa: E402
from src.queries import GAP_PATH  # noqa: E402
from src.series import SERIES_PATH  # noqa: E402

APP_NAME = "Closing the Gap"
MODEL_NOTES_PATH = Path("reports/model_notes.md")
FACTOR_WRITEUP_PATH = Path("reports/factor_writeup.md")
SOURCES_DOC_PATH = Path("reports/SOURCES.md")
REPO_URL = "https://github.com/Nunnnxi/De-tech-tives"

# Methodology tab: the cleaning problems we hit and how each was solved.
CLEANING_STEPS = [
    ("The name \"Dallas\" matches four police agencies (TX, GA, NC, OR)",
     "Filtered the FBI file by agency code ORI TXDPD00 (Dallas Police Department) instead of by name",
     "pandas"),
    ("Victim names are in the Washington Post file",
     "Dropped the name columns before anything is saved; analysis is aggregate only", "pandas"),
    ("Download links can break and return a web page instead of data",
     "Checked every download for HTML before saving; cached raw files so sources aren't hit twice",
     "requests"),
    ("The city API returns results in pages, and pages can repeat rows",
     "Paged with a fixed sort order ($order=incidentnum) and cached the raw JSON", "requests"),
    ("Case locations arrive as a nested object a database can't store",
     "Flattened them into latitude and longitude columns", "pandas"),
    ("Service year is stored as text, so years sort and group wrong",
     "Converted to numbers; impossible years go to a quarantine table instead of being deleted",
     "pandas, sqlite3"),
    ("FRED marks missing values with \".\" instead of a blank",
     "Converted with to_numeric(errors=\"coerce\") so they become proper missing values", "pandas"),
    ("Victim age, sex and race are \"Unknown\" for every Dallas case in the Post data",
     "Documented it and built the model on the city feed instead, which has these fields", "pandas"),
    ("The case status column IS the answer the model predicts",
     "Never used status as a feature; a test fails if it ever leaks in", "scikit-learn, pytest"),
    ("Text categories (premise, weapon, division) can't go into a model",
     "One-hot encoded them and grouped categories with fewer than 20 cases as \"Other (rare)\"", "pandas"),
    ("Different sources define \"solved\" and \"murder\" differently",
     "Kept the three definitions separate and labeled every chart with the one it uses", "-"),
]

LIBRARY_ROLES = {
    "pandas": "loading, filtering, joining and reshaping every dataset",
    "numpy": "the math under pandas, statsmodels and scikit-learn",
    "requests": "downloading the FBI, Post, city and FRED data",
    "python-dotenv": "loading each person's private API keys from .env",
    "statsmodels": "the unemployment regressions (OLS)",
    "scikit-learn": "the three models that predict unsolved cases",
    "matplotlib": "the clearance trend chart",
    "folium": "the interactive case map",
    "streamlit": "this dashboard",
    "pytest": "the automated checks that keep every number reproducible",
}

# The Sources tab. Details match reports/SOURCES.md; update both together.
DATA_SOURCES = [
    {
        "name": "FBI homicide and clearance counts (via the Murder Accountability Project)",
        "what": "Yearly murders reported and cleared by the Dallas Police Department (ORI TXDPD00), "
                "from the FBI's Uniform Crime Reports, compiled by the Murder Accountability Project (file UCR65_25).",
        "years": "1965-2025 (2025 is still being reported)",
        "definition": "\"Cleared\" = arrest **or** exceptional clearance (FBI definition).",
        "used_for": "Series, What-If, the unemployment factor analysis",
        "accessed": "2026-11-04",
        "script": "src/get_data.py, src/series.py",
        "links": [("Murder Accountability Project", "https://www.murderdata.org/"),
                  ("Data documentation", "https://www.murderdata.org/p/data-docs.html")],
    },
    {
        "name": "The Washington Post: Unsolved Homicide Database",
        "what": "One row per homicide in 50 large US cities, including 1,567 in Dallas, with location and outcome. "
                "Victim names are removed before we use it. License: CC BY-NC-SA 4.0.",
        "years": "2007-early 2017 (2017 is partial)",
        "definition": "\"Closed by arrest\" = arrest only.",
        "used_for": "Map, FBI-vs-Post comparison",
        "accessed": "2026-11-04",
        "script": "src/get_data.py, src/casemap.py",
        "links": [("Data on GitHub", "https://github.com/washingtonpost/data-homicides")],
    },
    {
        "name": "City of Dallas OpenData: Police Incidents",
        "what": "The Dallas Police Department's public incident feed, filtered to murders. "
                "The city calls it a research copy, filtered for privacy.",
        "years": "June 2014-now (updated daily)",
        "definition": "\"Murder\" = offense contains MURDER or equals HOMICIDE. Solved = status cleared by "
                      "arrest, exceptional arrest, or closed.",
        "used_for": "Model, reporting gap (city feed vs FBI)",
        "accessed": "2026-11-11",
        "script": "src/fetch_city.py, src/queries.py, src/predict.py",
        "links": [("Dataset page", "https://www.dallasopendata.com/Public-Safety/Police-Incidents/qv6i-rri7"),
                  ("API documentation", "https://dev.socrata.com/foundry/www.dallasopendata.com/qv6i-rri7")],
    },
    {
        "name": "FRED: Dallas-Fort Worth unemployment rate",
        "what": "Annual unemployment rate for the Dallas-Fort Worth-Arlington metro area, not seasonally adjusted "
                "(series LAUMT481910000000003A), from the Bureau of Labor Statistics via the Federal Reserve Bank of St. Louis.",
        "years": "1990-2025",
        "definition": "Percent of the labor force unemployed (annual).",
        "used_for": "The factor analysis (Methodology tab)",
        "accessed": "2026-11-18",
        "script": "src/get_fred.py, src/factor.py",
        "links": [("FRED series", "https://fred.stlouisfed.org/series/LAUMT481910000000003A"),
                  ("BLS Local Area Unemployment", "https://www.bls.gov/lau/")],
    },
    {
        "name": "FHFA House Price Index: Dallas-Plano-Irving (via FRED)",
        "what": "How Dallas-area home values changed over time, from the Federal Housing Finance Agency's "
                "All-Transactions House Price Index for the Dallas-Plano-Irving metropolitan division "
                "(series ATNHPIUS19124Q). An index, not dollar prices: 1995 Q1 = 100.",
        "years": "1975-now, quarterly (we average each complete year; we use 1990-2025)",
        "definition": "Home-value index, not a crime measure. Context only.",
        "used_for": "The real estate What-If (\"Dallas got richer\")",
        "accessed": "2026-12-07",
        "script": "src/get_housing.py",
        "links": [("FRED series", "https://fred.stlouisfed.org/series/ATNHPIUS19124Q"),
                  ("FHFA House Price Index", "https://www.fhfa.gov/data/hpi")],
    },
]

# The script that rebuilds each file, for the "missing file" message.
BUILT_BY = {
    SERIES_PATH: "src.series",
    MAP_PATH: "src.casemap",
    IMPORTANCES_PATH: "src.predict",
    SCORES_PATH: "src.predict",
    MODEL_NOTES_PATH: "src.predict (then the notes are written by hand)",
    GAP_PATH: "src.queries",
    HOMES_PATH: "src.get_housing",
    FACTOR_RESULTS_PATH: "src.factor",
    FACTOR_WRITEUP_PATH: "src.factor (then the writeup is written by hand)",
}


def missing(path):
    """Show a friendly warning and return True if a report file isn't there."""
    if Path(path).exists():
        return False
    st.warning(f"`{path}` not found. Run `python -m {BUILT_BY.get(path, 'the week script')}` "
               "from the repo root, then refresh.")
    return True


@st.cache_data
def read_csv(path, **kwargs):
    """Read a CSV once and keep it in memory between clicks."""
    return pd.read_csv(path, **kwargs)


@st.cache_data
def read_text(path):
    """Read a text/HTML/Markdown file once."""
    return Path(path).read_text(encoding="utf-8")


# ---------------------------------------------------------------- Headline banner
# Fixed dark colors so it looks the same in light and dark mode.
BANNER_CSS = """
<style>
.ctg-banner { background: linear-gradient(135deg, #14213D 0%, #1F3A5F 100%); color: #F5F5F5;
  border-left: 6px solid #E07A1F; border-radius: 12px; padding: 18px 22px; margin: 4px 0 18px 0; }
.ctg-banner .lede { font-size: 1.15rem; margin: 0 0 14px 0; line-height: 1.45; }
.ctg-banner .lede b { color: #FFB25B; }
.ctg-stats { display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 12px; }
.ctg-stat { background: rgba(255,255,255,.07); border-radius: 10px; padding: 10px 14px; }
.ctg-stat .num { font-size: 1.7rem; font-weight: 700; color: #FFB25B; line-height: 1.1; }
.ctg-stat .lbl { font-size: .85rem; color: #D9DEE7; margin-top: 4px; }
</style>
"""


# ---------------------------------------------------------------- Pill tabs
# Restyles Streamlit's tabs as rounded buttons; the selected one fills orange.
TAB_NAMES = ["Findings", "Series", "Map", "What-If", "Model", "Methodology", "Sources"]
TAB_ICONS = {"Findings": "🔎", "Series": "📈", "Map": "🗺️", "What-If": "🔀",
             "Model": "🤖", "Methodology": "🧹", "Sources": "📚"}
TABS_CSS = """
<style>
.stTabs [data-baseweb="tab-list"] { gap: 8px; flex-wrap: wrap; border-bottom: none; padding-bottom: 6px; }
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] { display: none; }
.stTabs [data-baseweb="tab"] { height: auto; padding: 8px 18px; border-radius: 999px;
  background: rgba(128,128,128,.12); border: 1px solid rgba(128,128,128,.25);
  transition: background .15s, transform .15s; }
.stTabs [data-baseweb="tab"] p { font-size: 1rem; font-weight: 600; }
.stTabs [data-baseweb="tab"]:hover { background: rgba(224,122,31,.18); transform: translateY(-1px); }
.stTabs [aria-selected="true"] { background: #E07A1F; border-color: #E07A1F;
  box-shadow: 0 2px 8px rgba(224,122,31,.35); }
.stTabs [aria-selected="true"] p { color: #FFFFFF; }
</style>
"""


def headline_banner(k):
    """The one-sentence hook plus four numbers, each read from a report file."""
    stats = [
        (f"{k['clearance_1960s']:.0%} → {k['clearance_2020s']:.0%}",
         f"murders cleared, {k['first_decade_years']} vs {k['last_decade_years']} (FBI)"),
        (f"{k['uncleared_total']:,}",
         f"murders reported but not cleared, {k['uncleared_since']}-{k['uncleared_through']}"),
        (f"{k['city_share_of_fbi']:.0%}",
         f"of FBI-reported murders appear in the city's public feed ({k['gap_first_year']}-{k['gap_last_year']})"),
        (f"{k['wapo_unknown_race']:.0%}",
         f"of {k['wapo_cases']:,} Washington Post Dallas cases list victim age, sex and race as \"Unknown\""),
    ]
    tiles = "".join(f'<div class="ctg-stat"><div class="num">{n}</div><div class="lbl">{l}</div></div>'
                    for n, l in stats)
    st.markdown(BANNER_CSS + f"""
<div class="ctg-banner">
  <p class="lede">Dallas solves a smaller share of murders than it used to, and the public data is
  <b>too incomplete to explain why</b>. We document where the data has gaps, and what Dallas could
  track differently to close them.</p>
  <div class="ctg-stats">{tiles}</div>
</div>""", unsafe_allow_html=True)


st.set_page_config(page_title=APP_NAME, layout="wide")
st.title(APP_NAME)
st.caption("Why does Dallas solve fewer murders than it used to? · De-tech-tives · ITSS/OPRE 3312 · "
           "Sources: FBI UCR via Murder Accountability Project; Washington Post; City of Dallas OpenData; FRED")

try:
    K = key_numbers()
except FileNotFoundError as err:  # a report file hasn't been built on this machine
    K = None
    st.warning(f"Headline numbers unavailable: {err}. Run the week scripts listed in the README.")
if K:
    headline_banner(K)

st.markdown(TABS_CSS, unsafe_allow_html=True)
tab_findings, tab_series, tab_map, tab_whatif, tab_model, tab_method, tab_sources = st.tabs(
    [f"{TAB_ICONS[name]} {name}" for name in TAB_NAMES])

# ---------------------------------------------------------------- Findings
with tab_findings:
    if K:
        st.header("If Dallas tracked these things differently, the homicide rate would be easier to lower")
        st.markdown(
            "Researchers have argued that solving more murders can deter future ones; **we did not test that.** "
            "What our data does show is that the public record is too incomplete to tell *why* clearance fell. "
            "Each recommendation below comes from a gap we found, and each is stated as an association, "
            "not a cause.")

        recs = [
            ("1. Publish one reconciled murder count",
             f"The city's public incident feed shows only **{K['city_share_of_fbi']:.1%}** of the murders Dallas "
             f"reported to the FBI for {K['gap_first_year']}-{K['gap_last_year']} (2020: **{K['city_2020']}** vs "
             f"**{K['fbi_2020']}**). A city can't measure progress on a number it publishes two ways.",
             "**Track:** a public year-by-year crosswalk from incident records to FBI submissions, with the reason "
             "for every record that differs (privacy filter, reclassified, multiple victims)."),
            ("2. Record why and between whom each killing happened",
             f"Nationally, the victim-offender relationship and the circumstances are among the strongest "
             f"predictors of whether a murder is solved. Dallas publishes neither. Our best model scored "
             f"**{K['model_best_test']:.1%}** against a **{K['model_baseline']:.1%}** guess-the-majority baseline: "
             "the published fields can't tell solved from unsolved.",
             "**Track:** circumstance and relationship categories in the public feed (aggregate only), so "
             "investigators and researchers can see which kinds of cases go unsolved."),
            ("3. Report arrests and exceptional clearances separately, by the year of the murder",
             f"FBI counts mix both kinds of clearance and credit them to the year they happen, even for older "
             f"murders. That's how 2017 shows **{K['clearance_2017']:.1%}** and 2018 shows "
             f"**{K['clearance_2018']:.1%}**, a swing that looks more like a reporting change than a policing change.",
             "**Track:** for each year's murders, the share solved within 1, 2 and 5 years, with arrests and "
             "exceptional clearances in separate columns."),
            ("4. Put resources where the caseload is",
             f"The southern half of the city had **{K['south_share_of_cases']:.0%}** of the Washington Post's "
             f"{K['wapo_cases']:,} Dallas cases, but the share left open was similar everywhere "
             f"(**{K['open_share_min']:.0%}-{K['open_share_max']:.0%}** by area, **{K['open_share_citywide']:.0%}** "
             "citywide). The south has more unsolved cases mainly because it has more cases.",
             "**Track:** detective caseload per division, so staffing can follow the volume of cases."),
            ("5. Fill in the demographic fields",
             f"Victim age, sex and race are \"Unknown\" for **{K['wapo_unknown_race']:.0%}** of Dallas cases in "
             "the Washington Post data, unlike most other large cities. Disparities in who gets justice can't "
             "be studied without them.",
             "**Track:** complete victim demographics in published, aggregate data."),
            ("6. Look past the economy",
             f"We pre-registered that higher unemployment would go with lower clearance. It didn't (coef "
             f"{K['unemployment_coef']:+.3f}, p = {K['unemployment_p']:.2f}, R² = {K['unemployment_r2']:.2f}). "
             "The decline is a decades-long trend the economy doesn't explain.",
             "**Track:** investigator staffing and caseload per homicide, the next factor worth testing."),
        ]
        for title, finding, action in recs:
            with st.container(border=True):
                st.subheader(title)
                st.markdown(finding)
                st.markdown(action)

        left, right = st.columns(2)
        with left:
            st.subheader("How this dashboard can be used")
            st.markdown(
                "- **City council and police leadership:** see the reporting gap and where caseload "
                "concentrates before setting budgets.\n"
                "- **Journalists:** check any Dallas clearance number against its source, with the definition "
                "it uses.\n"
                "- **Researchers:** start from cleaned, documented data and code that rebuilds every number.\n"
                "- **Residents:** see how often murders in their city are solved, in plain language.\n"
                "- **Students:** a worked example of auditing public data instead of trusting it.")
        with right:
            st.subheader("Room for further research")
            st.markdown(
                "- **Staffing:** test detectives per homicide against clearance, the factor our data points to next.\n"
                "- **Control for time:** use year-to-year changes so the long downward trend can't drive results.\n"
                "- **Reclassification:** pull assault and death-investigation records to see if \"missing\" "
                "murders were coded as something else.\n"
                "- **Clearance by case age:** follow each year's murders forward instead of counting by "
                "clearance year.\n"
                "- **Rates, not dots:** combine case locations with Census population for per-resident rates.\n"
                "- **After 2017:** extend the map with the city feed, labeled as the partial record it is.")

        st.caption("Aggregate analysis only. No victim names are used anywhere. Every number above is read from "
                   "a file in reports/ that our scripts rebuild from the original sources (see the Sources tab).")

# ---------------------------------------------------------------- Series
with tab_series:
    st.header("Dallas homicide clearance, 1965-2025")
    if not missing(SERIES_PATH):
        s = read_csv(SERIES_PATH)

        lo, hi = int(s["year"].min()), int(s["year"].max())
        years = st.slider("Years", lo, hi, (lo, hi))
        view = s[s["year"].between(*years)].copy()
        view["Clearance (%)"] = view["clearance"] * 100

        c1, c2, c3 = st.columns(3)
        c1.metric("Murders reported", f"{int(view['reported'].sum()):,}")
        c2.metric("Not cleared (reported minus cleared)",
                  f"{int((view['reported'] - view['cleared']).sum()):,}")
        worst = view.loc[view["clearance"].idxmin()]
        c3.metric("Lowest clearance year", f"{int(worst['year'])}: {worst['clearance']:.1%}")

        st.line_chart(view, x="year", y="Clearance (%)",
                      y_label="Clearance (%), FBI definition", x_label="Year")
        st.caption("FBI \"cleared\" = arrest **or** exceptional clearance. A clearance counts in the year "
                   "it happens, even for an older murder. 2025 is still being reported (partial year).")
        st.markdown(
            "**Suspicious years:** **2017** jumps to 79.6%, then **2018** falls to a record-low 39.9%. "
            "A one-year swing that large is more consistent with a change in how clearances were "
            "reported than with a change in policing. See the Methodology tab.")
        st.download_button("Download the series (CSV)", s.to_csv(index=False), "dallas_series.csv")

# ---------------------------------------------------------------- Map
with tab_map:
    st.header("Every Washington Post Dallas homicide, 2007-2017")
    if not missing(MAP_PATH):
        components.html(read_text(MAP_PATH), height=600, scrolling=False)
        st.caption("1,567 cases, one dot each. Orange = open / no arrest (676). Green = closed by arrest (813). "
                   "Gray = closed without arrest (78), so green always means someone was arrested. "
                   "Washington Post definition (arrest-based), not the FBI's. "
                   "No popups, for privacy. Source: Washington Post Unsolved Homicide Database.")

# ---------------------------------------------------------------- What-If
with tab_whatif:
    st.header("What if Dallas had held a different clearance rate?")
    if not missing(SERIES_PATH):
        s = read_csv(SERIES_PATH)
        rate = st.slider("Counterfactual clearance (%)", 30, 90, 62)
        lo, hi = int(s["year"].min()), int(s["year"].max())
        span = st.slider("Apply to years", lo, hi, (lo, hi), key="whatif_years")

        cf = s[s["year"].between(*span)].copy()
        cf["cf_cleared"] = cf["reported"] * rate / 100
        extra = (cf["cf_cleared"] - cf["cleared"]).clip(lower=0)
        st.metric(f"Additional cases that would have been cleared, {span[0]}-{span[1]}",
                  f"{int(extra.sum()):,}")
        st.info(
            "**This is a model, not a promise.** It treats the clearance rate as a dial and assumes "
            "nothing else changes. It describes what the **outcomes** would have been if the rates had "
            "matched, not that anyone should have tried harder. Each case behind these numbers is a "
            "family still waiting for an answer.")

    # -------- Real estate: the unique data
    st.divider()
    st.header("Dallas got richer. Solving murders didn't keep up.")
    if not missing(HOMES_PATH):
        h = read_csv(HOMES_PATH)
        full = h[h["year"] <= LAST_FULL_FBI_YEAR]
        first, last = full.iloc[0], full.iloc[-1]
        st.markdown(
            f"From {int(first.year)} to {int(last.year)}, Dallas-area home values grew "
            f"**{last.home_price_index / first.home_price_index:.1f}×**, while the share of murders "
            f"Dallas police cleared fell from **{first.clearance:.0%}** to **{last.clearance:.0%}**.")

        chart = h.rename(columns={"home_index_1990": "Home values",
                                  "clearance_index_1990": "Murders cleared (%)"})
        st.line_chart(chart, x="year", y=["Home values", "Murders cleared (%)"],
                      x_label="Year", y_label="Index, 1990 = 100", color=["#1F3A5F", "#E07A1F"])
        st.caption("Both lines are rescaled so 1990 = 100. Home values: FHFA All-Transactions House Price "
                   "Index, Dallas-Plano-Irving (via FRED), yearly average of four quarters. Clearance: FBI "
                   "definition (arrest or exceptional). 2025 is still being reported to the FBI.")

        st.subheader("What if solving murders had held steady while the city boomed?")
        years = h["year"].tolist()
        hold = st.select_slider("Hold Dallas's clearance rate at its level in", options=years[:-1],
                                value=int(first.year), key="homes_hold_year")
        r = kept_pace(h, hold)
        c1, c2, c3 = st.columns(3)
        c1.metric(f"Clearance rate in {hold}", f"{r['rate']:.0%}",
                  f"{(r['clearance_end'] - r['rate']) * 100:+.0f} pts by {r['end_year']}",
                  delta_color="normal")
        c2.metric(f"Home values, {hold}-{r['end_year']}", f"×{r['home_growth']:.1f}")
        c3.metric(f"More murders cleared, {hold + 1}-{r['last_year']}", f"{r['extra_cleared']:,}")
        st.info(
            "**Home prices are context, not a cause.** Both lines changed steadily over the same decades, "
            "so they move together whatever the reason (the same time trend we found with unemployment). "
            "This shows what the outcomes would have been if Dallas had kept its earlier clearance rate. It "
            "does not say rising home values lowered clearance, or that anyone tried less hard. The index "
            "covers the whole Dallas metro division, not individual neighborhoods.")

# ---------------------------------------------------------------- Model
with tab_model:
    st.header("Can the published case details predict which murders stay unsolved?")
    if not missing(SCORES_PATH):
        scores = read_csv(SCORES_PATH)
        st.dataframe(scores, hide_index=True)
        st.caption("Test accuracy vs the baseline of always guessing the more common outcome. "
                   "City of Dallas police incidents, 2014-now. Unsolved = status Open or Suspended.")
    if not missing(IMPORTANCES_PATH):
        imp = read_csv(IMPORTANCES_PATH, index_col=0).squeeze("columns")
        st.subheader("Decision-tree feature importances (top 10)")
        st.bar_chart(imp.head(10), horizontal=True, x_label="Importance")
        st.caption("Importance = how much the tree relied on a feature. With test accuracy within "
                   "noise of the baseline, none of these is a reliable predictor.")
    if not missing(MODEL_NOTES_PATH):
        with st.expander("Model notes: findings, limitations, cross-examination", expanded=True):
            st.markdown(read_text(MODEL_NOTES_PATH))

# ---------------------------------------------------------------- Methodology
with tab_method:
    st.header("Methodology")
    st.markdown(
        "**Three definitions, never mixed:**\n"
        "- **FBI \"cleared\"** = arrest **or** exceptional clearance. Used in Series and What-If.\n"
        "- **Washington Post \"closed by arrest\"** = arrest only. Used in the Map.\n"
        "- **City feed \"murder\"** = `offincident` contains MURDER or equals HOMICIDE. Used in the Model "
        "and the reporting gap below.")

    st.subheader("How we cleaned the data: problems we found and how we solved them")
    st.dataframe(pd.DataFrame(CLEANING_STEPS, columns=["Problem in the raw data", "What we did", "Library"]),
                 hide_index=True, width="stretch")
    st.caption("Each step is a script in src/ with tests in tests/. Raw files are cached in data/ and never edited "
               "by hand; the cleaned outputs are committed in reports/.")

    st.subheader("Reporting gap: the city's public feed vs what Dallas reported to the FBI")
    if not missing(GAP_PATH):
        gap = read_csv(GAP_PATH)
        st.dataframe(gap, hide_index=True)
        st.caption("For the full years 2015-2024 the public feed shows about half (51.5%) of the FBI "
                   "count. Documented, not \"fixed\" by scaling.")

    st.subheader("The factor we tested: unemployment")
    if not missing(FACTOR_RESULTS_PATH):
        st.dataframe(read_csv(FACTOR_RESULTS_PATH), hide_index=True)
    if not missing(FACTOR_WRITEUP_PATH):
        with st.expander("Full factor writeup"):
            st.markdown(read_text(FACTOR_WRITEUP_PATH))

# ---------------------------------------------------------------- Sources
with tab_sources:
    st.header("Data sources")
    st.markdown("Every number on this site comes from one of these public sources, downloaded and processed "
                "by a script in our repository. Click through to see the original data.")

    for src in DATA_SOURCES:
        with st.container(border=True):
            st.subheader(src["name"])
            st.markdown(src["what"])
            st.markdown(
                f"- **Years:** {src['years']}\n"
                f"- **\"Solved\" or \"murder\" means:** {src['definition']}\n"
                f"- **Used for:** {src['used_for']}\n"
                f"- **Accessed:** {src['accessed']}  ·  **Our script:** `{src['script']}`")
            cols = st.columns(len(src["links"]))
            for col, (label, url) in zip(cols, src["links"]):
                col.link_button(label, url, width="stretch")

    st.subheader("Map tiles")
    st.markdown("Basemap: Esri World Light Gray Canvas (Tiles © Esri; Esri, DeLorme, NAVTEQ), "
                "drawn with [Folium](https://python-visualization.github.io/folium/).")

    st.subheader("Libraries we used")
    lib_rows = [(name, version, LIBRARY_ROLES.get(name, "")) for name, version in libraries()]
    st.dataframe(pd.DataFrame(lib_rows, columns=["Library", "Version", "What we used it for"]),
                 hide_index=True, width="stretch")
    st.caption("Versions are read from requirements.txt, so `pip install -r requirements.txt` "
               "reproduces this exact setup. Python's built-in sqlite3 holds the city feed in data/case.db.")

    st.subheader("Reproduce everything")
    st.markdown("All code, outputs and step-by-step rebuild instructions are in our repository. "
                "Raw downloads are not committed; each script fetches them fresh.")
    st.link_button("View the code on GitHub", REPO_URL)
    if Path(SOURCES_DOC_PATH).exists():
        with st.expander("Full source notes (reports/SOURCES.md)"):
            st.markdown(read_text(SOURCES_DOC_PATH))
