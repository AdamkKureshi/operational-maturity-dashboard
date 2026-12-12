"""Deterministic, assumption-driven capability simulation (not a forecast)."""

from collections.abc import Mapping
from dataclasses import dataclass
from math import fsum, isclose, isfinite
from numbers import Real

DOMAINS = ("governance", "process", "analytics", "automation", "documentation", "dependency")
MODEL_VERSION = "0.1"


def number(value, label, minimum=0, maximum=None):
    """Require a finite numeric value within the specified bounds."""
    if isinstance(value, bool) or not isinstance(value, Real) or not isfinite(value):
        raise ValueError(f"{label} must be a finite number")
    if value < minimum or (maximum is not None and value > maximum):
        raise ValueError(f"{label} outside allowed bounds")
    return float(value)


def domain_values(values, label, maximum=None):
    if not isinstance(values, Mapping) or set(values) != set(DOMAINS):
        raise ValueError(f"{label} must contain exactly the six domain IDs")
    return {d: number(values[d], f"{label}.{d}", maximum=maximum) for d in DOMAINS}


def scores(values):
    return domain_values(values, "baseline scores", 100)


def weights(values=None):
    if values is None:
        return dict.fromkeys(DOMAINS, 1 / len(DOMAINS))
    result = domain_values(values, "weights", 1)
    total = fsum(result.values())
    if not isclose(total, 1, rel_tol=0, abs_tol=1e-9):
        raise ValueError("weights must sum to 1")
    return {d: result[d] / total for d in DOMAINS}


def index(values, importance):
    return fsum(values[d] * importance[d] for d in DOMAINS)


@dataclass(frozen=True)
class Intervention:
    id: str
    name: str
    description: str
    cost: float
    duration_months: int
    effects: Mapping
    prerequisites: tuple[str, ...]
    assumption_source: str
    version: str


def validate_catalogue(catalogue):
    """Reject unknown dependencies and cycles, including self-dependency."""
    if not isinstance(catalogue, Mapping) or not catalogue:
        raise ValueError("catalogue must be a nonempty intervention mapping")
    for key, item in catalogue.items():
        if not isinstance(item, Intervention) or key != item.id or not key:
            raise ValueError("invalid intervention identity")
        number(item.cost, f"{key} cost", minimum=0)
        if item.cost == 0:
            raise ValueError(f"{key} cost must be positive")
        if isinstance(item.duration_months, bool) or not isinstance(item.duration_months, int) or item.duration_months < 1:
            raise ValueError(f"{key} duration must be a positive integer")
        domain_values(item.effects, f"{key} effects", 100)
        if len(set(item.prerequisites)) != len(item.prerequisites):
            raise ValueError(f"{key} duplicate prerequisite")
        if any(dep not in catalogue for dep in item.prerequisites):
            raise ValueError(f"{key} has unknown prerequisite")
        if item.version != MODEL_VERSION or not item.assumption_source:
            raise ValueError(f"{key} missing or incompatible assumption version")
    visiting, visited = set(), set()

    def visit(key):
        if key in visiting:
            raise ValueError("cyclic intervention dependencies")
        if key not in visited:
            visiting.add(key)
            for dep in catalogue[key].prerequisites:
                visit(dep)
            visiting.remove(key)
            visited.add(key)

    for key in catalogue:
        visit(key)


def simulate(baseline_scores, budget, selected_interventions, catalogue,
             *, strategic_weights=None, effectiveness_multipliers=None):
    """Evaluate one portfolio; reject malformed inputs, flag infeasible choices.

    Duration is descriptive only. Infeasible portfolios have no simulated scores.
    All inputs/effects are assumptions, not estimates of actual outcomes.
    """
    validate_catalogue(catalogue)
    baseline = scores(baseline_scores)
    budget = number(budget, "budget")
    importance = weights(strategic_weights)
    if isinstance(selected_interventions, (str, bytes)) or not isinstance(selected_interventions, (list, tuple)):
        raise ValueError("selected interventions must be a list or tuple of IDs")
    if any(not isinstance(j, str) for j in selected_interventions):
        raise ValueError("intervention IDs must be strings")
    if len(set(selected_interventions)) != len(selected_interventions):
        raise ValueError("duplicate intervention selection")
    if any(j not in catalogue for j in selected_interventions):
        raise ValueError("unknown intervention selection")
    chosen = sorted(selected_interventions)
    supplied = {} if effectiveness_multipliers is None else effectiveness_multipliers
    if not isinstance(supplied, Mapping) or not set(supplied).issubset(set(chosen)):
        raise ValueError("effectiveness multipliers must refer to selected interventions")
    multipliers = {j: number(supplied.get(j, 1), f"{j} effectiveness") for j in chosen}
    cost = fsum(catalogue[j].cost for j in chosen)
    violations = []
    if cost > budget:
        violations.append(f"Budget exceeded: {cost:g} > {budget:g}")
    for j in chosen:
        for dep in catalogue[j].prerequisites:
            if dep not in chosen:
                violations.append(f"{j} requires {dep}")
    r0 = index(baseline, importance)
    result = {
        "model_version": MODEL_VERSION, "baseline_scores": baseline,
        "budget": budget, "selected_interventions": chosen, "weights": importance,
        "effectiveness_multipliers": multipliers,
        "assumption_source": "Synthetic illustrative configuration; not empirical",
        "intervention_assumptions": {
            j: {"cost": catalogue[j].cost, "effects": dict(catalogue[j].effects),
                "prerequisites": list(catalogue[j].prerequisites),
                "duration_months": catalogue[j].duration_months,
                "assumption_source": catalogue[j].assumption_source,
                "version": catalogue[j].version}
            for j in chosen},
        "feasible": not violations, "constraint_violations": violations,
        "total_cost": cost, "remaining_budget": budget - cost,
        "budget_utilisation": cost / budget * 100 if budget else None,
        "baseline_rci": r0, "simulated_scores": None, "domain_score_changes": None,
        "simulated_rci": None, "rci_change": None, "minimum_domain_score": None,
        "gain_per_budget_unit": None,
    }
    if violations:
        return result
    post = {}
    for d in DOMAINS:
        # Terms are nonnegative and the output is bounded: cap each term safely.
        gain = fsum(min(100.0, multipliers[j] * catalogue[j].effects[d]) for j in chosen)
        post[d] = min(100.0, baseline[d] + gain)
    r1 = index(post, importance)
    change = r1 - r0
    result.update(
        simulated_scores=post, domain_score_changes={d: post[d] - baseline[d] for d in DOMAINS},
        simulated_rci=r1, rci_change=change, minimum_domain_score=min(post.values()),
        gain_per_budget_unit=change / cost if cost else None,
    )
    return result
