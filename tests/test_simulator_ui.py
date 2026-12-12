"""Streamlit integration: test real widget interactions and engine outputs."""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest


@pytest.fixture
def app(monkeypatch):
    root = Path(__file__).resolve().parents[1]
    monkeypatch.chdir(root)
    result = AppTest.from_file(str(root / "app.py")).run(timeout=60)
    assert not result.exception
    return result


def metrics(app):
    return {m.label: m.value for m in app.tabs[1].metric}


def run(app):
    app.run(timeout=60)
    assert not app.exception
    return app


def test_synthetic_default_and_balanced_portfolio(app):
    assert app.selectbox(key="p01_profile").value == "regulated_healthcare"
    assert metrics(app)["Baseline RCI"] == "45.00/100"
    assert metrics(app)["Simulated RCI"] == "45.00/100"
    app.selectbox(key="p01_strategy").set_value("Balanced")
    run(app)
    assert metrics(app)["Simulated RCI"] == "56.67/100"
    assert metrics(app)["Budget used (units)"] == "60"
    assert metrics(app)["Remaining budget (units)"] == "0"
    assert len(app.tabs[1].get("plotly_chart")) == 1
    assert len(app.tabs[1].dataframe) == 2
    catalogue, outcomes = [table.value for table in app.tabs[1].dataframe]
    assert len(catalogue) == 8
    assert catalogue.loc[catalogue["Intervention ID"] == "I08", "Prerequisites"].item() == "I02"
    assert outcomes["Baseline"].tolist() == [50, 35, 40, 60, 45, 40]
    assert outcomes["Simulated"].tolist() == [68, 59, 40, 60, 55, 58]


def test_budget_violation_clears_stale_results(app):
    app.selectbox(key="p01_strategy").set_value("Balanced")
    run(app)
    assert "Simulated RCI" in metrics(app)
    app.number_input(key="p01_budget").set_value(59)
    run(app)
    assert "Simulated RCI" not in metrics(app)
    assert metrics(app)["Budget shortfall (units)"] == "1"
    assert any("infeasible" in e.value.lower() for e in app.tabs[1].error)
    assert not app.tabs[1].get("plotly_chart")
    app.number_input(key="p01_budget").set_value(60)
    run(app)
    assert metrics(app)["Simulated RCI"] == "56.67/100"


def test_manual_dependency_and_zero_budget(app):
    app.multiselect(key="p01_interventions").set_value(["I08"])
    run(app)
    assert "Simulated RCI" not in metrics(app)
    assert any("I08 requires I02" in item.value for item in app.tabs[1].markdown)
    app.multiselect(key="p01_interventions").set_value(["I02", "I08"])
    app.number_input(key="p01_budget").set_value(55)
    run(app)
    assert metrics(app)["Simulated RCI"] == "54.50/100"
    app.number_input(key="p01_budget").set_value(0)
    run(app)
    assert "Simulated RCI" not in metrics(app)
    app.multiselect(key="p01_interventions").set_value([])
    run(app)
    assert metrics(app)["Simulated RCI"] == "45.00/100"
    assert metrics(app)["Modelled gain per unit"] == "N/A"


def test_assessment_handoff_requires_confirmation_and_resets(app):
    app.selectbox(key="p01_profile").set_value("assessment")
    run(app)
    assert "Simulated RCI" not in metrics(app)
    assert any("Confirm" in warning.value for warning in app.tabs[1].warning)
    app.checkbox(key="assessment_confirmed").check()
    run(app)
    assert metrics(app)["Baseline RCI"] == "50.00/100"
    app.slider(key="governance_g1").set_value(5)
    run(app)
    assert not app.checkbox(key="assessment_confirmed").value
    assert "Simulated RCI" not in metrics(app)
    app.checkbox(key="assessment_confirmed").check()
    run(app)
    assert metrics(app)["Baseline RCI"] == "52.78/100"


def test_change_synthetic_profile_and_weights(app):
    for profile, expected in (("technology_rich", "50.83/100"),
                              ("resource_constrained", "28.33/100"),
                              ("capability_balanced", "55.00/100")):
        app.selectbox(key="p01_profile").set_value(profile)
        run(app)
        assert metrics(app)["Baseline RCI"] == expected
    app.selectbox(key="p01_profile").set_value("regulated_healthcare")
    app.selectbox(key="p01_strategy").set_value("Technology-first")
    app.selectbox(key="p01_weights").set_value("Technology-focused")
    run(app)
    assert metrics(app)["Baseline RCI"] == "49.00/100"
    assert metrics(app)["Simulated RCI"] == "65.10/100"


def test_all_reference_portfolios(app):
    for label, score, cost in (
        ("Technology-first", "54.67/100", "57"),
        ("People-first", "55.67/100", "53"),
        ("Process-first", "54.50/100", "55"),
        ("Balanced", "56.67/100", "60"),
    ):
        app.selectbox(key="p01_strategy").set_value(label)
        run(app)
        assert metrics(app)["Simulated RCI"] == score
        assert metrics(app)["Budget used (units)"] == cost


def test_custom_profile_and_preferences(app):
    app.selectbox(key="p01_profile").set_value("custom")
    app.selectbox(key="p01_weights").set_value("Custom preferences")
    run(app)
    assert metrics(app)["Baseline RCI"] == "50.00/100"
    app.number_input(key="p01_custom_governance").set_value(80.0)
    for domain in ("process", "analytics", "automation", "documentation", "dependency"):
        app.number_input(key=f"p01_weight_{domain}").set_value(0)
    run(app)
    assert metrics(app)["Baseline RCI"] == "80.00/100"
    app.number_input(key="p01_weight_governance").set_value(0)
    run(app)
    assert "Simulated RCI" not in metrics(app)
    assert any("positive importance" in e.value for e in app.tabs[1].error)
