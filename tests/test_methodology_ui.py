"""Ensure the transparency tab reflects actual configuration and current settings."""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from src.intervention_catalogue import load_interventions, load_profiles
from src.simulation_engine import DOMAINS
from src.streamlit_simulator import LABELS, TECHNOLOGY_WEIGHTS


@pytest.fixture
def app(monkeypatch):
    root = Path(__file__).resolve().parents[1]
    monkeypatch.chdir(root)
    result = AppTest.from_file(str(root / "app.py")).run(timeout=60)
    assert not result.exception
    return result


def table(app, *columns):
    matches = [item.value for item in app.tabs[4].dataframe if set(columns).issubset(item.value.columns)]
    assert len(matches) == 1
    return matches[0]


def run(app):
    app.run(timeout=60)
    assert not app.exception


def test_methodology_datasets_match_configuration(app):
    profiles = table(app, "Profile", "Provenance")
    catalogue = table(app, "Cost (units)", "Duration (months)", "Requires")
    assert len(profiles) == 4 and len(catalogue) == 8
    for p in load_profiles().values():
        row = profiles.loc[profiles["Profile"] == p["name"]].iloc[0]
        assert [row[LABELS[d]] for d in DOMAINS] == [p["baseline_scores"][d] for d in DOMAINS]
    for item in load_interventions().values():
        row = catalogue.loc[catalogue["ID"] == item.id].iloc[0]
        assert row["Cost (units)"] == item.cost
        assert row["Duration (months)"] == item.duration_months
        assert [row[LABELS[d]] for d in DOMAINS] == [item.effects[d] for d in DOMAINS]
        assert row["Requires"] == (", ".join(item.prerequisites) or "None")
    sources = table(app, "Assumption source", "Design purpose")
    assert all("not empirically calibrated" in value for value in sources["Assumption source"])


def test_weight_table_and_current_preferences(app):
    weights = table(app, "Equal (reference) %", "Technology-focused %", "Current simulator %")
    assert sum(weights["Equal (reference) %"]) == pytest.approx(100)
    assert weights["Technology-focused %"].tolist() == [100 * TECHNOLOGY_WEIGHTS[d] for d in DOMAINS]
    app.selectbox(key="p01_weights").set_value("Technology-focused")
    run(app)
    weights = table(app, "Equal (reference) %", "Technology-focused %", "Current simulator %")
    assert weights["Current simulator %"].tolist() == weights["Technology-focused %"].tolist()
    app.selectbox(key="p01_weights").set_value("Custom preferences")
    run(app)
    app.number_input(key="p01_weight_governance").set_value(50)
    run(app)
    weights = table(app, "Equal (reference) %", "Technology-focused %", "Current simulator %")
    assert weights["Current simulator %"].tolist() == pytest.approx([50, 10, 10, 10, 10, 10])


def test_formulas_and_provenance_are_visible(app):
    tab = app.tabs[4]
    assert len(table(app, "Item ID", "Assessment statement")) == 18
    assert len(table(app, "Classification", "Score range")) == 5
    metrics = {m.label: m.value for m in tab.metric}
    assert metrics == {"Baseline RCI": "45.00/100", "Portfolio cost": "60 units", "Simulated RCI": "56.67/100"}
    assert any("does not supply the numerical values" in item.value for item in tab.info)
    text = " ".join(item.value for item in tab.markdown)
    assert "10.1787/9789264043466-en" in text
    assert "Not validated" in text
    assert len(tab.get("latex")) >= 4


def test_methodology_remains_available_without_valid_active_scenario(app):
    app.selectbox(key="p01_profile").set_value("assessment")
    run(app)
    weights = table(app, "Equal (reference) %", "Technology-focused %")
    assert "Current simulator %" not in weights
    assert len(table(app, "Profile", "Provenance")) == 4
