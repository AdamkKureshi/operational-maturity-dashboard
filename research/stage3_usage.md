# Running the Stage 3 engine locally

The simulation engine is intentionally separate from Streamlit. From the repository root, use a Python interpreter with the development dependencies installed and run:

    python -m pytest -q

For a minimal interactive example in a Python session:

    from src.intervention_catalogue import load_interventions, load_profiles
    from src.scenario_analysis import STRATEGIES, compare_portfolios
    catalogue = load_interventions()
    baseline = load_profiles()["regulated_healthcare"]["baseline_scores"]
    results = compare_portfolios(baseline, 60, STRATEGIES, catalogue)
    for label, result in results.items():
        score = result["simulated_rci"]
        print(label, result["total_cost"], round(score, 2) if score is not None else "Infeasible")

Expected results:

    Technology-first 57.0 54.67
    People-first 53.0 55.67
    Process-first 55.0 54.5
    Balanced 60.0 56.67

All assumed scores and costs are synthetic. Try changing the budget from 60 to 55; the technology-first and balanced portfolios become infeasible, so their simulated RCI values are null rather than misleading numeric estimates.

The original dashboard can be run locally using its existing command: `streamlit run app.py`. Stage 3 does not add a simulation screen. The next stage will integrate the verified engine.
