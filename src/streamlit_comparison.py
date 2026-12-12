"""Stage 5 comparison and deterministic sensitivity presentation."""

from math import isclose

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from .scenario_analysis import (STRATEGIES, budget_sensitivity, compare_portfolios,
                                effectiveness_sensitivity, opportunity_cost, weighting_sensitivity)
from .simulation_engine import DOMAINS, simulate
from .streamlit_simulator import LABELS, TECHNOLOGY_WEIGHTS

CURRENT = "Current simulator selection"


def _score(value):
    return f"{value:.2f}" if value is not None else "—"


def _leaders(results):
    """All tied leaders among the displayed feasible alternatives only."""
    feasible = {label: r["simulated_rci"] for label, r in results.items() if r["feasible"]}
    if not feasible:
        return []
    high = max(feasible.values())
    return [label for label, value in feasible.items() if isclose(value, high, rel_tol=0, abs_tol=1e-9)]


def _context_table(context):
    st.dataframe(pd.DataFrame({
        "Capability": list(LABELS.values()),
        "Baseline": [round(context["baseline"][d], 2) for d in DOMAINS],
        "Strategic weight (%)": [round(context["weights"][d] * 100, 2) for d in DOMAINS],
    }), hide_index=True)


def _comparison_table(results):
    feasible = [r["simulated_rci"] for r in results.values() if r["feasible"]]
    return pd.DataFrame([{
        "Portfolio": label,
        "Interventions": ", ".join(r["selected_interventions"]) or "None",
        "Feasibility": "Feasible" if r["feasible"] else "Infeasible",
        "Cost (units)": r["total_cost"],
        "Remaining budget (units)": r["remaining_budget"],
        "Utilisation (%)": r["budget_utilisation"],
        "RCI rank": 1 + sum(score > r["simulated_rci"] and
                            not isclose(score, r["simulated_rci"], rel_tol=0, abs_tol=1e-9)
                            for score in feasible) if r["feasible"] else None,
        "Simulated RCI": r["simulated_rci"],
        "RCI change": r["rci_change"],
        "Lowest capability": r["minimum_domain_score"],
        "Gain per unit": r["gain_per_budget_unit"],
        "Constraint violations": "; ".join(r["constraint_violations"]) or "None",
    } for label, r in results.items()]).round(3)


def _render_comparison(results, context):
    st.subheader("1. Compare alternative portfolios")
    feasible = {label: r for label, r in results.items() if r["feasible"]}
    leaders = _leaders(results)
    summary = st.columns(3)
    summary[0].metric("Common baseline RCI", _score(next(iter(results.values()))["baseline_rci"]) + "/100")
    summary[1].metric("Feasible alternatives", f"{len(feasible)}/{len(results)}")
    summary[2].metric("Highest feasible RCI", _score(max(r["simulated_rci"] for r in feasible.values())) + "/100"
                      if feasible else "N/A")
    st.dataframe(_comparison_table(results), hide_index=True, column_config={
        "Simulated RCI": st.column_config.NumberColumn(format="%.2f"),
        "RCI change": st.column_config.NumberColumn(format="%.2f"),
        "Lowest capability": st.column_config.NumberColumn(format="%.2f"),
        "Utilisation (%)": st.column_config.NumberColumn(format="%.1f"),
        "Gain per unit": st.column_config.NumberColumn(format="%.3f"),
    })
    st.caption("Ranks use simulated RCI among displayed feasible alternatives only; tied results share rank. Blank analytical values denote infeasible portfolios or undefined ratios. Negative remaining budget indicates a shortfall. Gain per unit is not financial ROI.")
    if not feasible:
        st.warning("No displayed portfolios are feasible under the current conditions. Adjust the budget or select another portfolio.")
        return None
    st.success("Highest simulated RCI among displayed feasible alternatives: " + ", ".join(leaders) +
               ". This is not a global optimum or a recommendation.")
    fig = go.Figure(go.Bar(x=list(feasible), y=[r["simulated_rci"] for r in feasible.values()],
                           marker_color="#236F75", text=[_score(r["simulated_rci"]) for r in feasible.values()],
                           textposition="auto"))
    fig.add_hline(y=next(iter(feasible.values()))["baseline_rci"], line_dash="dash", line_color="#8795A1",
                  annotation_text="Baseline RCI")
    fig.update_layout(yaxis=dict(range=[0, 100], title="Readiness Capability Index"),
                      margin=dict(t=30, b=50, l=15, r=15), height=350)
    st.plotly_chart(fig, width="stretch", key="p01_cmp_rci_chart")

    with st.expander("Compare capability profiles", expanded=True):
        st.caption("Each marker represents a distinct capability, not a time step.")
        fig = go.Figure(go.Scatter(name="Baseline", x=list(LABELS.values()),
                                   y=[context["baseline"][d] for d in DOMAINS],
                                   mode="lines+markers", line=dict(dash="dash", color="#8795A1")))
        for label, r in feasible.items():
            fig.add_trace(go.Scatter(name=label, x=list(LABELS.values()),
                                     y=[r["simulated_scores"][d] for d in DOMAINS], mode="lines+markers"))
        fig.update_layout(yaxis=dict(title="Capability score", range=[0, 100]),
                          xaxis=dict(tickangle=-20), legend=dict(orientation="h", y=1.2),
                          margin=dict(t=80, b=90, l=15, r=15), height=420)
        st.plotly_chart(fig, width="stretch", key="p01_cmp_capability_chart")
        data = {"Capability": list(LABELS.values()), "Baseline": [context["baseline"][d] for d in DOMAINS]}
        data.update({label: [r["simulated_scores"][d] for d in DOMAINS] for label, r in feasible.items()})
        st.dataframe(pd.DataFrame(data).round(2), hide_index=True)

    with st.expander("Opportunity cost relative to a selected alternative"):
        labels = list(results)
        reference = st.selectbox("Selected comparison reference", labels, key="p01_cmp_reference")
        if not results[reference]["feasible"]:
            st.warning("The selected reference is infeasible; no opportunity-cost differences can be calculated.")
            return reference
        rows = [{"Compared alternative": label, "Alternative minus reference (RCI points)":
                 opportunity_cost(results[reference], r)}
                for label, r in feasible.items() if label != reference]
        if rows:
            st.dataframe(pd.DataFrame(rows).round(2), hide_index=True)
            st.caption("Positive values denote a higher simulated RCI than the selected reference. Negative values denote a lower RCI. Compare costs and domain trade-offs as well; these are not financial opportunity costs.")
        else:
            st.info("Select at least two feasible alternatives to calculate differences.")
        return reference


def _effectiveness_view(context, portfolios):
    st.caption("Change assumed effect sizes while holding the profile, budget, selected portfolio and weights fixed. These are deterministic scenarios, not confidence intervals or probability estimates.")
    names = list(portfolios)
    target = st.selectbox("Portfolio for effectiveness sensitivity", names,
                          index=names.index("Balanced") if "Balanced" in names else 0, key="p01_eff_portfolio")
    selection = portfolios[target]
    mode = st.selectbox("Effectiveness scope", ["All selected interventions", "One selected intervention"],
                        key="p01_eff_scope")
    intervention = None
    if mode == "One selected intervention":
        if not selection:
            st.info("This portfolio has no interventions to vary.")
            return
        intervention = st.selectbox("Intervention to vary", list(selection), key="p01_eff_intervention",
                                    format_func=lambda j: f"{j} · {context['catalogue'][j].name}")
    low, high = st.columns(2)
    lower = low.number_input("Lower effectiveness multiplier", 0.0, 1.0, 0.75, 0.05, key="p01_eff_low")
    upper = high.number_input("Higher effectiveness multiplier", 1.0, 2.0, 1.25, 0.05, key="p01_eff_high")
    factors = sorted({lower, 1.0, upper})
    kwargs = dict(strategic_weights=context["weights"])
    args = (context["baseline"], context["budget"], selection, context["catalogue"])
    if intervention is None:
        results = effectiveness_sensitivity(*args, factors=factors, **kwargs)
    else:
        results = {factor: simulate(*args, **kwargs, effectiveness_multipliers={intervention: factor})
                   for factor in factors}
    rows = [{"Effectiveness multiplier": factor, "Feasibility": "Feasible" if r["feasible"] else "Infeasible",
             "Simulated RCI": r["simulated_rci"], "RCI change": r["rci_change"],
             "Constraint violations": "; ".join(r["constraint_violations"]) or "None"}
            for factor, r in results.items()]
    st.dataframe(pd.DataFrame(rows).round(2), hide_index=True)
    snapshot = {"dimension": "effectiveness", "runs": [
        {"label": target, "parameters": {"multiplier": factor, "intervention_id": intervention},
         "result": r} for factor, r in results.items()]}
    if not any(r["feasible"] for r in results.values()):
        st.warning("This portfolio is infeasible for every effectiveness scenario under the fixed budget and prerequisites.")
        return snapshot
    fig = go.Figure(go.Scatter(x=list(results), y=[r["simulated_rci"] for r in results.values()],
                               mode="lines+markers", line_color="#236F75", connectgaps=False))
    fig.update_layout(xaxis_title="Effectiveness multiplier (1.0 = reference)",
                      yaxis_title="Simulated RCI", yaxis_range=[0, 100],
                      margin=dict(t=15, b=50, l=15, r=15), height=310)
    st.plotly_chart(fig, width="stretch", key="p01_eff_chart")
    return snapshot


def _weight_view(context, portfolios):
    st.caption("Each weighting scheme is applied consistently to every portfolio and its baseline. Compare rankings within a scheme, not score changes across different definitions.")
    schemes = {"Equal weights": None, "Technology-focused": TECHNOLOGY_WEIGHTS, "Current simulator weights": context["weights"]}
    by_scheme = {name: {} for name in schemes}
    for label, selection in portfolios.items():
        results = weighting_sensitivity(context["baseline"], context["budget"], selection,
                                        context["catalogue"], schemes)
        for name, result in results.items():
            by_scheme[name][label] = result
    rows = [{"Portfolio": label, **{name: results[label]["simulated_rci"] for name, results in by_scheme.items()}}
            for label in portfolios]
    st.dataframe(pd.DataFrame(rows).round(2), hide_index=True)
    leader_rows = [{"Weighting scheme": name, "Baseline RCI": next(iter(results.values()))["baseline_rci"],
                    "Highest among feasible alternatives": ", ".join(_leaders(results)) or "None feasible"}
                   for name, results in by_scheme.items()]
    st.dataframe(pd.DataFrame(leader_rows).round(2), hide_index=True)
    leaders = [tuple(_leaders(r)) for r in by_scheme.values() if _leaders(r)]
    if len(set(leaders)) > 1:
        st.info("The highest-ranked displayed portfolio changes across weighting schemes. This reflects different strategic priorities, not an empirical superiority claim.")
    fig = go.Figure()
    palette = ["#236F75", "#7892AA", "#C18C50"]
    for i, (name, results) in enumerate(by_scheme.items()):
        fig.add_bar(name=name, x=list(results), y=[r["simulated_rci"] for r in results.values()],
                    marker_color=palette[i])
    fig.update_layout(barmode="group", yaxis=dict(range=[0, 100], title="Simulated RCI"),
                      legend=dict(orientation="h", y=1.17), margin=dict(t=65, b=50, l=15, r=15), height=350)
    if any(r["feasible"] for r in next(iter(by_scheme.values())).values()):
        st.plotly_chart(fig, width="stretch", key="p01_weight_cmp_chart")
    return {"dimension": "weighting", "runs": [
        {"label": label, "parameters": {"weighting_scheme": name}, "result": result}
        for name, scheme_results in by_scheme.items() for label, result in scheme_results.items()]}


def _parse_budgets(raw):
    parts = [part.strip() for part in raw.split(",")]
    if not parts or len(parts) > 15 or any(not part.isascii() or not part.isdecimal() or len(part) > 7 for part in parts):
        raise ValueError("Enter up to 15 non-negative whole numbers separated by commas.")
    values = sorted({int(part) for part in parts})
    if not values or values[-1] > 1_000_000:
        raise ValueError("Budget levels must be between 0 and 1,000,000 units.")
    return values


def _budget_view(context, portfolios):
    st.caption("Only the budget changes. Fixed portfolios that exceed a budget or fail a prerequisite remain infeasible; the engine does not replace or optimise them.")
    raw = st.text_input("Budget levels (comma-separated units)", "50, 53, 55, 57, 60", key="p01_budget_levels")
    try:
        budgets = sorted(set(_parse_budgets(raw)) | {int(context["budget"])})
    except ValueError as exc:
        st.error(str(exc))
        return
    st.caption("The current simulator budget is always included.")
    results = {label: budget_sensitivity(context["baseline"], budgets, selection, context["catalogue"],
                                         strategic_weights=context["weights"])
               for label, selection in portfolios.items()}
    rows = []
    for budget in budgets:
        row = {"Budget (units)": budget}
        for name, sweep in results.items():
            row[name] = _score(sweep[budget]["simulated_rci"]) if sweep[budget]["feasible"] else "Infeasible"
        row["Feasible portfolios"] = sum(sweep[budget]["feasible"] for sweep in results.values())
        rows.append(row)
    st.dataframe(pd.DataFrame(rows), hide_index=True)
    fig = go.Figure()
    for name, sweep in results.items():
        fig.add_trace(go.Scatter(name=name, x=budgets, y=[sweep[b]["simulated_rci"] for b in budgets],
                                 mode="lines+markers", connectgaps=False))
    if any(row["Feasible portfolios"] for row in rows):
        fig.update_layout(xaxis_title="Budget (hypothetical units)", yaxis_title="Simulated RCI",
                          yaxis_range=[0, 100], legend=dict(orientation="h", y=1.15),
                          margin=dict(t=60, b=50, l=15, r=15), height=350)
        st.plotly_chart(fig, width="stretch", key="p01_budget_cmp_chart")
    else:
        st.warning("None of the displayed portfolios is feasible at these budget levels.")
    return {"dimension": "budget", "runs": [
        {"label": name, "parameters": {"budget": budget}, "result": result}
        for name, sweep in results.items() for budget, result in sweep.items()]}


def render_comparison(context):
    st.header("Scenario comparison and sensitivity analysis")
    st.caption("Research prototype · fixed intervention portfolios · deterministic assumptions")
    st.info("All alternatives share the current Transformation simulator profile, budget and strategic weights. Change those settings in that tab to update this analysis. No simulated result is a measured or predicted organisational outcome.")
    st.caption("The reference portfolios and sensitivity settings are illustrative modelling choices. See Model, methodology & data sources for their origins and formulas.")
    if context is None:
        st.warning("Complete the baseline and strategic priorities in the Transformation simulator tab first.")
        return
    st.caption(f"Active profile: {context['profile_label']} · Budget: {context['budget']:g} units · Weights: {context['weight_label']}")
    with st.expander("Common baseline and weights"):
        _context_table(context)
    alternatives = st.multiselect("Reference portfolios to compare", list(STRATEGIES),
                                  default=list(STRATEGIES), key="p01_cmp_portfolios")
    portfolios = {name: STRATEGIES[name] for name in alternatives}
    if st.checkbox("Include current simulator selection", key="p01_cmp_include_current"):
        portfolios[CURRENT] = context["selected"]
    if not portfolios:
        st.info("Choose at least one portfolio to analyse.")
        return
    results = compare_portfolios(context["baseline"], context["budget"], portfolios, context["catalogue"],
                                 strategic_weights=context["weights"])
    reference = _render_comparison(results, context)
    st.subheader("2. Deterministic sensitivity analysis")
    mode = st.radio("Sensitivity dimension", ["Intervention effectiveness", "Strategic weighting", "Budget feasibility"],
                    horizontal=True, key="p01_sensitivity_mode")
    if mode == "Intervention effectiveness":
        sensitivity = _effectiveness_view(context, portfolios)
    elif mode == "Strategic weighting":
        sensitivity = _weight_view(context, portfolios)
    else:
        sensitivity = _budget_view(context, portfolios)
    st.caption("These comparisons are conditional on synthetic costs and effects. No optimisation, empirical calibration, participant data collection or probability modelling is performed.")
    return {"results": results, "opportunity_reference": reference,
            "active_sensitivity": mode, "sensitivity": sensitivity}
