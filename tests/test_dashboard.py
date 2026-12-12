"""Smoke test of the preserved Streamlit assessment interface."""
from pathlib import Path

from streamlit.testing.v1 import AppTest


def test_existing_dashboard(monkeypatch):
    root = Path(__file__).resolve().parents[1]
    monkeypatch.chdir(root)
    app = AppTest.from_file(str(root / "app.py")).run(timeout=60)
    assert not app.exception
    assert [tab.label for tab in app.tabs] == ["Maturity assessment", "Transformation simulator", "Strategy comparison", "Research exports", "Model, methodology & data sources"]
    assert len(app.slider) == 18
    assert [m.value for m in app.tabs[0].metric] == ["50.0/100", "Semi-Structured", "6"]
    assert len(app.tabs[0].get("plotly_chart")) == 2
    assert len(app.tabs[0].get("download_button")) == 1
    for slider in app.slider:
        slider.set_value(5)
    app.run(timeout=60)
    assert not app.exception
    assert [m.value for m in app.tabs[0].metric] == ["100.0/100", "Operationally Mature", "0"]
