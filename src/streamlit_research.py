"""Research exports for synthetic scenarios only; no participant research mode."""

import pandas as pd
import streamlit as st

from .research_export import build_package, csv_tables, json_bytes, replay_package, zip_bytes


def _setting(run):
    parameters = run["parameters"]
    if run["analysis"] == "weighting":
        return parameters["weighting_scheme"]
    if run["analysis"] == "effectiveness":
        scope = parameters["intervention_id"] or "All"
        return f"{scope} × {parameters['multiplier']:g}"
    if run["analysis"] == "budget":
        return f"{parameters['budget']:g} units"
    return "Reference"


def render_research(context, comparison):
    st.header("Research exports and reproducibility")
    st.caption("Synthetic computational experiments only · no participant recruitment, behavioural logging or persistent storage")
    st.caption("The exported catalogue preserves assumed numerical inputs, not empirical observations. Model, methodology & data sources provides the underlying provenance.")
    st.info("Export the active hypothetical scenario and its currently displayed comparison and sensitivity results. The app does not collect or upload research data; download files only if you choose to.")
    if context is None:
        st.warning("Complete the Transformation simulator scenario before preparing a research export.")
        return
    if context["profile_id"] == "assessment":
        st.warning("Research export is disabled for current maturity assessments. Choose a predefined synthetic profile or an explicitly hypothetical custom profile.")
        return
    custom_confirmed = False
    if context["profile_id"] == "custom":
        custom_confirmed = st.checkbox("I confirm all six custom scores are hypothetical and contain no participant, patient or confidential organisational data.",
                                       key="p01_research_custom_confirmed")
        if not custom_confirmed:
            st.warning("Confirm the hypothetical profile before exporting it.")
            return
    try:
        package = build_package(context, comparison, custom_confirmed=custom_confirmed)
        replayed = replay_package(package)
    except (ValueError, TypeError, KeyError) as exc:
        st.error(f"Cannot prepare a reproducible export: {exc}")
        return
    payload = package["payload"]
    scope = payload["scope"]
    st.subheader("1. Export contents")
    columns = st.columns(3)
    columns[0].metric("Recorded computational runs", len(payload["runs"]))
    columns[1].metric("Embedded interventions", len(payload["catalogue"]))
    columns[2].metric("Replayed runs", len(replayed))
    st.caption(f"Profile: {context['profile_label']} · Model v{payload['model_version']} · Export schema v{payload['schema_version']}")
    st.write("Scope: current simulation; comparison " + scope["comparison"].replace("_", " ") +
             "; selected sensitivity " + (scope["active_sensitivity"] or "none") + " (" +
             scope["sensitivity"].replace("_", " ") + ").")
    if scope["sensitivity"] == "not_available":
        st.warning("The active sensitivity has no valid results, so it is marked unavailable in this export. Correct its inputs in Strategy comparison to include results.")
    st.caption("Only the active sensitivity mode is included. To reproduce another mode, select it in Strategy comparison and download another snapshot.")
    st.dataframe(pd.DataFrame([{"Run ID": r["run_id"], "Analysis": r["analysis"], "Portfolio": r["portfolio"],
                                "Setting": _setting(r),
                                "Budget (units)": r["inputs"]["budget"], "Feasible": r["outputs"]["feasible"],
                                "Simulated RCI": r["outputs"]["simulated_rci"]} for r in payload["runs"]]).round(3),
                 hide_index=True, column_config={"Simulated RCI": st.column_config.NumberColumn(format="%.2f")})
    st.success("All included runs have been replayed from the embedded catalogue and matched their exported results.")
    st.code(package["sha256"], language=None)
    st.caption("SHA-256 is a deterministic content checksum, not a digital signature or evidence of real-world validity.")

    st.subheader("2. Download research files")
    files = csv_tables(package)
    columns = st.columns(3)
    columns[0].download_button("Download research package (ZIP)", zip_bytes(package), "p01_research_package.zip",
                               "application/zip", key="p01_research_zip", on_click="ignore")
    columns[1].download_button("Download replayable scenario (JSON)", json_bytes(package), "p01_scenario.json",
                               "application/json", key="p01_research_json", on_click="ignore")
    columns[2].download_button("Download run summary (CSV)", files["runs.csv"], "p01_runs.csv",
                               "text/csv", key="p01_research_csv", on_click="ignore")
    st.caption("The ZIP includes the JSON manifest, run-level and domain-level CSV tables, full intervention assumptions and opportunity-cost differences. JSON retains full numerical precision; CSV blanks represent unavailable outputs.")
    with st.expander("Offline replay and research boundaries"):
        st.code('python -m src.research_export p01_scenario.json', language="powershell")
        st.write("Run from the local repository using model v0.1. The replay checks the content checksum, version and every run against the embedded assumptions.")
        st.write("Research export is not a participant study. Names, assessor details, questionnaire responses, session identifiers, decision times, confidence ratings and behavioural logs are not included. No data is stored on the server by the research export module.")
