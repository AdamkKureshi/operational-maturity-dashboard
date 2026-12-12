"""User-facing provenance, measurement and model transparency for P01 v0.1."""

import pandas as pd
import streamlit as st

from scoring_engine import normalize_score
from .intervention_catalogue import load_interventions, load_profiles
from .scenario_analysis import STRATEGIES
from .simulation_engine import DOMAINS, MODEL_VERSION, simulate, weights
from .streamlit_simulator import LABELS, TECHNOLOGY_WEIGHTS


def _source_overview():
    st.subheader("1. Where do the numbers come from?")
    st.markdown("""
| Part of the tool | Origin in this prototype |
|---|---|
| Six assessment domains and 18 items | Original author-developed Operational Maturity Assessment Dashboard; conceptually reviewed against the literature |
| Scoring formula and maturity bands | Transparent arithmetic and conventional cutoffs; not calibrated against organisational outcomes |
| Equal weights | modelling convention: each of six domains receives one sixth |
| Technology-focused weights | deliberately constructed scenario preference, not a coefficient estimated by research |
| Four predefined profiles | fictional capability vectors constructed for P01; not a sample of real organisations |
| Eight intervention packages | Stage 2 illustrative costs, additive effects, durations and prerequisites; not empirical estimates |
| Custom profiles and preferences | hypothetical values supplied by the user |
| Calculated outcomes | deterministic outputs of the documented mathematical model |
""")
    st.info("The literature informs what we model and why. It does not supply the numerical values used for profile scores, intervention costs, effect sizes, durations, or strategic weights. No survey, external empirical dataset, machine-learning training, or participant study underlies these defaults.")


def _measurement(model):
    st.subheader("2. Assessment and measurement")
    st.write("The original assessment describes reported operational practices. The literature motivates considering people, processes, governance and technology together; the questionnaire itself is an author-developed, unvalidated instrument, not a standardised digital-readiness scale.")
    with st.expander("Six domains and all 18 original questionnaire items"):
        rows = [{"Domain": LABELS[domain["id"]], "Item ID": item["id"], "Assessment statement": item["text"]}
                for domain in model["domains"] for item in domain["questions"]]
        st.dataframe(pd.DataFrame(rows), hide_index=True)
    st.markdown("**How a 1–5 rating becomes a score out of 100.** The three ratings in a domain contribute equally. Their average is linearly rescaled from 1–5 to 0–100. This assumes the response steps are approximately equally spaced.")
    st.latex(r"S_d = 25(\overline{x}_d-1)")
    score = normalize_score((2 + 3 + 4) / 3)
    st.write(f"Worked example: ratings 2, 3 and 4 average to 3; 25 × (3 − 1) = {score:g}/100.")
    st.write("The original overall maturity score is the arithmetic mean of the six domain scores. Maturity stages are descriptive labels from the original configuration; intermediate decimal scores are assigned to the next band after each upper boundary.")
    stages = []
    previous = None
    for stage in model["stages"]:
        boundary = f"{stage['min']}–{stage['max']} inclusive" if previous is None else f"> {previous} to {stage['max']} inclusive"
        stages.append({"Classification": stage["name"], "Score range": boundary})
        previous = stage["max"]
    st.dataframe(pd.DataFrame(stages), hide_index=True)
    st.caption(f"The original recommendation threshold is below {model.get('recommendation_threshold', 60)} points. Neither that threshold nor the five maturity bands has been statistically validated.")


def _weighting(context):
    st.subheader("3. Strategic weights and their origin")
    st.write("Weights describe what matters more when combining capability scores. They are preference settings, not measured causal effects. The equal-weight reference treats all domains alike; the technology-focused scenario deliberately puts more emphasis on analytics and digital enablement.")
    equal = weights()
    table = {"Capability": list(LABELS.values()),
             "Equal (reference) %": [100 * equal[d] for d in DOMAINS],
             "Technology-focused %": [100 * TECHNOLOGY_WEIGHTS[d] for d in DOMAINS]}
    if context is not None:
        table["Current simulator %"] = [100 * context["weights"][d] for d in DOMAINS]
    st.dataframe(pd.DataFrame(table), hide_index=True, column_config={
        key: st.column_config.NumberColumn(format="%.2f") for key in table if key != "Capability"
    })
    st.caption("Each equal weight is exactly 1/6; displayed percentages are rounded. Technology-focused weights (10, 10, 20, 40, 10, 10) were chosen to represent a hypothetical strategic emphasis, not borrowed from a published study.")
    st.markdown("**Custom preferences.** If you enter importance points, the app divides each domain's points by the total. For example, points of 20 and 10 for two domains (other domains zero) become weights of 66.67% and 33.33%. At least one value must be positive.")
    st.latex(r"w_d=\frac{p_d}{\sum_k p_k},\qquad RCI=\sum_d w_d S_d")
    st.caption("The OECD/JRC composite-indicator guidance supports documenting and testing weighting choices; it does not prescribe P01's numerical weights. An equal-weight index can conceal a weak capability, so domain scores remain visible.")


def _data(profiles, catalogue):
    st.subheader("4. Datasets and intervention assumptions")
    st.write("All predefined records below are read directly from the same versioned JSON files used by the simulation engine. They are examples designed to contrast different organisational conditions, not measured organisations or intervention outcomes.")
    st.markdown("**Dataset A — Organisational profiles** · `data/organisational_profiles.json`")
    rows = [{"Profile": item["name"], **{LABELS[d]: item["baseline_scores"][d] for d in DOMAINS},
             "Provenance": "Synthetic; constructed for P01"} for item in profiles.values()]
    st.dataframe(pd.DataFrame(rows), hide_index=True)
    st.caption("The healthcare profile is fictional. The Current maturity assessment option instead reuses reviewed, self-reported scores; it is not an empirical validation dataset and cannot be used for research export. A custom hypothetical profile is user-defined.")
    st.markdown("**Dataset B — Intervention catalogue** · `data/interventions.json`")
    rows = [{"ID": item.id, "Intervention": item.name, "Cost (units)": item.cost,
             "Duration (months)": item.duration_months, **{LABELS[d]: item.effects[d] for d in DOMAINS},
             "Requires": ", ".join(item.prerequisites) or "None"}
            for item in catalogue.values()]
    st.dataframe(pd.DataFrame(rows), hide_index=True)
    st.caption("The six capability columns in this table are assumed score-point effects (not percentages or empirical treatment estimates). A zero means no effect is specified in this model, not proof of no real effect.")
    with st.expander("Intervention provenance and design rationale"):
        st.write("The catalogue maps each investment to one or more plausible operational capability targets. For example, process redesign targets procedures and documentation; cross-training targets workforce continuity. The specific numeric values were assigned in the approved Stage 2 illustrative specification so users can explore competing portfolios. They are not results of expert elicitation, cost studies, effect studies or statistical modelling.")
        st.dataframe(pd.DataFrame([{"ID": item.id, "Intervention": item.name, "Design purpose": item.description,
                                   "Assumption source": item.assumption_source, "Model version": item.version}
                                  for item in catalogue.values()]), hide_index=True)
        st.write("Costs are generic budget units, not currency or vendor quotations. Durations are descriptive, not a simulated schedule. The rule requiring process redesign before workflow automation is a simplified feasibility assumption, not a universal rule.")


def _calculation(profiles, catalogue):
    st.subheader("5. How the calculations work")
    st.markdown("**Step A — Feasibility.** Add the costs of selected interventions and compare the sum with the available budget. Workflow automation also requires process redesign. If a constraint fails, the tool reports it without calculating a hypothetical post-intervention score.")
    st.latex(r"C=\sum_j c_j x_j\le B,\qquad x_j\in\{0,1\}")
    st.markdown("**Step B — Apply assumptions.** Each selected intervention adds its assumed points to the relevant capability. An effectiveness multiplier scales those points; scores are bounded to 0–100. No probability or time-series forecasting is involved.")
    st.latex(r"S'_d=\max\left(0,\min\left(100,S_d+\sum_j\lambda_j e_{jd}x_j\right)\right)")
    st.markdown("**Step C — Summarise.** Use the same strategic weights before and after the intervention. The difference is the simulated RCI gain. Alongside the composite, inspect the individual domain scores and remaining budget.")
    st.latex(r"R_0=\sum_d w_d S_d,\qquad R_1=\sum_d w_d S'_d,\qquad\Delta R=R_1-R_0")
    st.markdown("**Worked example — Synthetic healthcare profile and Balanced portfolio.**")
    try:
        baseline = profiles["regulated_healthcare"]["baseline_scores"]
        selected = STRATEGIES["Balanced"]
        result = simulate(baseline, 60, selected, catalogue)
    except (KeyError, ValueError) as exc:
        st.warning(f"The reference example is unavailable with the active configuration: {exc}")
        return
    if not result["feasible"]:
        st.warning("The reference example is infeasible with the active configuration.")
        return
    c1, c2, c3 = st.columns(3)
    c1.metric("Baseline RCI", f"{result['baseline_rci']:.2f}/100")
    c2.metric("Portfolio cost", f"{result['total_cost']:g} units")
    c3.metric("Simulated RCI", f"{result['simulated_rci']:.2f}/100", f"+{result['rci_change']:.2f} points", delta_color="off")
    st.dataframe(pd.DataFrame([{"Capability": LABELS[d], "Baseline": baseline[d],
                               "Assumed change": result["domain_score_changes"][d],
                               "Simulated": result["simulated_scores"][d]} for d in DOMAINS]), hide_index=True)
    costs = " + ".join(f"{catalogue[j].cost:g}" for j in selected)
    st.write(f"The Balanced portfolio selects {', '.join(catalogue[j].name for j in selected)} "
             f"({costs} = {result['total_cost']:g} units). The hypothetical index changes from "
             f"{result['baseline_rci']:.2f} to {result['simulated_rci']:.2f} under equal weights. "
             "This is arithmetic under stated assumptions, not a forecast or measured improvement.")
    with st.expander("Comparison, gain per unit and sensitivity"):
        st.write("Gain per unit divides the simulated RCI change by the selected intervention cost; it is undefined at zero cost and is not financial ROI. Opportunity differences compare two stated feasible alternatives on the same weighted RCI. Neither measure identifies a universally best portfolio.")
        st.write("Effectiveness sensitivity changes selected multipliers; weighting sensitivity changes the evaluation priorities; budget sensitivity changes which fixed portfolios are feasible. The default 0.75, 1.0 and 1.25 effectiveness settings are illustrative scenarios, not statistical confidence intervals.")


def _research_and_validation():
    st.subheader("6. Research foundations and references")
    st.markdown("""
The following academic literature motivates the conceptual and methodological approach. The model's numbers remain hypothetical.

| Source | What it informs |
|---|---|
| [Vial (2019)](https://doi.org/10.1016/j.jsis.2019.01.003) | Digital transformation as strategic and organisational change |
| [Teece (2007)](https://doi.org/10.1002/smj.640); [Warner & Wäger (2019)](https://doi.org/10.1016/j.lrp.2018.12.001) | Capability development and strategic renewal |
| [Brynjolfsson & Hitt (2000)](https://doi.org/10.1257/jep.14.4.23) | Complementary technology and organisational investments |
| [Weiner (2009)](https://doi.org/10.1186/1748-5908-4-67); [Shea et al. (2014)](https://doi.org/10.1186/1748-5908-9-7) | Psychological change commitment and efficacy — distinct constructs not directly measured here |
| [Michelotto & Joia (2024)](https://doi.org/10.3390/jtaer19040159) | Multidimensional organisational digital transformation readiness |
| [Diamantopoulos & Winklhofer (2001)](https://doi.org/10.1509/jmkr.38.2.269.18845); [OECD/JRC (2008)](https://doi.org/10.1787/9789264043466-en) | Composite indicator construction, weighting and sensitivity |
| [Hevner et al. (2004)](https://doi.org/10.2307/25148625); [Peffers et al. (2007)](https://doi.org/10.2753/MIS0742-1222240302) | Design-science-informed development and evaluation of the artefact |
""")
    st.subheader("7. What is verified and what still needs research?")
    st.markdown("""
**Verified:** the software's arithmetic, budget and prerequisite logic, reproducible scenario exports, and sensitivity behaviour under the specified model.

**Not validated:** the assessment instrument, classifications, strategic importance weights, intervention costs or effects, real financial benefit, actual adoption or transformation outcomes.

**Future research:** review item content and measurement properties using suitable evidence; elicit or estimate realistic costs and intervention effects; investigate alternative weighting/aggregation models; and evaluate real decision usefulness following appropriate ethical approval. No participant data has been collected.

The application's research documentation is available in the local repository under `research/`, especially `research_foundations.md`, `measurement_framework.md`, `mathematical_model.md`, `assumptions_register.md` and `research_data_dictionary.md`.
""")


def render_methodology(model, context):
    st.header("Model, methodology and data sources")
    st.caption(f"Model v{MODEL_VERSION} · Research-informed, synthetic computational prototype")
    _source_overview()
    _measurement(model)
    _weighting(context)
    try:
        profiles, catalogue = load_profiles(), load_interventions()
    except (OSError, ValueError, KeyError, TypeError) as exc:
        st.error(f"The configuration datasets could not be displayed: {exc}")
    else:
        _data(profiles, catalogue)
        _calculation(profiles, catalogue)
    _research_and_validation()
