"""Stage 5 Streamlit widget and calculation integration/regression tests."""
from pathlib import Path

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest


@pytest.fixture
def app(monkeypatch):
    root = Path(__file__).resolve().parents[1]
    monkeypatch.chdir(root)
    result = AppTest.from_file(str(root / "app.py")).run(timeout=60)
    assert not result.exception
    return result


def run(app):
    app.run(timeout=60)
    assert not app.exception


def table(app, *columns):
    matches = [item.value for item in app.tabs[2].dataframe if set(columns).issubset(item.value.columns)]
    assert len(matches) == 1, [df.columns.tolist() for df in matches]
    return matches[0]


def test_reference_comparison(app):
    results = table(app, "Portfolio", "Simulated RCI", "Cost (units)").set_index("Portfolio")
    expected = {"Technology-first": (54.667, 57), "People-first": (55.667, 53),
                "Process-first": (54.5, 55), "Balanced": (56.667, 60)}
    for label, (score, cost) in expected.items():
        assert results.loc[label, "Simulated RCI"] == pytest.approx(score)
        assert results.loc[label, "Cost (units)"] == cost
        assert results.loc[label, "Feasibility"] == "Feasible"
    assert any("Balanced" in item.value for item in app.tabs[2].success)
    assert results.loc["Balanced", "RCI rank"] == 1
    assert results.loc["People-first", "RCI rank"] == 2
    capabilities = table(app, "Capability", "Baseline", "Balanced")
    assert capabilities["Balanced"].tolist() == [68, 59, 40, 60, 55, 58]
    assert len(app.tabs[2].get("plotly_chart")) == 3


def test_opportunity_cost_and_infeasible_reference(app):
    differences = table(app, "Compared alternative", "Alternative minus reference (RCI points)").set_index("Compared alternative")
    assert differences.loc["Balanced"].iloc[0] == 2.0
    app.number_input(key="p01_budget").set_value(55)
    run(app)
    results = table(app, "Portfolio", "Simulated RCI", "Cost (units)").set_index("Portfolio")
    assert results.loc["Technology-first", "Feasibility"] == "Infeasible"
    assert pd.isna(results.loc["Technology-first", "Simulated RCI"])
    assert pd.isna(results.loc["Balanced", "Simulated RCI"])
    assert results.loc["People-first", "Simulated RCI"] == pytest.approx(55.667)
    assert any("selected reference is infeasible" in item.value for item in app.tabs[2].warning)


def test_effectiveness_global_and_individual(app):
    results = table(app, "Effectiveness multiplier", "Simulated RCI").set_index("Effectiveness multiplier")
    assert list(results["Simulated RCI"]) == [53.75, 56.67, 59.58]
    app.selectbox(key="p01_eff_scope").set_value("One selected intervention")
    run(app)
    app.selectbox(key="p01_eff_intervention").set_value("I01")
    app.number_input(key="p01_eff_low").set_value(0.0)
    app.number_input(key="p01_eff_high").set_value(2.0)
    run(app)
    results = table(app, "Effectiveness multiplier", "Simulated RCI").set_index("Effectiveness multiplier")
    assert list(results["Simulated RCI"]) == [52.67, 56.67, 60.67]


def test_weighting_reversal(app):
    app.radio(key="p01_sensitivity_mode").set_value("Strategic weighting")
    run(app)
    results = table(app, "Portfolio", "Equal weights", "Technology-focused").set_index("Portfolio")
    assert results.loc["Balanced", "Equal weights"] == 56.67
    assert results.loc["Technology-first", "Technology-focused"] == 65.1
    leaders = table(app, "Weighting scheme", "Highest among feasible alternatives").set_index("Weighting scheme")
    assert leaders.loc["Equal weights", "Highest among feasible alternatives"] == "Balanced"
    assert leaders.loc["Technology-focused", "Highest among feasible alternatives"] == "Technology-first"
    assert leaders.loc["Technology-focused", "Baseline RCI"] == 49
    assert any("highest-ranked" in item.value for item in app.tabs[2].info)


def test_budget_thresholds_and_invalid_input(app):
    app.radio(key="p01_sensitivity_mode").set_value("Budget feasibility")
    run(app)
    results = table(app, "Budget (units)", "Feasible portfolios").set_index("Budget (units)")
    assert list(results["Feasible portfolios"]) == [0, 1, 2, 3, 4]
    assert results.loc[53, "People-first"] == "55.67"
    assert results.loc[55, "Balanced"] == "Infeasible"
    app.text_input(key="p01_budget_levels").set_value("bad, -5")
    run(app)
    assert any("non-negative whole numbers" in item.value for item in app.tabs[2].error)
    assert not any("Feasible portfolios" in item.value.columns for item in app.tabs[2].dataframe)
    app.text_input(key="p01_budget_levels").set_value("0, 60, 70, 70")
    run(app)
    results = table(app, "Budget (units)", "Feasible portfolios")
    assert results["Budget (units)"].tolist() == [0, 60, 70]
    assert results["Feasible portfolios"].tolist() == [0, 4, 4]


def test_manual_selection_and_all_infeasible(app):
    app.multiselect(key="p01_interventions").set_value(["I08"])
    app.checkbox(key="p01_cmp_include_current").check()
    run(app)
    results = table(app, "Portfolio", "Simulated RCI", "Cost (units)").set_index("Portfolio")
    assert results.loc["Current simulator selection", "Feasibility"] == "Infeasible"
    assert "I08 requires I02" in results.loc["Current simulator selection", "Constraint violations"]
    app.number_input(key="p01_budget").set_value(0)
    run(app)
    assert any("No displayed portfolios are feasible" in item.value for item in app.tabs[2].warning)
    assert not app.tabs[2].get("plotly_chart")
    app.multiselect(key="p01_cmp_portfolios").set_value([])
    app.checkbox(key="p01_cmp_include_current").uncheck()
    run(app)
    assert any("Choose at least one" in item.value for item in app.tabs[2].info)


def test_common_profile_and_confirmation_update(app):
    app.selectbox(key="p01_profile").set_value("assessment")
    run(app)
    assert any("Complete the baseline" in item.value for item in app.tabs[2].warning)
    assert not app.tabs[2].dataframe
    app.checkbox(key="assessment_confirmed").check()
    run(app)
    context = table(app, "Capability", "Baseline", "Strategic weight (%)")
    assert context["Baseline"].tolist() == [50] * 6
    app.slider(key="governance_g1").set_value(5)
    run(app)
    assert not app.tabs[2].dataframe


def test_comparison_options_change_without_stale_selection(app):
    app.selectbox(key="p01_eff_portfolio").set_value("Balanced")
    run(app)
    app.multiselect(key="p01_cmp_portfolios").set_value(["Technology-first"])
    run(app)
    assert app.selectbox(key="p01_eff_portfolio").value == "Technology-first"
    results = table(app, "Portfolio", "Simulated RCI", "Cost (units)")
    assert results["Portfolio"].tolist() == ["Technology-first"]


def test_ties_and_current_portfolio_without_interventions(app):
    app.selectbox(key="p01_strategy").set_value("Balanced")
    app.checkbox(key="p01_cmp_include_current").check()
    run(app)
    results = table(app, "Portfolio", "Simulated RCI", "Cost (units)").set_index("Portfolio")
    assert results.loc["Balanced", "RCI rank"] == results.loc["Current simulator selection", "RCI rank"] == 1
    assert any("Balanced, Current simulator selection" in item.value for item in app.tabs[2].success)
    app.selectbox(key="p01_strategy").set_value("Manual selection")
    run(app)
    app.multiselect(key="p01_cmp_portfolios").set_value([])
    run(app)
    assert app.selectbox(key="p01_eff_portfolio").value == "Current simulator selection"
    app.selectbox(key="p01_eff_scope").set_value("One selected intervention")
    run(app)
    assert any("no interventions to vary" in item.value for item in app.tabs[2].info)
