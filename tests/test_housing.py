"""Tests for the real estate What-If (src/get_housing.py).

What it checks:
    - reports/home_prices_vs_clearance.csv has its fixed columns, one row
      per year from 1990, and both index columns equal 100 in 1990.
    - kept_pace() never reports negative extra cases and matches a hand
      calculation for one year.

The CSV is committed, so these run without an API key.

How to run (from the repo root):
    .venv/bin/python -m pytest
"""

from pathlib import Path

import pandas as pd
import pytest

from src.get_housing import kept_pace

HOMES_PATH = Path("reports/home_prices_vs_clearance.csv")


@pytest.fixture
def homes():
    if not HOMES_PATH.exists():
        pytest.skip(f"{HOMES_PATH} not found; run src.get_housing first")
    return pd.read_csv(HOMES_PATH)


def test_columns_and_years(homes):
    assert list(homes.columns) == ["year", "home_price_index", "reported", "cleared", "clearance",
                                   "home_index_1990", "clearance_index_1990"]
    assert homes["year"].is_unique and homes["year"].is_monotonic_increasing
    assert homes["year"].iloc[0] == 1990
    assert list(homes["year"]) == list(range(1990, homes["year"].iloc[-1] + 1))


def test_both_lines_start_at_100(homes):
    first = homes.iloc[0]
    assert first["home_index_1990"] == 100.0
    assert first["clearance_index_1990"] == 100.0


def test_kept_pace_matches_hand_calculation(homes):
    """Holding the second-to-last year's rate: extra = one year's shortfall, floored at 0."""
    hold = int(homes["year"].iloc[-2])
    last = homes.iloc[-1]
    rate = homes.set_index("year").loc[hold, "clearance"]
    expected = max(0, round(last["reported"] * rate - last["cleared"]))
    assert kept_pace(homes, hold)["extra_cleared"] == expected


def test_kept_pace_never_negative(homes):
    for hold in homes["year"].iloc[:-1]:
        assert kept_pace(homes, int(hold))["extra_cleared"] >= 0
