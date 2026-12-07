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
    labels = [t.label.split(" ", 1)[1] for t in app.tabs]   # drop the icon
    assert labels == ["Findings", "Series", "Map", "What-If", "Model", "Methodology", "Sources"]


def test_findings_numbers_come_from_reports(app):
    """The banner and Findings tab use numbers read from reports/, not typed in."""
    from src.findings import key_numbers
    k = key_numbers()
    page = " ".join(m.value for m in app.markdown)
    assert f"{k['city_share_of_fbi']:.1%}" in page   # reporting gap
    assert f"{k['uncleared_total']:,}" in page        # uncleared since 1965
    assert "If Dallas tracked these things differently" in " ".join(h.value for h in app.header)


def test_sources_tab_links(app):
    """Every data source has a clickable https link, plus the repo link."""
    urls = [b.proto.url for b in app.get("link_button")]
    assert "https://github.com/Nunnnxi/De-tech-tives" in urls
    assert any("murderdata.org" in u for u in urls)
    assert any("washingtonpost/data-homicides" in u for u in urls)
    assert any("dallasopendata.com" in u for u in urls)
    assert any("fred.stlouisfed.org" in u for u in urls)
    assert all(u.startswith("https://") for u in urls)


def test_whatif_honesty_caption_present(app):
    text = " ".join(i.value for i in app.info)
    assert "model, not a promise" in text
    assert "not that anyone should have tried harder" in text


def test_real_estate_whatif(app):
    """The real estate section renders, says it's context not a cause, and its slider works."""
    assert any("Dallas got richer" in h.value for h in app.header)
    assert any("Home prices are context, not a cause" in i.value for i in app.info)
    hold = [s for s in app.select_slider if "Hold Dallas" in s.label][0]
    hold.set_value(2000).run()
    assert not app.exception
    assert any(m.label.startswith("More murders cleared, 2001-") for m in app.metric)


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
