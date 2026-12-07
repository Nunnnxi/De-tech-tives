"""Headline numbers for the dashboard, read from committed files in reports/.

Nothing here is new analysis: every value is looked up in a CSV that an
earlier week's script wrote, so each number on the Findings tab traces back
to a file (and from there to the original source).

    key_numbers()   -> dict of headline values (see the keys below)
    libraries()     -> list of (package, version) from requirements.txt

Used by src/app.py. Run on its own to print the values:
    .venv/bin/python -m src.findings
"""

from pathlib import Path

import pandas as pd

REPORTS = Path("reports")
REQUIREMENTS = Path("requirements.txt")


def key_numbers():
    """Look up every headline number in its report file."""
    decade = pd.read_csv(REPORTS / "dallas_unsolved_by_decade.csv").set_index("decade")
    pile = pd.read_csv(REPORTS / "dallas_unsolved_pile.csv")
    gap = pd.read_csv(REPORTS / "dallas_city_vs_fbi.csv")
    area = pd.read_csv(REPORTS / "dallas_open_share_by_area.csv")
    scores = pd.read_csv(REPORTS / "model_scores.csv").set_index("model")
    checks = pd.read_csv(REPORTS / "model_data_checks.csv").set_index("check")
    factor = pd.read_csv(REPORTS / "factor_results.csv").set_index("model")
    series = pd.read_csv(REPORTS / "dallas_series.csv").set_index("year")

    full = gap[gap["note"].isna() | (gap["note"] == "")]  # years complete in both sources
    quads = area[area["grid"] == "2x2"].set_index("area")
    south = quads.loc[["southeast", "southwest"]]
    citywide = area[area["area"] == "citywide"].iloc[0]
    best = scores["test"].idxmax()

    return {
        # Week 9: the decline
        "clearance_1960s": decade.loc[1960, "clearance"],
        "clearance_2020s": decade.loc[2020, "clearance"],
        "first_decade_years": f"{series.index.min()}-1969",
        "last_decade_years": f"2020-{series.index.max()}",
        "uncleared_total": int(pile["cumulative_unsolved"].iloc[-1]),
        "uncleared_since": int(pile["year"].iloc[0]),
        "uncleared_through": int(pile["year"].iloc[-1]),
        "clearance_2017": series.loc[2017, "clearance"],
        "clearance_2018": series.loc[2018, "clearance"],
        # Week 11: the reporting gap
        "city_share_of_fbi": full["city_murders"].sum() / full["fbi_reported"].sum(),
        "gap_first_year": int(full["year"].min()),
        "gap_last_year": int(full["year"].max()),
        "city_2020": int(gap.set_index("year").loc[2020, "city_murders"]),
        "fbi_2020": int(gap.set_index("year").loc[2020, "fbi_reported"]),
        # Week 10: geography (Washington Post, 2007-2017)
        "wapo_cases": int(citywide["cases"]),
        "south_share_of_cases": south["cases"].sum() / citywide["cases"],
        "open_share_citywide": citywide["open_share"],
        "open_share_min": area.loc[area["grid"] == "3x3", "open_share"].min(),
        "open_share_max": area.loc[area["grid"] == "3x3", "open_share"].max(),
        # Week 12: the factor
        "unemployment_coef": factor.loc["primary", "coef"],
        "unemployment_p": factor.loc["primary", "p_value"],
        "unemployment_r2": factor.loc["primary", "r_squared"],
        # Week 13: the model and the missing fields
        "model_best_name": best,
        "model_best_test": scores.loc[best, "test"],
        "model_baseline": scores.loc[best, "baseline"],
        "wapo_unknown_age": checks.loc["wapo victim_age unknown share", "value"],
        "wapo_unknown_race": checks.loc["wapo victim_race unknown share", "value"],
    }


def libraries():
    """(package, version) pairs for the libraries we import, from requirements.txt."""
    wanted = ["pandas", "numpy", "requests", "python-dotenv", "statsmodels",
              "scikit-learn", "matplotlib", "folium", "streamlit", "pytest"]
    pins = {}
    for line in REQUIREMENTS.read_text(encoding="utf-8").splitlines():
        if "==" in line:
            name, version = line.strip().split("==", 1)
            pins[name.lower()] = version
    return [(name, pins.get(name, "")) for name in wanted]


if __name__ == "__main__":
    for key, value in key_numbers().items():
        print(f"{key:24s} {value}")
    print()
    for name, version in libraries():
        print(f"{name:16s} {version}")
