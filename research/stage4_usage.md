# Stage 4 local interface guide

## Status

The original assessment and Stage 4 simulator are available in separate tabs in the local Streamlit application. The public GitHub repository and existing live demo are unchanged; the simulator has not been deployed. The mathematical engine and default assumptions are unchanged from Stage 3.

## Run locally

From the repository root, using the isolated Python environment on Windows:

    .\venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1

Open the local address shown by Streamlit. This is a local development session, not publication or cloud deployment.

## Demonstration workflow

1. Open **Maturity assessment** to use the existing 18 ratings, bar/radar charts, recommendations and CSV summary.
2. Open **Transformation simulator**. The default fictional regulated healthcare profile has RCI 45.00.
3. Keep the budget at 60 hypothetical units and the weights at Equal (reference).
4. Select the Balanced reference portfolio: I01, I02 and I07. Expenditure is 60, remaining budget is zero, simulated RCI is 56.67. The chart and table distinguish baseline and simulated capabilities.
5. Set the budget to 59. The portfolio becomes infeasible and its post-intervention scores disappear. Restore 60.
6. Select Manual selection and choose I08 without I02. The missing prerequisite is explicitly reported. Choose I02 as well and set budget to 55 for a feasible process-first scenario with RCI 54.50.
7. Select Technology-first, change the strategic weights to Technology-focused, and restore budget 60. The simulated RCI is 65.10; the baseline under these weights is 49.00. These values reflect the approved synthetic assumptions, not empirical outcomes.
8. To reuse an assessment, review all 18 ratings and select the confirmation checkbox in the assessment tab. Select Current maturity assessment as the baseline in the simulation tab. Changing any rating clears confirmation and prevents unconfirmed reuse. The original assessment preview and CSV remain available.
9. Alternatively, select a custom hypothetical profile (six direct 0–100 scores) or custom relative importance points, which are normalised to sum to one. All-zero importance is invalid.

## Interpretation and boundaries

The RCI is a weighted composite of provisional capability proxies. Domain-level scores remain visible; costs and intervention effects are hypothetical. Durations are descriptive and do not model timing. The single-portfolio interface displays feasible results only; it does not automatically optimise decisions or claim real improvement. Gain per budget unit is not financial return on investment. No participant recruitment, patient data collection, research logging or persistent scenario storage is included.

Stage 5 will introduce dedicated side-by-side portfolio comparison and interactive deterministic sensitivity analysis. Research-mode exports and deployment are not part of Stage 4.

## Automated verification

Run `python -m pytest -q` from the repository root (or use the isolated interpreter above). Streamlit AppTest exercises the original assessment UI, tabs, charts and download control; synthetic and custom baselines; assessment confirmation and reset; manual intervention selection and all reference strategies; budget and prerequisite violations; stale result suppression; custom weights and zero-weight rejection. The original engine and exhaustive subset checks remain part of the suite.
