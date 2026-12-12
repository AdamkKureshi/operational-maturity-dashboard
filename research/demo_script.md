# P01 local demonstration script

**Candidate:** v0.1.0-rc.2. **Duration:** approximately five to six minutes. **Data:** fictional only.

Run the application on loopback using the commands in the README. Do not use the original public dashboard link to demonstrate this candidate.

| Step | Action | Expected evidence |
|---|---|---|
| 1 | Open Maturity assessment. Explain the six domains, 18 ratings, equal-weight operational diagnostics and existing recommendations. | All reference ratings 3 yield 50/100. This is an unvalidated preview. |
| 2 | Open Transformation simulator. Choose Regulated healthcare, Equal (reference) weights, budget 60 and Balanced portfolio. | Baseline RCI 45.00; cost 60; simulated RCI 56.67. Domain chart distinguishes baseline and hypothetical values. |
| 3 | Reduce budget to 59. | Infeasible warning, shortfall 1, no simulated score. Restore budget 60. |
| 4 | Open Strategy comparison with all four reference portfolios. | Four feasible portfolios; Balanced has highest displayed equal-weight RCI, not globally optimal. |
| 5 | Select Strategic weighting sensitivity. | Technology-first leads under technology-focused weights at 65.10; Balanced leads under equal weights. Explain conditional rankings, not a causal finding. |
| 6 | Open Research exports. | 17 runs included and replayed: one current scenario, four comparisons and twelve weighting runs. |
| 7 | Download the replayable JSON and run the offline verifier. | All 17 saved calculations replay against the embedded catalogue. |
| 8 | Open Model, methodology & data sources. Show the source overview, exact weights and the two datasets. | The source of each number is visible: equal weights are conventional, technology weights are hypothetical, and the catalogue and profiles are synthetic. Academic sources motivate model structure, not numeric effects. |

Close by noting that intervention costs and effects are synthetic and the six domains are provisional proxies. No empirical validation, participant data or live P01 deployment is claimed.

## Supporting screenshots

- [Assessment](../assets/screenshots/p01/01_assessment.png)
- [Assessment results](../assets/screenshots/p01/02_assessment_results.png)
- [Scenario settings](../assets/screenshots/p01/03_simulation_settings.png)
- [Scenario results](../assets/screenshots/p01/04_simulation_results.png)
- [Portfolio comparison](../assets/screenshots/p01/05_strategy_comparison.png)
- [Weighting sensitivity](../assets/screenshots/p01/06_weighting_sensitivity.png)
- [Research export preview](../assets/screenshots/p01/07_research_exports.png)
- [Download controls and checksum](../assets/screenshots/p01/08_research_downloads.png)
- [Narrow-screen export review](../assets/screenshots/p01/09_narrow_research.png)
- [Budget violation and suppressed results](../assets/screenshots/p01/10_infeasible_portfolio.png)
- [Intervention effectiveness sensitivity](../assets/screenshots/p01/11_effectiveness_sensitivity.png)
- [Budget feasibility sensitivity](../assets/screenshots/p01/12_budget_sensitivity.png)
- [Methodology and data provenance](../assets/screenshots/p01/13_methodology_sources.png)
- [Exact weighting schemes](../assets/screenshots/p01/14_methodology_weights.png)
- [Synthetic datasets and intervention matrix](../assets/screenshots/p01/15_methodology_datasets.png)
- [Worked formulas and calculations](../assets/screenshots/p01/16_methodology_calculations.png)
