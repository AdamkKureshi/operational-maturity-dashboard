"""Stage 6 export integration and consent/provenance gates."""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest


@pytest.fixture
def app(monkeypatch):
    root = Path(__file__).resolve().parents[1]
    monkeypatch.chdir(root)
    a = AppTest.from_file(str(root / "app.py")).run(timeout=60)
    assert not a.exception
    return a


def run(app):
    app.run(timeout=60)
    assert not app.exception


def metrics(app):
    return {metric.label: metric.value for metric in app.tabs[3].metric}


def downloads(app):
    return app.tabs[3].get("download_button")


def test_default_research_snapshot(app):
    assert metrics(app) == {"Recorded computational runs": "8", "Embedded interventions": "8", "Replayed runs": "8"}
    assert len(downloads(app)) == 3
    assert any("matched their exported results" in item.value for item in app.tabs[3].success)


def test_active_sensitivities_and_invalid_inputs(app):
    app.radio(key="p01_sensitivity_mode").set_value("Strategic weighting")
    run(app)
    assert metrics(app)["Replayed runs"] == "17"
    table = app.tabs[3].dataframe[0].value
    assert set(table.loc[table["Analysis"] == "weighting", "Setting"]) == {
        "Equal weights", "Technology-focused", "Current simulator weights"}
    app.radio(key="p01_sensitivity_mode").set_value("Budget feasibility")
    run(app)
    assert metrics(app)["Replayed runs"] == "25"
    assert "53 units" in app.tabs[3].dataframe[0].value["Setting"].tolist()
    app.text_input(key="p01_budget_levels").set_value("invalid")
    run(app)
    assert metrics(app)["Replayed runs"] == "5"
    assert any("unavailable" in item.value for item in app.tabs[3].warning)


def test_assessment_export_block_even_when_confirmed(app):
    app.selectbox(key="p01_profile").set_value("assessment")
    run(app)
    assert not downloads(app)
    app.checkbox(key="assessment_confirmed").check()
    run(app)
    assert not downloads(app)
    assert any("disabled" in item.value for item in app.tabs[3].warning)


def test_custom_requires_confirmation_and_resets(app):
    app.selectbox(key="p01_profile").set_value("custom")
    run(app)
    assert not downloads(app)
    app.checkbox(key="p01_research_custom_confirmed").check()
    run(app)
    assert len(downloads(app)) == 3
    app.number_input(key="p01_custom_governance").set_value(80.0)
    run(app)
    assert not app.checkbox(key="p01_research_custom_confirmed").value
    assert not downloads(app)


def test_no_comparisons_and_infeasible_current_selection(app):
    app.multiselect(key="p01_cmp_portfolios").set_value([])
    app.multiselect(key="p01_interventions").set_value(["I08"])
    run(app)
    assert metrics(app)["Replayed runs"] == "1"
    data = app.tabs[3].dataframe[0].value
    assert not data["Feasible"].iloc[0]
    assert data["Simulated RCI"].isna().iloc[0]
