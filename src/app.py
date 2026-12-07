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

import json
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
]

# The script that rebuilds each file, for the "missing file" message.
BUILT_BY = {
    SERIES_PATH: "src.series",
    MAP_PATH: "src.casemap",
    IMPORTANCES_PATH: "src.predict",
    SCORES_PATH: "src.predict",
    MODEL_NOTES_PATH: "src.predict (then the notes are written by hand)",
    GAP_PATH: "src.queries",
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


# ---------------------------------------------------------------- Party mode
# Optional, off by default, for showing off what Streamlit can do. It changes
# no data, chart or tab: everything sits behind or around the content, and
# the confetti canvas ignores clicks, so the map and sliders still work.
#
#   Fun         one big confetti burst
#   Party       + continuous confetti rain
#   MAXIMUM 🪩  + fireworks and emoji confetti
#
# Switching on also fires Streamlit's own st.balloons() and a st.toast().
# Viewers with "reduce motion" turned on get no animation.
CONFETTI_JS = "https://cdn.jsdelivr.net/npm/canvas-confetti@1.9.3/dist/confetti.browser.min.js"

PARTY_LEVELS = {
    #  name           burst  rain-every(ms)  rain-pieces  fireworks  emoji
    "Fun":          dict(burst=100, every=0, rain=0, fireworks=False, emoji=False),
    "Party":        dict(burst=140, every=1100, rain=18, fireworks=False, emoji=True),
    "MAXIMUM 🪩":   dict(burst=200, every=550, rain=30, fireworks=True, emoji=True),
}

PARTY_CSS = """
<style>
/* Rainbow shimmering title with bouncing party emoji */
h1 {
  background: linear-gradient(90deg, #ff4d6d, #ffb703, #3ddc97, #4cc9f0, #b388ff, #ff4d6d);
  background-size: 300% 100%;
  -webkit-background-clip: text; background-clip: text;
  color: transparent !important;
  animation: party-shimmer 3s linear infinite;
}
h1::after {
  content: " 🎉🥳🎊";
  display: inline-block;
  color: #ffb703 !important;           /* the title's own text is transparent */
  -webkit-text-fill-color: #ffb703;
  animation: party-bounce .6s ease-in-out infinite alternate;
}
/* Disco lighting: a soft color-shifting glow behind the page */
.stApp {
  background-image: linear-gradient(120deg,
    rgba(255, 77, 109, .14), rgba(255, 183, 3, .12), rgba(61, 220, 151, .12),
    rgba(76, 201, 240, .14), rgba(179, 136, 255, .14), rgba(255, 77, 109, .14));
  background-size: 400% 400%;
  animation: party-disco 10s ease infinite;
}
/* Glowing number cards and selected tab */
[data-testid="stMetric"] {
  border-radius: 12px; padding: 8px 12px;
  animation: party-glow 2.4s ease-in-out infinite;
}
button[data-baseweb="tab"][aria-selected="true"] { text-shadow: 0 0 10px rgba(255, 183, 3, .9); }
[data-testid="stSidebar"] { border-right: 3px solid; border-image: linear-gradient(#ff4d6d, #ffb703, #3ddc97, #4cc9f0, #b388ff) 1; }

@keyframes party-shimmer { to { background-position: 300% 0; } }
@keyframes party-bounce  { from { transform: translateY(0) rotate(-8deg); } to { transform: translateY(-8px) rotate(8deg); } }
@keyframes party-disco   { 0% { background-position: 0% 50%; } 50% { background-position: 100% 50%; } 100% { background-position: 0% 50%; } }
@keyframes party-glow {
  0%, 100% { box-shadow: 0 0 0 2px rgba(255, 77, 109, .6), 0 0 18px rgba(255, 77, 109, .35); }
  33%      { box-shadow: 0 0 0 2px rgba(76, 201, 240, .6), 0 0 18px rgba(76, 201, 240, .35); }
  66%      { box-shadow: 0 0 0 2px rgba(255, 183, 3, .6),  0 0 18px rgba(255, 183, 3, .35); }
}
@media (prefers-reduced-motion: reduce) {
  h1, h1::after, .stApp, [data-testid="stMetric"] { animation: none !important; }
}
</style>
"""

# Runs in the app's own page (not the component's tiny iframe), so the
# effects cover the whole screen and keep looping after the iframe is gone.
PARTY_ENGINE_JS = """
window.partyEngine = window.partyEngine || (function () {
  let timer = null, ready = null;
  const COLORS = ['#ff4d6d', '#ffb703', '#3ddc97', '#4cc9f0', '#b388ff', '#ffffff'];
  const reduced = () => window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  function lib() {
    if (!ready) ready = new Promise(function (resolve) {
      if (window.confetti) return resolve();
      const s = document.createElement('script');
      s.src = '__CONFETTI_JS__'; s.onload = resolve; document.head.appendChild(s);
    });
    return ready;
  }
  function burst(n) {
    confetti({particleCount: n, angle: 60, spread: 75, origin: {x: 0, y: 0.75}, colors: COLORS});
    confetti({particleCount: n, angle: 120, spread: 75, origin: {x: 1, y: 0.75}, colors: COLORS});
    setTimeout(function () {
      confetti({particleCount: Math.round(n * 1.5), spread: 140, startVelocity: 50, origin: {y: 0.45}, colors: COLORS});
    }, 350);
  }
  function emoji() {
    let shapes;
    try { shapes = ['🎉', '🥳', '🎊', '✨', '🪩', '🎈'].map(function (t) { return confetti.shapeFromText({text: t, scalar: 2.2}); }); }
    catch (e) { return; }
    confetti({shapes: shapes, scalar: 2.2, particleCount: 28, spread: 160, startVelocity: 38, ticks: 220,
              origin: {x: 0.2 + Math.random() * 0.6, y: 0.55}});
  }
  function firework() {
    confetti({particleCount: 80, spread: 360, startVelocity: 26, ticks: 80, gravity: 0.9, colors: COLORS,
              origin: {x: 0.1 + Math.random() * 0.8, y: 0.1 + Math.random() * 0.35}});
  }
  function rain(n) {
    confetti({particleCount: n, angle: 270, spread: 50, startVelocity: 8, gravity: 0.55, ticks: 320,
              drift: Math.random() - 0.5, scalar: 0.9, colors: COLORS,
              origin: {x: Math.random(), y: -0.08}});
  }
  function stop() {
    if (timer) clearInterval(timer);
    timer = null;
    if (window.confetti) window.confetti.reset();
  }
  function start(cfg) {
    stop();
    if (reduced()) return;
    lib().then(function () {
      burst(cfg.burst);
      if (cfg.emoji) setTimeout(emoji, 700);
      if (cfg.fireworks) { setTimeout(firework, 900); setTimeout(firework, 1300); }
      if (cfg.every) timer = setInterval(function () {
        if (document.hidden) return;          // don't party in a background tab
        rain(cfg.rain);
        if (cfg.fireworks && Math.random() < 0.45) firework();
        if (cfg.emoji && Math.random() < 0.2) emoji();
      }, cfg.every);
    });
  }
  return {start: start, stop: stop};
})();
""".replace("__CONFETTI_JS__", CONFETTI_JS)


def run_party_js(command):
    """Install the party engine in the app's page (once) and run one command.

    components.html renders in an iframe that is same-origin with the app, so
    it can add a <script> to the parent page. The engine then lives there.
    """
    components.html(f"""
<script>
(function () {{
  const page = window.parent, doc = page.document;
  if (!doc.getElementById('party-engine')) {{
    const s = doc.createElement('script');
    s.id = 'party-engine';
    s.textContent = {json.dumps(PARTY_ENGINE_JS)};
    doc.head.appendChild(s);
  }}
  {command}
}})();
</script>
""", height=0)


def party_mode():
    """Sidebar toggle + level. Effects start/stop only when the setting changes."""
    with st.sidebar:
        on = st.toggle("🎉 Party mode", key="party", help="Confetti, balloons and disco lights. Off by default.")
        level = None
        if on:
            level = st.select_slider("Party level", options=list(PARTY_LEVELS), value="Party", key="party_level")
            st.caption("🪩 The party is ON. Flip the switch off to stop it.")

    running = st.session_state.get("party_running")  # the level currently playing, or None
    if on:
        st.markdown(PARTY_CSS, unsafe_allow_html=True)
        if running != level:
            run_party_js(f"page.partyEngine.start({json.dumps(PARTY_LEVELS[level])});")
            if running is None:  # just switched on: Streamlit's own effects too
                st.balloons()
                st.toast("Party mode ON!", icon="🥳")
            st.session_state["party_running"] = level
    elif running is not None:
        run_party_js("page.partyEngine.stop();")
        st.session_state["party_running"] = None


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
party_mode()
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

tab_findings, tab_series, tab_map, tab_whatif, tab_model, tab_method, tab_sources = st.tabs(
    ["Findings", "Series", "Map", "What-If", "Model", "Methodology", "Sources"])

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
        st.caption("1,567 cases, one dot each. Orange = open / no arrest (676). Green = closed, by arrest "
                   "or without arrest. Washington Post definition (arrest-based), not the FBI's. "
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
