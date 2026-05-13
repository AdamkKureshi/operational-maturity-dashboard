import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from scoring_engine import (
    load_model,
    calculate_scores,
    get_maturity_stage,
    generate_recommendations
)


st.set_page_config(
    page_title="Operational Maturity Assessment Dashboard",
    page_icon="📊",
    layout="wide"
)


MODEL_PATH = "maturity_model.json"


@st.cache_data
def load_maturity_model():
    return load_model(MODEL_PATH)


model = load_maturity_model()


st.title("Operational Maturity Assessment Dashboard")

st.caption(
    "A lightweight business transformation and operational diagnostics tool "
    "for assessing governance, process maturity, analytics visibility, "
    "automation readiness, documentation practices, and workforce resilience."
)


with st.sidebar:
    st.header("Assessment Details")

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


responses = {}


st.subheader("1. Maturity Self-Assessment")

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
                key=f"{domain['id']}_{question['id']}"
            )

            domain_scores.append(score)

        responses[domain["id"]] = {
            "name": domain["name"],
            "scores": domain_scores
        }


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