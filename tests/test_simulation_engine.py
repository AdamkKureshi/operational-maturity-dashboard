from dataclasses import replace
from itertools import combinations

import pytest

from src.intervention_catalogue import load_interventions, load_profiles
from src.scenario_analysis import (STRATEGIES, budget_sensitivity, compare_portfolios,
                                   effectiveness_sensitivity, opportunity_cost, weighting_sensitivity)
from src.simulation_engine import DOMAINS, simulate


@pytest.fixture
def catalogue():
    return load_interventions()


@pytest.fixture
def baseline():
    return load_profiles()["regulated_healthcare"]["baseline_scores"]


def test_configurations(catalogue):
    assert len(catalogue) == 8
    assert len(load_profiles()) == 4
    assert catalogue["I08"].prerequisites == ("I02",)


def test_equal_baseline(catalogue):
    assert simulate(dict.fromkeys(DOMAINS, 50), 0, [], catalogue)["baseline_rci"] == pytest.approx(50)


def test_no_intervention(baseline, catalogue):
    r = simulate(baseline, 0, [], catalogue)
    assert r["feasible"]
    assert r["simulated_scores"] == baseline
    assert r["rci_change"] == 0
    assert r["budget_utilisation"] is None and r["gain_per_budget_unit"] is None


@pytest.mark.parametrize("budget,accepted", [(60, True), (59, False), (0, False)])
def test_budget(baseline, catalogue, budget, accepted):
    r = simulate(baseline, budget, STRATEGIES["Balanced"], catalogue)
    assert r["feasible"] is accepted
    assert r["total_cost"] == 60
    if not accepted:
        assert r["simulated_rci"] is None
        assert r["constraint_violations"]


def test_dependency(baseline, catalogue):
    r = simulate(baseline, 30, ["I08"], catalogue)
    assert not r["feasible"] and r["constraint_violations"] == ["I08 requires I02"]
    assert simulate(baseline, 55, ["I02", "I08"], catalogue)["feasible"]


def test_ceiling(catalogue):
    baseline = load_profiles()["technology_rich"]["baseline_scores"]
    r = simulate(baseline, 35, ["I04"], catalogue)
    assert r["simulated_scores"]["automation"] == 100
    assert r["domain_score_changes"]["automation"] == 15


def test_zero_effect(baseline, catalogue):
    r = simulate(baseline, 35, ["I04"], catalogue, effectiveness_multipliers={"I04": 0})
    assert r["simulated_scores"] == baseline and r["rci_change"] == 0


@pytest.mark.parametrize("bad", [101, -1, float("nan"), float("inf"), True])
def test_invalid_baseline(baseline, catalogue, bad):
    with pytest.raises(ValueError):
        simulate({**baseline, "process": bad}, 60, [], catalogue)


@pytest.mark.parametrize("bad", [-1, float("inf"), "60", True])
def test_invalid_budget(baseline, catalogue, bad):
    with pytest.raises(ValueError):
        simulate(baseline, bad, [], catalogue)


def test_invalid_weights(baseline, catalogue):
    with pytest.raises(ValueError):
        simulate(baseline, 60, [], catalogue, strategic_weights=dict.fromkeys(DOMAINS, 1))


@pytest.mark.parametrize("selection", [["I00"], ["I01", "I01"], "I01", [None]])
def test_invalid_selection(baseline, catalogue, selection):
    with pytest.raises(ValueError):
        simulate(baseline, 60, selection, catalogue)


def test_cycles_and_unknown_dependencies(baseline, catalogue):
    for dep in ("I08", "I99"):
        changed = {**catalogue, "I02": replace(catalogue["I02"], prerequisites=(dep,))}
        with pytest.raises(ValueError):
            simulate(baseline, 60, [], changed)


def test_reproducibility(baseline, catalogue):
    a = simulate(baseline, 60, ["I01", "I02", "I07"], catalogue)
    b = simulate(baseline, 60, ["I07", "I02", "I01"], catalogue)
    assert a == b
    assert a["intervention_assumptions"]["I02"]["cost"] == 25


def test_reference_portfolios(baseline, catalogue):
    results = compare_portfolios(baseline, 60, STRATEGIES, catalogue)
    for label, expected in zip(STRATEGIES, (54+2/3, 55+2/3, 54.5, 56+2/3)):
        assert results[label]["simulated_rci"] == pytest.approx(expected)
    assert results["Balanced"]["simulated_scores"] == dict(zip(DOMAINS, (68, 59, 40, 60, 55, 58)))
    assert opportunity_cost(results["Technology-first"], results["Balanced"]) == pytest.approx(2)


def test_weight_ranking(baseline, catalogue):
    tech = dict(zip(DOMAINS, (.1, .1, .2, .4, .1, .1)))
    results = compare_portfolios(baseline, 60, STRATEGIES, catalogue, strategic_weights=tech)
    assert results["Technology-first"]["baseline_rci"] == pytest.approx(49)
    for label, expected in zip(STRATEGIES, (65.1, 56.9, 60.7, 56)):
        assert results[label]["simulated_rci"] == pytest.approx(expected)
    sweep = weighting_sensitivity(baseline, 60, STRATEGIES["Technology-first"], catalogue,
                                  {"equal": None, "technology": tech})
    assert sweep["technology"]["simulated_rci"] == pytest.approx(65.1)


def test_effectiveness_sensitivity(baseline, catalogue):
    results = effectiveness_sensitivity(baseline, 60, STRATEGIES["Balanced"], catalogue)
    for factor, expected in zip((.75, 1, 1.25), (53.75, 56+2/3, 59+7/12)):
        assert results[factor]["simulated_rci"] == pytest.approx(expected)


def test_budget_sensitivity(baseline, catalogue):
    results = budget_sensitivity(baseline, (50, 59, 60), STRATEGIES["Balanced"], catalogue)
    assert [r["feasible"] for r in results.values()] == [False, False, True]


@pytest.mark.parametrize("multipliers", [{"I04": -1}, {"I04": float("nan")}, {"I01": 1}])
def test_invalid_effectiveness(baseline, catalogue, multipliers):
    with pytest.raises(ValueError):
        simulate(baseline, 35, ["I04"], catalogue, effectiveness_multipliers=multipliers)


def test_all_portfolios_cross_check(catalogue):
    """Independently check every subset for each profile at the reference budget."""
    for profile in load_profiles().values():
        baseline = profile["baseline_scores"]
        for size in range(len(catalogue) + 1):
            for selection in combinations(catalogue, size):
                expected_cost = sum(catalogue[j].cost for j in selection)
                expected_feasible = expected_cost <= 60 and ("I08" not in selection or "I02" in selection)
                result = simulate(baseline, 60, selection, catalogue)
                assert result["total_cost"] == expected_cost
                assert result["feasible"] is expected_feasible
                if expected_feasible:
                    expected_scores = {d: min(100, baseline[d] + sum(catalogue[j].effects[d] for j in selection))
                                       for d in DOMAINS}
                    assert result["simulated_scores"] == expected_scores
                    assert result["simulated_rci"] == pytest.approx(sum(expected_scores.values()) / 6)
