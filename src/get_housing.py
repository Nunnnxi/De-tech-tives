"""Download Dallas home prices from FRED and line them up with clearance.

This is the "unique data" for the What-If tab: did solving murders keep pace
while Dallas got richer?

What it does:
    1. Calls the FRED API for series ATNHPIUS19124Q: the All-Transactions
       House Price Index for Dallas-Plano-Irving, TX (metropolitan division),
       from the Federal Housing Finance Agency. Quarterly, 1995 Q1 = 100.
    2. Caches the raw JSON to data/fred_dallas_hpi.json. If that file
       exists, the API is NOT called again.
    3. Averages the four quarters of each year into one annual value. Years
       with fewer than 4 quarters (the current year) are left out, so a
       partial year is never compared with a full one.
    4. Joins it to reports/dallas_series.csv (FBI clearance, Week 9) and
       writes reports/home_prices_vs_clearance.csv:
           year, home_price_index, reported, cleared, clearance,
           home_index_1990, clearance_index_1990
       The two *_index_1990 columns rescale each line so 1990 = 100, so
       both fit on one chart.

This file is committed so the dashboard (and anyone checking our numbers)
can read it without an API key.

Your key goes in .env (gitignored):  FRED_API_KEY=...

How to run (from the repo root, after src.series):
    .venv/bin/python -m src.get_housing
To force a fresh download, delete data/fred_dallas_hpi.json first.
"""

import json
import os
from pathlib import Path

import pandas as pd
import requests
from dotenv import load_dotenv

DATA_DIR = Path("data")
RAW_PATH = DATA_DIR / "fred_dallas_hpi.json"
SERIES_PATH = Path("reports/dallas_series.csv")
OUT_PATH = Path("reports/home_prices_vs_clearance.csv")

URL = "https://api.stlouisfed.org/fred/series/observations"
SERIES_ID = "ATNHPIUS19124Q"  # Dallas-Plano-Irving house price index, quarterly
BASE_YEAR = 1990              # both lines are rescaled so this year = 100


def fetch():
    """Return FRED's quarterly observations, from the cache or the API."""
    if RAW_PATH.exists():
        print(f"using cache: {RAW_PATH}")
        return json.loads(RAW_PATH.read_text(encoding="utf-8"))["observations"]

    load_dotenv(".env")
    key = os.environ.get("FRED_API_KEY")
    if not key:
        raise SystemExit("FRED_API_KEY not set. Add it to .env (see .env.example).")

    response = requests.get(URL, params={
        "series_id": SERIES_ID, "api_key": key, "file_type": "json",
    }, timeout=60)
    response.raise_for_status()
    payload = response.json()

    DATA_DIR.mkdir(exist_ok=True)
    RAW_PATH.write_text(json.dumps(payload), encoding="utf-8")
    print(f"downloaded {len(payload['observations'])} quarterly observations -> {RAW_PATH}")
    return payload["observations"]


def to_yearly(observations):
    """Average complete years of quarterly values into one row per year."""
    q = pd.DataFrame(observations)
    q["year"] = q["date"].str[:4].astype(int)
    q["value"] = pd.to_numeric(q["value"], errors="coerce")  # FRED's "." -> NaN
    q = q.dropna(subset=["value"])
    yearly = q.groupby("year")["value"].agg(["mean", "size"])
    complete = yearly[yearly["size"] == 4]                    # drop partial years
    return complete["mean"].round(2).rename("home_price_index").reset_index()


def join_clearance(homes):
    """Join home prices to the FBI clearance series and rescale both to 1990 = 100."""
    series = pd.read_csv(SERIES_PATH)
    merged = homes.merge(series, on="year", how="inner")
    merged = merged[merged["year"] >= BASE_YEAR].reset_index(drop=True)
    base = merged.set_index("year").loc[BASE_YEAR]
    merged["home_index_1990"] = (100 * merged["home_price_index"] / base["home_price_index"]).round(1)
    merged["clearance_index_1990"] = (100 * merged["clearance"] / base["clearance"]).round(1)
    return merged[["year", "home_price_index", "reported", "cleared", "clearance",
                   "home_index_1990", "clearance_index_1990"]]


LAST_FULL_FBI_YEAR = 2024  # 2025 is still being reported to the FBI


def kept_pace(df, hold_year):
    """What if Dallas had held its hold_year clearance rate while home prices kept rising?

    For every year after hold_year: the murders that would have been cleared
    at hold_year's rate, minus the murders actually cleared (never negative).
    Returns a dict with the held rate, the extra cleared cases, the home-price
    growth over the same span, and the years covered.

    This treats clearance as a dial. It describes outcomes, not effort, and
    home prices are context, not a cause.
    """
    d = df.set_index("year")
    rate = d.loc[hold_year, "clearance"]
    after = d.loc[hold_year + 1:]
    extra = (after["reported"] * rate - after["cleared"]).clip(lower=0)
    end = min(LAST_FULL_FBI_YEAR, int(after.index.max())) if len(after) else hold_year
    return {
        "rate": rate,
        "extra_cleared": int(round(extra.sum())),
        "home_growth": d.loc[end, "home_price_index"] / d.loc[hold_year, "home_price_index"],
        "clearance_end": d.loc[end, "clearance"],
        "end_year": end,
        "last_year": int(after.index.max()) if len(after) else hold_year,
    }


def main():
    """Fetch (or load the cache), average by year, join, and write the CSV."""
    if not SERIES_PATH.exists():
        raise SystemExit(f"{SERIES_PATH} not found; run `python -m src.series` first")
    merged = join_clearance(to_yearly(fetch()))
    merged.to_csv(OUT_PATH, index=False)

    first, last = merged.iloc[0], merged.iloc[-1]
    print(f"wrote {OUT_PATH}: {len(merged)} years, {int(first.year)}-{int(last.year)}")
    print(f"home prices {int(first.year)}->{int(last.year)}: x{last.home_price_index / first.home_price_index:.1f}  "
          f"| clearance {first.clearance:.1%} -> {last.clearance:.1%}")


if __name__ == "__main__":
    main()
