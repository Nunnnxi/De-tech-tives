"""Week 13: which Dallas murders stay unsolved? Three models, one honest table.

Data source: data/case.db (City of Dallas OpenData police incidents, murders,
June 2014 to now; built by src.fetch_city). This is the supplement's Option B.

Why not Option A (the Washington Post file)? In the Post's own data, victim
age, sex and race are "Unknown" for every one of the 1,567 Dallas cases, so
the supplement's Option A code drops all rows and has nothing to model.
check_wapo() records this in reports/model_data_checks.csv.

Target ("unsolved"), from the city's status field:
    unsolved = 1  if status is "Open" or "Suspended"
    unsolved = 0  if status is "Clear by Arrest", "Clear by Exceptional
                  Arrest" or "Closed/Cleared"
status and ucr_disp ARE the answer, so neither is ever used as a feature.

Features (one row per incident record):
    year, month, lat, lon                         numbers
    division, premise, weapon, sex, race          one-hot encoded
sex and race are the city's complainant fields (compsex, comprace); for a
murder the complainant is usually the victim, but the feed doesn't say so.
Categories with fewer than RARE_MIN rows are grouped as "Other (rare)".

What it writes (week 14's Model tab reads the first two):
    reports/feature_importances.csv     decision-tree importances
    reports/model_scores.csv            train/test accuracy + majority baseline
    reports/logistic_coefficients.csv   standardized logistic coefficients
    reports/model_data_checks.csv       row counts, target rule, WaPo check

Quote TEST scores only, always next to the baseline.

How to run (after src.fetch_city; src.get_data for the WaPo check):
    .venv/bin/python -m src.predict
"""

import sqlite3
from pathlib import Path

import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

DB_PATH = Path("data/case.db")
WAPO_DALLAS_PATH = Path("data/wapo_dallas.csv")
REPORTS_DIR = Path("reports")
IMPORTANCES_PATH = REPORTS_DIR / "feature_importances.csv"
SCORES_PATH = REPORTS_DIR / "model_scores.csv"
COEFS_PATH = REPORTS_DIR / "logistic_coefficients.csv"
CHECKS_PATH = REPORTS_DIR / "model_data_checks.csv"

UNSOLVED_STATUSES = ["Open", "Suspended"]
SOLVED_STATUSES = ["Clear by Arrest", "Clear by Exceptional Arrest", "Closed/Cleared"]

# City column -> our feature name.
CATEGORICAL = {
    "division": "division",
    "premise": "premise",
    "weaponused": "weapon",
    "compsex": "sex",
    "comprace": "race",
}
NUMERIC = ["year", "month", "lat", "lon"]

# Categories rarer than this are merged, so one-hot columns aren't mostly
# single cases the model can memorize.
RARE_MIN = 20

# Same split and seeds as the supplement, so a reviewer gets identical numbers.
TEST_SIZE = 0.25
RANDOM_STATE = 42

MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]


def heading(title):
    """Print a clear section heading so the output is easy to paste into the PR."""
    print()
    print("=" * 70)
    print(title)
    print("=" * 70)


def check_wapo():
    """Return the share of Dallas WaPo rows with each victim field 'Unknown'.

    Documents why Option A was not possible. Empty if the file isn't built.
    """
    if not WAPO_DALLAS_PATH.exists():
        print(f"{WAPO_DALLAS_PATH} not found; skipping the WaPo check (run src.get_data)")
        return []
    w = pd.read_csv(WAPO_DALLAS_PATH)
    rows = [{"check": "wapo_dallas rows", "value": len(w), "note": "Washington Post, 2007-2017"}]
    for col in ("victim_age", "victim_sex", "victim_race"):
        share = (w[col].astype(str) == "Unknown").mean()
        rows.append({"check": f"wapo {col} unknown share", "value": round(share, 4),
                     "note": "1.0 = unknown for every Dallas case, so unusable"})
    return rows


def lump_rare(series, min_count=RARE_MIN):
    """Replace categories with fewer than min_count rows by 'Other (rare)'."""
    counts = series.value_counts()
    rare = counts[counts < min_count].index
    return series.where(~series.isin(rare), "Other (rare)")


def load_cases():
    """Read case.db and build the modeling table: features + unsolved target."""
    with sqlite3.connect(DB_PATH) as con:
        raw = pd.read_sql("SELECT * FROM incidents", con)

    df = raw[raw["status"].isin(UNSOLVED_STATUSES + SOLVED_STATUSES)].copy()
    df["unsolved"] = df["status"].isin(UNSOLVED_STATUSES).astype(int)
    df["year"] = df["servyr"].astype(int)
    df["month"] = df["month1"].map({m: i + 1 for i, m in enumerate(MONTHS)})
    df = df.rename(columns=CATEGORICAL)

    for col in CATEGORICAL.values():
        df[col] = lump_rare(df[col].fillna("Unknown"))

    # Drop the few rows with no map location or month (can't be imputed honestly).
    cases = df.dropna(subset=NUMERIC)
    counts = {"raw": len(raw), "known_status": len(df), "modeled": len(cases)}
    return cases, counts


def feature_table(cases):
    """One-hot the categorical columns; return X (all numeric) and y."""
    X = pd.get_dummies(cases[NUMERIC + list(CATEGORICAL.values())],
                       columns=list(CATEGORICAL.values()), drop_first=True, dtype=int)
    y = cases["unsolved"]
    return X, y


def build_models():
    """The supplement's three models, with fixed seeds."""
    return {
        "logistic": make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)),
        "tree": DecisionTreeClassifier(max_depth=4, random_state=RANDOM_STATE),
        "mlp": make_pipeline(
            StandardScaler(),
            MLPClassifier(hidden_layer_sizes=(32, 16), max_iter=500, random_state=RANDOM_STATE),
        ),
    }


def main():
    """Build features, train three models, print the honest table, save reports."""
    if not DB_PATH.exists():
        raise SystemExit(f"{DB_PATH} not found; run `python -m src.fetch_city` first")

    checks = check_wapo()
    cases, counts = load_cases()
    X, y = feature_table(cases)

    heading("Feature table")
    print(f"rows: {counts['raw']} in case.db, {counts['known_status']} with a known status, "
          f"{counts['modeled']} modeled (dropped {counts['known_status'] - counts['modeled']} "
          f"without location/month)")
    print(f"X shape: {X.shape}   unsolved share: {y.mean():.3f}")

    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=TEST_SIZE, random_state=RANDOM_STATE)
    baseline = max(y_te.mean(), 1 - y_te.mean())

    models = build_models()
    scores = []
    for name, model in models.items():
        model.fit(X_tr, y_tr)
        scores.append({"model": name,
                       "train": round(model.score(X_tr, y_tr), 3),
                       "test": round(model.score(X_te, y_te), 3),
                       "baseline": round(baseline, 3)})
    scores = pd.DataFrame(scores)
    scores["test_minus_baseline"] = (scores["test"] - scores["baseline"]).round(3)

    heading("Accuracy (quote TEST only, next to the baseline)")
    print(scores.to_string(index=False))
    print(f"\nbaseline = always predict the majority class in the test set ({baseline:.3f})")

    # Logistic coefficients: standardized, so comparable. Positive = more likely unsolved.
    logit = models["logistic"].named_steps["logisticregression"]
    coefs = pd.Series(logit.coef_[0], index=X.columns, name="coef").sort_values()
    heading("Logistic coefficients (standardized; + = more likely unsolved)")
    print(pd.concat([coefs.head(8), coefs.tail(8)]).round(3).to_string())

    # Tree importances: how much each feature's splits reduce impurity.
    tree = models["tree"]
    imp = pd.Series(tree.feature_importances_, index=X.columns, name="importance")
    imp = imp.sort_values(ascending=False)
    heading("Decision-tree importances (top 10)")
    print(imp.head(10).round(3).to_string())

    checks += [
        {"check": "case.db rows", "value": counts["raw"], "note": "city feed murders"},
        {"check": "rows with known status", "value": counts["known_status"], "note": ""},
        {"check": "rows modeled", "value": counts["modeled"], "note": "missing lat/lon or month dropped"},
        {"check": "features", "value": X.shape[1], "note": "after one-hot encoding"},
        {"check": "unsolved share", "value": round(y.mean(), 4),
         "note": "unsolved = status Open or Suspended"},
        {"check": "test rows", "value": len(y_te), "note": f"test_size={TEST_SIZE}, random_state={RANDOM_STATE}"},
    ]

    REPORTS_DIR.mkdir(exist_ok=True)
    imp.to_csv(IMPORTANCES_PATH, index_label="feature")
    scores.to_csv(SCORES_PATH, index=False)
    coefs.sort_values(key=abs, ascending=False).to_csv(COEFS_PATH, index_label="feature")
    pd.DataFrame(checks).to_csv(CHECKS_PATH, index=False)
    print(f"\nwrote {IMPORTANCES_PATH}, {SCORES_PATH}, {COEFS_PATH}, {CHECKS_PATH}")


if __name__ == "__main__":
    main()
