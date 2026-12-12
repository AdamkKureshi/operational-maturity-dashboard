# P01 mathematical model v0.1

## Purpose and boundaries

P01 extends the operational maturity dashboard into a research-informed decision-support prototype. Its purpose is to explore how baseline capabilities, budget limits, selected interventions and strategic preferences affect hypothetical capability profiles. It is not a predictive model, a validated readiness instrument or an optimisation service.

The six existing domain indicators are heuristic proxies. Change commitment, change efficacy, actual transformation outcomes, and realised economic value are not measured. The index is a constructed composite, not a psychometric score. Synthetic examples contain no patient or real organisation data.

## Model and code

* Baseline: six domain scores in [0, 100], using existing domain IDs.
* Select intervention j at most once, x_j in {0,1}.
* Expenditure C = sum(c_j x_j); require C <= B. Costs are positive hypothetical units.
* Workflow automation I08 requires process redesign I02. This is a feasibility constraint, not a quantified interaction effect.
* Post-intervention score S'_d = min(100, max(0, S_d + sum(lambda_j e_jd x_j))).
* RCI = sum(w_d S_d); post-intervention RCI uses the same weights. Weights are nonnegative and sum to one; default 1/6 each. Change is post RCI minus baseline RCI.
* Multipliers lambda_j are nonnegative, default 1.0. Sensitivity scenarios use 0.75, 1.0 and 1.25.
* Infeasible portfolios return constraint violations and no simulated scores. Zero expenditure/budget ratio outputs use null where undefined.
* Durations are descriptive, not a schedule. No stochastic claims, causal calibration or optimisation.

Configuration files are in `data/`; pure calculation and comparison modules are in `src/`. The engine returns inputs, selected intervention assumptions, model version, outputs and warnings so a result can be reproduced. Internal arithmetic uses floating-point values without display rounding; comparisons of numeric results use tolerance.

### Data contract

Profiles carry an ID, name, description, synthetic flag and exactly six baseline scores. Interventions carry an ID, description, positive cost, descriptive duration, a six-domain effect mapping, prerequisite IDs, assumption source and version. Scenario inputs comprise baseline scores, nonnegative budget, unique selected intervention IDs, optional weights and optional effectiveness multipliers for selected IDs. Results contain a feasibility flag and violations, total and remaining budget, utilisation, baseline and simulated RCI, post scores, domain differences, lowest score, gain per cost unit, and a copy of the selected assumptions. Infeasible scenarios have null simulation-dependent outputs.

## Worked reference

The fictional healthcare baseline is [50, 35, 40, 60, 45, 40], with equal-weight RCI 45. Budget 60. Balanced selects I01, I02 and I07; cost 60; resulting scores [68, 59, 40, 60, 55, 58]; RCI 56.6667; change 11.6667.

The other reference portfolios are technology-first (I03, I04; cost 57; RCI 54.6667), people-first (I05, I06, I07; cost 53; RCI 55.6667), and process-first (I02, I08; cost 55; RCI 54.5). These compare four stated alternatives, not the global optimum. Technology-focused weights [0.1, 0.1, 0.2, 0.4, 0.1, 0.1] yield 65.1 for technology-first and 56.0 for balanced, demonstrating a conditional ranking reversal.

## Verification and reproducibility

From the repository root, run `python -m pytest -q`. The suite covers original scoring, classification gaps, dashboard smoke behaviour, configuration, budget/dependency validation, score bounds, invalid inputs, deterministic calculations, reference scenarios and sensitivity. Passing software checks is not empirical validation. See `requirements-dev.txt` for the intended dependency setup.

## Research rationale

The design draws on Vial (2019), https://doi.org/10.1016/j.jsis.2019.01.003; Warner and Wäger (2019), https://doi.org/10.1016/j.lrp.2018.12.001; Weiner (2009), https://doi.org/10.1186/1748-5908-4-67; Brynjolfsson and Hitt (2000), https://doi.org/10.1257/jep.14.4.23; and OECD/JRC (2008), https://doi.org/10.1787/9789264043466-en. These sources motivate the model structure, not its numeric assumptions.

The project owner approved the staged concept, sector-general scope, illustrative healthcare case and mathematical model before implementation. AI assistance was used to formulate the specification, implement and test the engine; personal mastery or empirical research is not implied.
