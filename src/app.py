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
from src.predict import IMPORTANCES_PATH, SCORES_PATH  # noqa: E402
from src.queries import GAP_PATH  # noqa: E402
from src.series import SERIES_PATH  # noqa: E402

APP_NAME = "Closing the Gap"
MODEL_NOTES_PATH = Path("reports/model_notes.md")
FACTOR_WRITEUP_PATH = Path("reports/factor_writeup.md")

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
# Optional, off by default. Turning it on fires confetti once and gives the
# title an animated rainbow shimmer. It changes no data and no other tab.
CONFETTI_JS = "https://cdn.jsdelivr.net/npm/canvas-confetti@1.9.3/dist/confetti.browser.min.js"

PARTY_CSS = """
<style>
h1 {
  background: linear-gradient(90deg, #ff4d6d, #ffb703, #3ddc97, #4cc9f0, #b388ff, #ff4d6d);
  background-size: 300% 100%;
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent !important;
  animation: party-shimmer 4s linear infinite;
}
@keyframes party-shimmer { to { background-position: 300% 0; } }
@media (prefers-reduced-motion: reduce) { h1 { animation: none; } }
</style>
"""


def fire_confetti():
    """Launch confetti across the whole page (not just inside the component box).

    The component's iframe is same-origin with the app, so the script is added
    to the parent page. Bursts from both sides, then one from the center.
    """
    components.html(f"""
<script>
(function () {{
  const page = window.parent;
  function burst() {{
    if (page.matchMedia && page.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    const c = page.confetti;
    c({{particleCount: 90, angle: 60, spread: 70, origin: {{x: 0, y: 0.7}}}});
    c({{particleCount: 90, angle: 120, spread: 70, origin: {{x: 1, y: 0.7}}}});
    setTimeout(() => c({{particleCount: 140, spread: 110, startVelocity: 45, origin: {{y: 0.45}}}}), 350);
  }}
  if (page.confetti) {{ burst(); return; }}
  const s = page.document.createElement('script');
  s.src = '{CONFETTI_JS}';
  s.onload = burst;
  page.document.head.appendChild(s);
}})();
</script>
""", height=0)


def party_mode():
    """Sidebar toggle. Confetti fires only on the switch from off to on."""
    with st.sidebar:
        on = st.toggle("🎉 Party mode", key="party", help="Confetti and a little sparkle. Off by default.")
    if on:
        st.markdown(PARTY_CSS, unsafe_allow_html=True)
        if not st.session_state.get("party_fired"):
            fire_confetti()
            st.session_state["party_fired"] = True
    else:
        st.session_state["party_fired"] = False


st.set_page_config(page_title=APP_NAME, layout="wide")
party_mode()
st.title(APP_NAME)
st.caption("Why does Dallas solve fewer murders than it used to? · De-tech-tives · ITSS/OPRE 3312 · "
           "Sources: FBI UCR via Murder Accountability Project; Washington Post; City of Dallas OpenData; FRED")

tab_series, tab_map, tab_whatif, tab_model, tab_method = st.tabs(
    ["Series", "Map", "What-If", "Model", "Methodology"])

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
