"""Share of Dallas murders left open, by complainant sex and by complainant race.

Data source: data/case.db (City of Dallas OpenData police incidents, murders,
June 2014 to now; built by src.fetch_city).

"Left open" uses the same rule as src.predict:
    open = 1  if status is "Open" or "Suspended"
    open = 0  if status is "Clear by Arrest", "Clear by Exceptional Arrest"
              or "Closed/Cleared"
Rows with any other status are left out.

Caveats (also in reports/SOURCES.md):
    - These are the city's COMPLAINANT fields (compsex, comprace). For a
      murder the complainant is usually, but not always, the victim; the
      feed doesn't say which.
    - The Washington Post file can't be used for this: victim age, sex and
      race are "Unknown" for 100% of its Dallas cases (model_data_checks.csv).
    - Aggregate counts only. Categories with fewer than RARE_MIN rows are
      grouped as "Other (rare)", as in src.predict.
    - Differences between groups are associations, not causes. Use the
      moe_95_pts column before comparing two groups.

What it writes:
    reports/dallas_open_share_by_complainant.csv
        group            "all", "complainant_sex" or "complainant_race"
        category         e.g. "Male", "Black", "Other (rare)"
        cases            murders with a known status
        open             of those, Open or Suspended
        open_share       open / cases
        share_of_cases   cases / all cases
        vs_overall_pts   open_share minus the overall open share, in points
        moe_95_pts       approx. 95% margin of error of open_share, in points

How to run (after src.fetch_city):
    .venv/bin/python -m src.demographics
"""

import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd

from src.predict import RARE_MIN, SOLVED_STATUSES, UNSOLVED_STATUSES, lump_rare

DB_PATH = Path("data/case.db")
OUT_PATH = Path("reports/dallas_open_share_by_complainant.csv")

# City column -> the group name in the output.
GROUPS = {"compsex": "complainant_sex", "comprace": "complainant_race"}

COLUMNS = ["group", "category", "cases", "open", "open_share",
           "share_of_cases", "vs_overall_pts", "moe_95_pts"]


def load_cases():
    """Read case.db; keep rows with a known status and add the 0/1 'open' flag."""
    with sqlite3.connect(DB_PATH) as con:
        raw = pd.read_sql("SELECT status, compsex, comprace FROM incidents", con)
    df = raw[raw["status"].isin(UNSOLVED_STATUSES + SOLVED_STATUSES)].copy()
    df["open"] = df["status"].isin(UNSOLVED_STATUSES).astype(int)
    return df


def summarize(df, min_count=RARE_MIN):
    """Return the open-share table (COLUMNS) for everyone, by sex and by race."""
    overall = df["open"].mean()
    parts = [pd.DataFrame({"group": ["all"], "category": ["All murders"],
                           "cases": [len(df)], "open": [df["open"].sum()]})]
    for col, group in GROUPS.items():
        cat = lump_rare(df[col].fillna("Unknown"), min_count)
        t = df.groupby(cat)["open"].agg(cases="count", open="sum").reset_index()
        t = t.rename(columns={col: "category"}).sort_values("cases", ascending=False)
        t.insert(0, "group", group)
        parts.append(t)

    out = pd.concat(parts, ignore_index=True)
    out["open_share"] = (out["open"] / out["cases"]).round(4)
    out["share_of_cases"] = (out["cases"] / len(df)).round(4)
    out["vs_overall_pts"] = (100 * (out["open"] / out["cases"] - overall)).round(1)
    p = out["open"] / out["cases"]
    out["moe_95_pts"] = (100 * 1.96 * np.sqrt(p * (1 - p) / out["cases"])).round(1)
    return out[COLUMNS]


def main():
    """Build the table, print it with its caveats, and save it to reports/."""
    if not DB_PATH.exists():
        raise SystemExit(f"{DB_PATH} not found; run `python -m src.fetch_city` first")

    table = summarize(load_cases())
    print(table.to_string(index=False))
    print("\nopen = status Open or Suspended (same rule as src.predict).")
    print("Complainant is usually, but not always, the victim. WaPo Dallas "
          "demographics are 100% Unknown, so the city feed is the only source.")
    print("Differences are associations, not causes; check moe_95_pts.")

    OUT_PATH.parent.mkdir(exist_ok=True)
    table.to_csv(OUT_PATH, index=False)
    print(f"\nwrote {OUT_PATH} ({len(table)} rows)")


if __name__ == "__main__":
    main()
