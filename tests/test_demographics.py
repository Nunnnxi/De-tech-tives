"""Tests for src.demographics (open share by complainant sex and race).

What it checks:
    - summarize() uses the predict.py "open" rule, groups rare categories,
      and each group's counts add up to the total (on a small made-up table,
      so it runs without data/case.db).
    - The committed CSV has its fixed columns, no tiny categories, and
      consistent totals.

How to run (from the repo root):
    .venv/bin/python -m pytest
"""

from pathlib import Path

import pandas as pd
import pytest

from src.demographics import COLUMNS, OUT_PATH, summarize


def toy_cases():
    """30 made-up rows: 20 Male / 10 Female; one race with only 2 rows."""
    return pd.DataFrame({
        "compsex": ["Male"] * 20 + ["Female"] * 10,
        "comprace": ["Black"] * 18 + ["White"] * 10 + ["Asian"] * 2,
        "open": [1] * 10 + [0] * 10 + [1] * 3 + [0] * 7,
    })


def test_summarize_counts_and_shares():
    t = summarize(toy_cases(), min_count=5)
    assert list(t.columns) == COLUMNS
    overall = t[t["group"] == "all"].iloc[0]
    assert overall["cases"] == 30 and overall["open"] == 13
    male = t[(t["group"] == "complainant_sex") & (t["category"] == "Male")].iloc[0]
    assert male["open_share"] == pytest.approx(0.5)
    for group in ("complainant_sex", "complainant_race"):
        assert t.loc[t["group"] == group, "cases"].sum() == 30


def test_rare_categories_are_grouped():
    races = summarize(toy_cases(), min_count=5).query("group == 'complainant_race'")
    assert "Asian" not in set(races["category"])
    assert "Other (rare)" in set(races["category"])


def test_committed_csv():
    if not Path(OUT_PATH).exists():
        pytest.skip(f"{OUT_PATH} not found; run src.demographics first")
    t = pd.read_csv(OUT_PATH)
    assert list(t.columns) == COLUMNS
    total = t.loc[t["group"] == "all", "cases"].item()
    for group in ("complainant_sex", "complainant_race"):
        g = t[t["group"] == group]
        assert g["cases"].sum() == total
        assert (g.loc[g["category"] != "Other (rare)", "cases"] >= 20).all()
    assert t["open_share"].between(0, 1).all()
