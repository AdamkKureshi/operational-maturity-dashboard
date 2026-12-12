# Stage 5 scenario comparison and sensitivity analysis

## Local demonstration

Use the same local Streamlit command as Stage 4:

    .\venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1

The **Strategy comparison** tab shares the live baseline profile, budget and strategic weights selected in **Transformation simulator**. There is no separately saved or stale scenario. The assessment and single-portfolio simulator remain available in their original tabs.

## Comparing interventions

1. In the simulator select Regulated healthcare, budget 60, Equal (reference) weights.
2. In Strategy comparison select the four reference portfolios. Optionally include the current simulator selection as an additional alternative, including a custom manual portfolio.
3. Review the feasibility, intervention IDs, costs, remaining budget, utilisation, rank, simulated RCI, RCI change, lowest capability and modelled gain per unit. Only feasible alternatives have simulated ranks and outcomes.
4. The capability chart and table compare the six domains for the feasible alternatives; the chart's categorical markers are not time steps.
5. Open Opportunity cost and select a feasible comparison reference. The signed difference is alternative RCI minus reference RCI; it does not represent monetary loss or a global optimality gap.

Reference result (same model and assumptions as Stage 2):

| Portfolio | Cost | Simulated RCI | Rank |
|---|---:|---:|---:|
| Technology-first | 57 | 54.67 | 3 |
| People-first | 53 | 55.67 | 2 |
| Process-first | 55 | 54.50 | 4 |
| Balanced | 60 | 56.67 | 1 |

The opportunity-cost comparison of Balanced relative to Technology-first is +2.00 RCI points. None of these results proves a real-world advantage.

## Sensitivity options

### Intervention effectiveness

Select a displayed portfolio, then vary all selected interventions together or one selected intervention. Define lower and higher multipliers; 1.0 is always the reference. Assumptions other than the selected effectiveness multiplier are held fixed. By default Balanced has RCI 53.75, 56.67 and 59.58 at 0.75, 1.0 and 1.25. The tested range is not a probability distribution or confidence interval.

### Strategic weighting

Apply equal, technology-focused and current simulator weights to the same alternatives. The comparison displays each baseline RCI and the highest feasible alternatives within each scheme. Under equal weights Balanced leads; under technology-focused weights Technology-first leads at 65.10. Comparing rankings is more meaningful than treating changes in index definitions as capability improvements. Tied leading portfolios are all reported; no automatic optimum is asserted.

### Budget feasibility

Enter up to 15 comma-separated hypothetical budget values; the current simulator budget is included automatically. At budgets 50, 53, 55, 57 and 60, respectively 0, 1, 2, 3 and 4 reference portfolios are feasible. Infeasible scenarios have no simulated RCI. The analysis neither replaces an infeasible portfolio nor searches for an optimal portfolio. A higher budget expands or preserves the set of feasible fixed portfolios; it does not increase the score of an unchanged feasible portfolio by itself.

## Interpretive boundaries

Costs and effect sizes remain synthetic, the RCI is a provisional composite, and durations are descriptive. Only displayed feasible alternatives are ranked. Gain per budget unit is a model metric, not actual return on investment. No stochastic inference, forecasting, empirical calibration, participant data logging or deployment is included.

## Verification

Run the full suite from the repository root:

    .\venv\Scripts\python.exe -m pytest -q

The Stage 5 interface tests exercise the common live scenario, reference portfolios, capability display, signed comparison differences, ties, infeasible references and portfolios, global and individual effectiveness, weighting ranking reversals, budget thresholds and invalid entries, and changes to assessments and selected options. Stage 3 mathematical, exhaustive subset and Stage 4 simulator/dashboard tests remain in the regression suite.
