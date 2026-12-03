"""Smoke test for the Week 14 dashboard (src/app.py).

Runs the whole app headlessly with Streamlit's testing tool and checks that
it renders without an exception, has the five tabs, and shows the What-If
honesty caption (required by the lab).

How to run (from the repo root):
    .venv/bin/python -m pytest
"""

from pathlib import Path

import pytest

AppTest = pytest.importorskip("streamlit.testing.v1").AppTest

APP_PATH = Path(__file__).resolve().parents[1] / "src" / "app.py"


@pytest.fixture(scope="module")
def app():
    """Run the app once for all tests in this file."""
    at = AppTest.from_file(str(APP_PATH), default_timeout=60)
    at.run()
    return at


def test_app_runs_without_errors(app):
    assert not app.exception


def test_title_and_five_tabs(app):
    assert app.title[0].value == "Closing the Gap"
    assert [t.label for t in app.tabs] == ["Series", "Map", "What-If", "Model", "Methodology"]


def test_whatif_honesty_caption_present(app):
    text = " ".join(i.value for i in app.info)
    assert "model, not a promise" in text
    assert "not that anyone should have tried harder" in text


def test_party_mode_off_by_default_and_toggles(app):
    """Party mode starts off; switching it on and off again raises no errors."""
    toggle = [t for t in app.toggle if "Party mode" in t.label][0]
    assert toggle.value is False
    toggle.set_value(True).run()
    assert not app.exception
    assert app.session_state["party_fired"] is True
    toggle.set_value(False).run()
    assert not app.exception
    assert app.session_state["party_fired"] is False


def test_whatif_slider_changes_metric(app):
    """Moving the clearance slider up should not reduce the counterfactual."""
    def extra_cases():
        metric = [m for m in app.metric if "Additional cases" in m.label][0]
        return int(metric.value.replace(",", ""))

    slider = [s for s in app.slider if s.label == "Counterfactual clearance (%)"][0]
    slider.set_value(50).run()
    low = extra_cases()
    slider.set_value(80).run()
    assert extra_cases() >= low
