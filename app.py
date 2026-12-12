from pathlib import Path

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from scoring_engine import (
    load_model,
    normalize_score,
    calculate_scores,
    get_maturity_stage,
    generate_recommendations
)
from src.streamlit_simulator import render_simulator
from src.streamlit_comparison import render_comparison
from src.streamlit_research import render_research
from src.streamlit_methodology import render_methodology


st.set_page_config(
    page_title="Digital Transformation Readiness Simulator",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed",
)


MODEL_PATH = Path(__file__).resolve().with_name("maturity_model.json")


@st.cache_data
def load_maturity_model():
    return load_model(MODEL_PATH)


model = load_maturity_model()


st.title("Digital Transformation Readiness Simulator")

st.caption(
    "A research-informed extension of the Operational Maturity Assessment Dashboard. "
    "Explore organisational capabilities, budget-constrained investment and hypothetical transformation outcomes."
)
st.info("Public demonstration: use fictional organisation names, assessor details and hypothetical ratings only. "
        "Do not enter personal, patient-identifiable or confidential organisational information.")


with st.sidebar:
    st.header("Assessment Details")
    st.caption("Applies to the original maturity assessment only.")

    organization = st.text_input(
        "Organization / Unit Name",
        "Sample Organization"
    )

    assessor = st.text_input(
        "Assessed By",
        "Business Analyst"
    )

    st.markdown("---")

    st.info(
        "Score each domain from 1 to 5 based on the current operating reality."
    )



def reset_assessment_confirmation():
    """Changed inputs require explicit review before simulation reuse."""
    st.session_state["assessment_confirmed"] = False


assessment_tab, simulator_tab, comparison_tab, research_tab, methodology_tab = st.tabs([
    "Maturity assessment", "Transformation simulator", "Strategy comparison", "Research exports",
    "Model, methodology & data sources"
])
with assessment_tab:
    responses = {}


    st.subheader("1. Maturity Self-Assessment")
    st.caption("Original Operational Maturity Assessment Dashboard · six capability domains and 18 review items.")
    st.caption("These are author-developed, unvalidated indicators. Three equal-weight ratings per domain are rescaled to 0–100; see Model, methodology & data sources for the formula and origins.")
    st.caption("Rating guidance: 1 not established · 2 emerging · 3 partially established · 4 established · 5 institutionalised.")

    for domain in model["domains"]:

        with st.expander(domain["name"], expanded=True):

            st.write(domain["description"])

            domain_scores = []

            for question in domain["questions"]:

                score = st.slider(
                    question["text"],
                    min_value=1,
                    max_value=5,
                    value=3,
                    key=f"{domain['id']}_{question['id']}",
                    on_change=reset_assessment_confirmation
                )

                domain_scores.append(score)

            responses[domain["id"]] = {
                "name": domain["name"],
                "scores": domain_scores
            }


    assessment_confirmed = st.checkbox(
        "I reviewed all 18 ratings and confirm them for simulation use.",
        key="assessment_confirmed"
    )
    if not assessment_confirmed:
        st.info("The results below are a preview until ratings are reviewed. You can still use the original assessment and CSV export.")

    results = calculate_scores(responses)

    overall_score = results["overall_score"]

    stage = get_maturity_stage(
        overall_score,
        model["stages"]
    )

    recommendations = generate_recommendations(
        results,
        model
    )


    st.markdown("---")

    st.subheader("2. Assessment Results")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Overall Maturity Score",
            f"{overall_score:.1f}/100"
        )

    with col2:
        st.metric(
            "Maturity Stage",
            stage["name"]
        )

    with col3:
        st.metric(
            "Priority Domains",
            len(recommendations)
        )


    st.progress(overall_score / 100)

    st.write(stage["description"])


    domain_df = pd.DataFrame([
        {
            "Domain": item["name"],
            "Score": item["score"],
            "Stage": get_maturity_stage(item["score"], model["stages"])["name"]
        }
        for item in results["domain_scores"]
    ])


    left, right = st.columns(2)

    with left:

        st.subheader("Domain Scores")

        fig_bar = px.bar(
            domain_df,
            x="Domain",
            y="Score",
            text="Score",
            range_y=[0, 100],
            title="Operational Maturity by Domain"
        )

        fig_bar.update_traces(
            texttemplate="%{text:.1f}",
            textposition="outside"
        )

        fig_bar.update_layout(
            xaxis_tickangle=-30
        )

        st.plotly_chart(
            fig_bar,
            use_container_width=True
        )


    with right:

        st.subheader("Radar View")

        fig_radar = go.Figure()

        fig_radar.add_trace(
            go.Scatterpolar(
                r=domain_df["Score"],
                theta=domain_df["Domain"],
                fill="toself",
                name="Maturity Score"
            )
        )

        fig_radar.update_layout(
            polar=dict(
                radialaxis=dict(
                    visible=True,
                    range=[0, 100]
                )
            ),
            showlegend=False,
            title="Operational Maturity Radar"
        )

        st.plotly_chart(
            fig_radar,
            use_container_width=True
        )


    st.markdown("---")

    st.subheader("3. Priority Recommendations")

    if recommendations:

        for rec in recommendations:

            st.warning(
                f"**{rec['domain']}** "
                f"(Score: {rec['score']}/100) — "
                f"{rec['recommendation']}"
            )

    else:

        st.success(
            "No critical maturity gaps detected. "
            "Focus on continuous improvement and institutionalization."
        )


    st.markdown("---")

    st.subheader("4. Assessment Summary Table")

    summary_df = domain_df.copy()

    summary_df.loc[len(summary_df.index)] = [
        "Overall",
        overall_score,
        stage["name"]
    ]

    st.dataframe(
        summary_df,
        use_container_width=True
    )


    csv = summary_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Download Assessment Summary as CSV",
        data=csv,
        file_name=f"{organization.lower().replace(' ', '_')}_maturity_assessment.csv",
        mime="text/csv"
    )


    st.markdown("---")

    st.caption(
        "Portfolio MVP: Operational maturity diagnostics, business analysis, "
        "dashboarding, and transformation-oriented systems thinking."
    )

with simulator_tab:
    # Use full precision from the same ratings, not display-rounded assessment values.
    assessment_scores = {
        domain_id: normalize_score(sum(response["scores"]) / len(response["scores"]))
        for domain_id, response in responses.items()
    }
    scenario_context = render_simulator(assessment_scores, assessment_confirmed)

with comparison_tab:
    comparison_snapshot = render_comparison(scenario_context)

with research_tab:
    render_research(scenario_context, comparison_snapshot)

with methodology_tab:
    render_methodology(model, scenario_context)
