"""Tests for the Week 13 model outputs.

What it checks:
    - No leakage: status / ucr_disp never appear as features.
    - feature_importances.csv is in the shape Week 14's Model tab reads.
    - model_scores.csv has the three models and a baseline, and no test
      score is suspiciously high (a sign the target leaked into X).

Files that haven't been built yet make the test SKIP, not fail.

How to run (from the repo root):
    .venv/bin/python -m pytest
"""

from pathlib import Path

import pandas as pd
import pytest

IMPORTANCES_PATH = Path("reports/feature_importances.csv")
SCORES_PATH = Path("reports/model_scores.csv")
DB_PATH = Path("data/case.db")


def load_or_skip(path, **kwargs):
    """Read a CSV, or skip the calling test if it hasn't been built yet."""
    if not path.exists():
        pytest.skip(f"{path} not found; run src.predict first")
    return pd.read_csv(path, **kwargs)


def test_no_target_leakage_in_features():
    """The answer columns must never be used as features."""
    if not DB_PATH.exists():
        pytest.skip(f"{DB_PATH} not found; run src.fetch_city first")
    from src.predict import feature_table, load_cases
    cases, _ = load_cases()
    X, y = feature_table(cases)
    leaky = [c for c in X.columns if c.startswith(("status", "ucr_disp", "unsolved"))]
    assert leaky == []
    assert len(X) == len(y)


def test_importances_shape_for_dashboard():
    """Week 14 reads this with index_col=0 and plots the top 10."""
    imp = load_or_skip(IMPORTANCES_PATH, index_col=0).squeeze()
    assert isinstance(imp, pd.Series)
    assert imp.is_monotonic_decreasing
    assert imp.sum() == pytest.approx(1.0)


def test_three_models_and_baseline():
    """One row per model, test scores below 0.9 (higher would suggest leakage)."""
    scores = load_or_skip(SCORES_PATH)
    assert list(scores["model"]) == ["logistic", "tree", "mlp"]
    assert scores["baseline"].between(0.5, 1).all()
    assert (scores["test"] < 0.9).all()
