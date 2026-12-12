"""Comparisons and deterministic sensitivity of fixed portfolios."""

from .simulation_engine import simulate

STRATEGIES = {
    "Technology-first": ("I03", "I04"),
    "People-first": ("I05", "I06", "I07"),
    "Process-first": ("I02", "I08"),
    "Balanced": ("I01", "I02", "I07"),
}


def compare_portfolios(baseline_scores, budget, portfolios, catalogue, **kwargs):
    """Evaluate named alternatives against identical scenario conditions."""
    return {label: simulate(baseline_scores, budget, selection, catalogue, **kwargs)
            for label, selection in portfolios.items()}


def effectiveness_sensitivity(baseline_scores, budget, selection, catalogue,
                              factors=(0.75, 1.0, 1.25), *, strategic_weights=None):
    return {factor: simulate(baseline_scores, budget, selection, catalogue,
                            strategic_weights=strategic_weights,
                            effectiveness_multipliers={j: factor for j in selection})
            for factor in factors}


def budget_sensitivity(baseline_scores, budgets, selection, catalogue, **kwargs):
    return {budget: simulate(baseline_scores, budget, selection, catalogue, **kwargs)
            for budget in budgets}


def weighting_sensitivity(baseline_scores, budget, selection, catalogue, weight_sets):
    return {label: simulate(baseline_scores, budget, selection, catalogue,
                            strategic_weights=importance)
            for label, importance in weight_sets.items()}


def opportunity_cost(selected, alternative):
    """Signed index difference vs a stated, feasible comparable alternative."""
    if not selected["feasible"] or not alternative["feasible"]:
        raise ValueError("both portfolios must be feasible")
    for key in ("baseline_scores", "budget", "weights", "model_version"):
        if selected[key] != alternative[key]:
            raise ValueError("portfolios must share scenario conditions")
    return alternative["simulated_rci"] - selected["simulated_rci"]
