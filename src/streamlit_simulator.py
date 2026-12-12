"""Stage 4 presentation for the verified P01 engine; no network or data storage."""

from math import fsum

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from .intervention_catalogue import load_interventions, load_profiles
from .scenario_analysis import STRATEGIES
from .simulation_engine import DOMAINS, MODEL_VERSION, simulate

LABELS = {
    "governance": "Governance",
    "process": "Process standardisation",
    "analytics": "Analytics and visibility",
    "automation": "Digital enablement",
    "documentation": "Knowledge management",
    "dependency": "Workforce resilience",
}
TECHNOLOGY_WEIGHTS = dict(zip(DOMAINS, (0.1, 0.1, 0.2, 0.4, 0.1, 0.1)))


def _reset_research_confirmation():
    st.session_state["p01_research_custom_confirmed"] = False


def _catalogue_table(catalogue):
    rows = []
    for item in catalogue.values():
        effects = "; ".join(f"{LABELS[d]} +{amount:g}" for d, amount in item.effects.items() if amount)
        rows.append({
            "Intervention ID": item.id,
            "Investment package": item.name,
            "Cost (units)": item.cost,
            "Duration (months)": item.duration_months,
            "Assumed effects (points)": effects,
            "Prerequisites": ", ".join(item.prerequisites) or "None",
        })
    return pd.DataFrame(rows)


def _render_profile(profiles, assessment_scores, assessment_confirmed):
    options = {key: p["name"] for key, p in profiles.items()}
    options.update({"assessment": "Current maturity assessment", "custom": "Custom hypothetical profile"})
    source = st.selectbox("Baseline profile", list(options), index=list(options).index("regulated_healthcare"),
                          format_func=options.__getitem__, key="p01_profile")
    if source == "assessment":
        if not assessment_confirmed:
            st.warning("Confirm that you reviewed the current ratings in the Maturity assessment tab before using them here.")
            return None
        st.caption("Uses the confirmed, self-reported assessment scores; these are not verified organisational measurements.")
        return dict(assessment_scores)
    if source == "custom":
        st.caption("Enter six hypothetical scores directly (0–100); they are not questionnaire responses.")
        columns = st.columns(2)
        values = {}
        for i, domain in enumerate(DOMAINS):
            with columns[i % 2]:
                values[domain] = st.number_input(LABELS[domain], min_value=0.0, max_value=100.0,
                                                 value=50.0, step=1.0, key=f"p01_custom_{domain}",
                                                 on_change=_reset_research_confirmation)
        return values
    profile = profiles[source]
    st.caption(f"Synthetic scenario · {profile['description']}")
    st.caption("The predefined scores were constructed for P01, not collected from actual organisations.")
    return dict(profile["baseline_scores"])


def _render_weights():
    choice = st.selectbox("Strategic weights", ("Equal (reference)", "Technology-focused", "Custom preferences"),
                          key="p01_weights")
    if choice == "Technology-focused":
        st.caption("Illustrative preference: analytics 20%, digital enablement 40%, each other domain 10%. Not an empirically estimated weighting scheme.")
        return TECHNOLOGY_WEIGHTS.copy()
    if choice == "Custom preferences":
        st.caption("Your strategic preferences, not research estimates. Importance points are normalised to weights that sum to 1.")
        cols = st.columns(2)
        points = {}
        for i, d in enumerate(DOMAINS):
            with cols[i % 2]:
                points[d] = st.number_input(f"{LABELS[d]} importance", 0, 100, 10,
                                            key=f"p01_weight_{d}")
        total = fsum(points.values())
        if total == 0:
            st.error("Enter at least one positive importance value.")
            return None
        return {d: points[d] / total for d in DOMAINS}
    st.caption("Equal weight: 1/6 per capability (approximately 16.67%). A modelling convention, not an empirical estimate.")
    return dict.fromkeys(DOMAINS, 1 / len(DOMAINS))


def _render_selection(catalogue):
    options = ["Manual selection", *STRATEGIES]
    strategy = st.selectbox("Portfolio selection", options, key="p01_strategy")
    if strategy == "Manual selection":
        return st.multiselect("Select interventions", list(catalogue), key="p01_interventions",
                              format_func=lambda j: f"{j} · {catalogue[j].name} ({catalogue[j].cost:g} units)")
    selected = list(STRATEGIES[strategy])
    st.caption("Fixed illustrative portfolio — switch to Manual selection to choose different packages.")
    st.write(", ".join(f"{j} · {catalogue[j].name}" for j in selected))
    return selected


def _render_results(result, catalogue):
    baseline = result["baseline_scores"]
    importance = result["weights"]
    st.subheader("3. Scenario results")
    columns = st.columns(3)
    columns[0].metric("Baseline RCI", f"{result['baseline_rci']:.2f}/100")
    columns[1].metric("Budget used (units)", f"{result['total_cost']:g}")
    remaining = result["remaining_budget"]
    columns[2].metric("Remaining budget (units)" if remaining >= 0 else "Budget shortfall (units)", f"{abs(remaining):g}")
    if result["budget_utilisation"] is not None:
        st.caption(f"Budget utilisation: {result['budget_utilisation']:.1f}%")
    else:
        st.caption("Budget utilisation: not applicable when the budget is zero.")
    if not result["feasible"]:
        st.error("Portfolio infeasible. No post-intervention scores are calculated.")
        for violation in result["constraint_violations"]:
            st.write(f"• {violation}")
        st.caption("Review the budget and prerequisite IDs in the intervention catalogue; selection is not changed automatically.")
        st.dataframe(pd.DataFrame({"Capability": list(LABELS.values()),
                                  "Baseline score": [round(baseline[d], 2) for d in DOMAINS],
                                  "Weight (%)": [round(100 * importance[d], 2) for d in DOMAINS]}),
                     hide_index=True)
        return

    st.success("Portfolio feasible under the configured budget and prerequisite assumptions.")
    post = result["simulated_scores"]
    columns = st.columns(3)
    columns[0].metric("Simulated RCI", f"{result['simulated_rci']:.2f}/100",
                      f"{result['rci_change']:+.2f} index points", delta_color="off")
    columns[1].metric("Lowest simulated capability", f"{result['minimum_domain_score']:.2f}/100")
    efficiency = result["gain_per_budget_unit"]
    columns[2].metric("Modelled gain per unit", f"{efficiency:.3f}" if efficiency is not None else "N/A")
    st.caption("Modelled gain per unit is not financial ROI or measured cost-effectiveness.")

    fig = go.Figure([
        go.Bar(name="Baseline", x=list(LABELS.values()), y=[baseline[d] for d in DOMAINS],
               marker_color="#7994AA", hovertemplate="%{x}: %{y:.2f}<extra>Baseline</extra>"),
        go.Bar(name="Simulated", x=list(LABELS.values()), y=[post[d] for d in DOMAINS],
               marker_color="#216F76", hovertemplate="%{x}: %{y:.2f}<extra>Simulated</extra>"),
    ])
    fig.update_layout(barmode="group", yaxis=dict(range=[0, 100], title="Capability score (0–100)"),
                      xaxis=dict(tickangle=-20), legend=dict(orientation="h", y=1.13),
                      margin=dict(t=50, b=90, l=15, r=15), height=390)
    st.plotly_chart(fig, width="stretch", key="p01_simulated_chart")
    st.dataframe(pd.DataFrame({
        "Capability": list(LABELS.values()),
        "Baseline": [round(baseline[d], 2) for d in DOMAINS],
        "Simulated": [round(post[d], 2) for d in DOMAINS],
        "Change (points)": [round(result["domain_score_changes"][d], 2) for d in DOMAINS],
        "Weight (%)": [round(100 * importance[d], 2) for d in DOMAINS],
    }), hide_index=True)

    with st.expander("Calculation and selected assumptions"):
        st.write("RCI is the weighted sum of the six capability scores. Each selected package adds assumed effects to affected domains; scores are capped at 100.")
        st.write("See Model, methodology & data sources for the scoring formula, original datasets, and academic rationale. Numerical effects are illustrative rather than sourced treatment estimates.")
        st.write("Selected interventions: " + (", ".join(catalogue[j].name for j in result["selected_interventions"]) or "None"))
        st.caption("Default intervention effectiveness multiplier: 1.0. Explore alternative assumptions in the Strategy comparison tab.")


def render_simulator(assessment_scores, assessment_confirmed):
    """Render a single scenario while leaving model computation to Stage 3 modules."""
    st.header("Transformation scenario")
    st.caption(f"Research prototype · deterministic model v{MODEL_VERSION} · synthetic assumptions · sector-general")
    st.info("Explore hypothetical transformation investments. This is not a validated readiness instrument or a forecast of real organisational improvement. Do not enter confidential or patient-identifiable information.")
    try:
        profiles = load_profiles()
        catalogue = load_interventions()
    except (OSError, ValueError, KeyError, TypeError) as exc:
        st.error(f"Simulation configuration unavailable: {exc}")
        return

    st.subheader("1. Organisational profile and priorities")
    left, right = st.columns(2)
    with left:
        baseline = _render_profile(profiles, assessment_scores, assessment_confirmed)
    with right:
        importance = _render_weights()
    st.subheader("2. Transformation investment")
    budget = st.number_input("Transformation budget (hypothetical units)", min_value=0, max_value=1_000_000,
                             value=60, step=1, key="p01_budget")
    selected = _render_selection(catalogue)
    with st.expander("Intervention catalogue · costs, dependencies and assumed effects", expanded=True):
        st.dataframe(_catalogue_table(catalogue), hide_index=True)
        st.caption("All costs, effects and durations originate in the Stage 2 synthetic intervention catalogue; none is empirically calibrated. Durations are descriptive; the model does not simulate a schedule.")
    if baseline is None or importance is None:
        st.info("Complete the baseline and strategic priorities to evaluate this portfolio.")
        return
    try:
        result = simulate(baseline, budget, selected, catalogue, strategic_weights=importance)
    except ValueError as exc:
        st.error(f"Scenario could not be evaluated: {exc}")
        return
    _render_results(result, catalogue)
    st.caption("One portfolio at a time. Use the Strategy comparison tab to compare alternatives and test sensitivity under these same conditions.")
    # Pass the live, validated context (including an infeasible selection) to
    # Stage 5; no separate or stale copy of the scenario is stored.
    profile_key = st.session_state["p01_profile"]
    profile_name = (profiles[profile_key]["name"] if profile_key in profiles else
                    {"assessment": "Current maturity assessment", "custom": "Custom hypothetical profile"}[profile_key])
    return {"baseline": result["baseline_scores"], "budget": result["budget"],
            "weights": result["weights"], "selected": result["selected_interventions"],
            "catalogue": catalogue, "profile_id": profile_key, "profile_label": profile_name,
            "weight_label": st.session_state["p01_weights"], "result": result}
