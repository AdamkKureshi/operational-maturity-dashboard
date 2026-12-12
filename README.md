# Digital Transformation Readiness Simulator

**P01 · v0.1.0 · Research prototype**

A sector-general, research-informed decision-support prototype for exploring how organisational capability profiles, resource constraints and intervention choices affect **hypothetical** digital transformation readiness. It extends the original Operational Maturity Assessment Dashboard rather than replacing it.

**Live P01 demo:** [Digital Transformation Readiness Simulator](https://operational-maturity-dashboard-r7hnetxjmgxsxmk6jnnbrz.streamlit.app/) — public deployment verified 13 December 2026.

**Release branch:** [`p01-release`](https://github.com/AdamkKureshi/operational-maturity-dashboard/tree/p01-release) is the dedicated P01 version of the original repository. The [existing operational dashboard demo](https://operational-maturity-dashboard.streamlit.app/) remains the original application, separate from P01.

## Research problem and question

Organisations often pursue technology investments while governance, workflows, human capability and knowledge systems are unevenly developed. With limited transformation resources, managers must make choices between competing interventions. P01 creates a transparent environment for exploring those choices under documented assumptions.

**Primary research question:** How do baseline organisational capabilities, budget constraints and alternative intervention portfolios influence simulated digital transformation readiness under different organisational conditions?

Supporting questions examine changes in portfolio feasibility, relative strategy rankings, remaining capability gaps and sensitivity to assumed effects and strategic weights. The project is design-science-informed artefact development, not an empirical study or a claim that technology-first or people-first strategies are inherently preferable.

## Implemented functionality

| Application view | Functionality |
|---|---|
| Maturity assessment | Original six-domain, 18-item assessment, scores and maturity classification, bar and radar visualisations, recommendations and summary CSV |
| Transformation simulator | Four synthetic profiles (including fictional healthcare), custom hypothetical profile or confirmed assessment baseline; eight interventions; budget and prerequisite constraints; configurable weights; domain and index results |
| Strategy comparison | Four fixed strategy archetypes plus optional current selection; feasible-only scores and ranks, domain comparisons, signed modelled opportunity differences; deterministic effectiveness, weighting and budget sensitivity |
| Research exports | Synthetic-only versioned JSON, linked CSV tables and ZIP; embedded catalogue, SHA-256 content checksum and independent offline replay |
| Model, methodology & data sources | In-app origins of the assessment, exact weighting schemes, full synthetic datasets, intervention provenance, worked formulas, academic sources and validation boundaries |

The single-assessment input is treated as an informant's rating, not verified organisational evidence. Assessment review is required before reuse for simulation, and research exports are disabled for current assessment baselines. No participant recruitment, confidence or decision-time data, behavioural logging, or persistent research storage is implemented.

## Research foundations

The literature motivates the problem formulation and model structure, not the numerical costs or assumed effects.

| Foundation | Reference and model implication |
|---|---|
| Digital transformation | [Vial (2019)](https://doi.org/10.1016/j.jsis.2019.01.003): organisational and strategic change beyond technology alone |
| Dynamic capabilities | [Teece (2007)](https://doi.org/10.1002/smj.640) and [Warner & Wäger (2019)](https://doi.org/10.1016/j.lrp.2018.12.001): capability development and renewal |
| Complementary investments | [Brynjolfsson & Hitt (2000)](https://doi.org/10.1257/jep.14.4.23): motivates the exploration of investment complementarity |
| Readiness for change | [Weiner (2009)](https://doi.org/10.1186/1748-5908-4-67) and [Shea et al. (2014)](https://doi.org/10.1186/1748-5908-9-7): collective commitment and efficacy are distinct from existing operational capability proxies |
| Measurement | [Michelotto & Joia (2024)](https://doi.org/10.3390/jtaer19040159), [Diamantopoulos & Winklhofer (2001)](https://doi.org/10.1509/jmkr.38.2.269.18845), [OECD/JRC (2008)](https://doi.org/10.1787/9789264043466-en): multidimensional constructs, transparent composite indicators and sensitivity |
| Research methodology | [Hevner et al. (2004)](https://doi.org/10.2307/25148625) and [Peffers et al. (2007)](https://doi.org/10.2753/MIS0742-1222240302): design-science-informed artefact design and evaluation |

This is a targeted literature foundation, not a systematic review. See [research foundations](research/research_foundations.md) and the [measurement framework](research/measurement_framework.md).

The **Model, methodology & data sources** tab provides the same distinction directly in the interface: literature motivates the structure, while the numeric profiles, effects, costs, durations and predefined strategic weights are constructed modelling choices. It displays the live configuration datasets and current simulator weights; no external empirical dataset underlies this prototype. See [in-app transparency documentation](research/in_app_transparency.md).

## Conceptual and mathematical model

The six capability domains are governance, process standardisation, analytics and performance visibility, automation and digital enablement, documentation and knowledge management, and workforce dependency and resilience.

The existing questionnaire converts 1–5 item scores to domain scores from 0–100. Operational maturity is not identical to psychological readiness for change. The **Readiness Capability Index (RCI)** is an explicitly heuristic weighted composite of the six capability proxies.

For intervention selection x_j ∈ {0,1}, cost c_j, budget B, baseline S_d, assumed domain improvement e_jd, effectiveness multiplier λ_j and weight w_d:

- Feasible budget: Σ c_j x_j ≤ B.
- Prerequisite: workflow automation (I08) requires process redesign (I02).
- Simulated capability: S'_d = min(100, max(0, S_d + Σ λ_j e_jd x_j)).
- Baseline RCI: Σ w_d S_d; simulated RCI: Σ w_d S'_d.
- Weights are nonnegative and sum to 1; default weights are equal.
- Simulated RCI change is post-intervention RCI minus baseline RCI.

All costs, effect sizes, organisational profile values and illustrative duration values are synthetic or user-specified hypothetical assumptions. The model is deterministic and static; duration is not a simulated timeline. Infeasible portfolios have no post-intervention score.

See [formal model](research/mathematical_model.md), [assumptions register](research/assumptions_register.md) and [data dictionary](research/research_data_dictionary.md).

## Worked synthetic demonstration

The fictional regulated healthcare organisation starts with scores [50, 35, 40, 60, 45, 40] (equal-weight RCI 45.00). At a budget of 60 hypothetical units:

| Fixed portfolio | Cost | Simulated RCI | Change |
|---|---:|---:|---:|
| Technology-first | 57 | 54.67 | +9.67 |
| People-first | 53 | 55.67 | +10.67 |
| Process-first | 55 | 54.50 | +9.50 |
| Balanced | 60 | 56.67 | +11.67 |

Under technology-focused strategic weights, the technology-first portfolio scores 65.10 and the balanced portfolio scores 56.00. These are simulated values, not observed transformation outcomes, and rankings apply only to stated feasible alternatives.

### Local demonstration screenshots

The following screenshots were captured from the verified local release candidate using synthetic inputs.

![Original assessment](assets/screenshots/p01/01_assessment.png)

![Balanced healthcare simulation](assets/screenshots/p01/04_simulation_results.png)

![Alternative strategy comparison](assets/screenshots/p01/05_strategy_comparison.png)

![Strategic weighting sensitivity](assets/screenshots/p01/06_weighting_sensitivity.png)

![Research export and replay](assets/screenshots/p01/07_research_exports.png)

![Methodology and data provenance](assets/screenshots/p01/13_methodology_sources.png)

See the [complete screenshot set](assets/screenshots/p01/) and [local demonstration script](research/demo_script.md).

## Installation and execution

The development and verification baseline is Windows, Python 3.13.2, Streamlit 1.57.0, pandas 3.0.3 and Plotly 6.7.0. Production runtime packages are pinned in requirements.txt; the test dependencies are in requirements-dev.txt.

From an authorised local checkout of this release candidate:

```powershell
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1 --browser.gatherUsageStats false
```

Open the loopback address shown by Streamlit. For macOS/Linux, use venv/bin/python instead of the Windows path; those platforms have not been independently verified for this candidate.

For a runtime-only installation, install requirements.txt instead. No external data source, account, database, API key or paid service is required.

## Verification and reproducibility

From the repository root:

```powershell
.\venv\Scripts\python.exe -m pip check
.\venv\Scripts\python.exe -m pytest -q
.\venv\Scripts\python.exe -m src.research_export research/examples/healthcare_reference.json
```

The test suite includes calculation and constraint checks, 1,024 portfolio/profile combinations at the reference budget, original assessment regression tests, Streamlit interface tests and synthetic export/replay integrity tests. The bundled example reproduces eight reference computational runs using embedded catalogue assumptions. See [release verification](research/release_verification.md).

The optional browser QA script can reproduce the local desktop and narrow-screen screenshots (requires installed Chrome and websocket-client; not part of runtime dependencies). See [local QA instructions](research/release_verification.md#browser-review).

## Repository organisation

```text
app.py                  Streamlit entry point and original assessment
scoring_engine.py       Original scoring and threshold recommendations
maturity_model.json     Assessment configuration
src/                    Pure simulation, comparison, export/replay and interface modules
data/                   Versioned synthetic profiles and intervention catalogue
tests/                  Unit, regression and Streamlit integration tests
research/               Foundations, models, assumptions, guides and replay example
docs/                   Original business analysis and governance documents
assets/                 Original diagrams and screenshots plus P01 candidate screenshots
tools/                  Optional local browser QA script
```

The existing business analysis materials and original dashboard screenshots are retained. The original README is available in repository history at baseline commit 47fde20.

## Research integrity and limitations

- The questionnaire, stage cutoffs, composite RCI and intervention assumptions are not empirically validated.
- The RCI measures selected capability proxies, not complete transformation readiness or psychological change commitment/efficacy.
- Equal/default weights and alternative preferences are modelling conventions, not empirically estimated importance coefficients.
- Intervention effects are additive and bounded; the static model does not quantify nonlinear effects, causal complementarity, timing, negative outcomes, or real managerial behaviour.
- No algorithm automatically optimises the portfolio. No real-world financial ROI or outcomes are inferred.
- Deterministic sensitivity is not a probability estimate or confidence interval.
- Reproducibility and automated verification do not establish empirical or commercial validity.
- Research export is synthetic/hypothetical only. The [prospective research protocol](research/prospective_research_protocol.md) is conceptual, not an approved or implemented participant study.

## Author, contribution and AI assistance

**Adam Kamran Kureshi** — MS Clinical Psychology; MS Healthcare Management & Innovation.

The original application was independently initiated as a portfolio project in operational diagnostics and business transformation. Its existing documentation describes the author's problem formulation, requirements, measurement framework and design choices. P01 extends this work: the owner approved the sector-general scope, fictional healthcare illustration, research and measurement approach, mathematical formulation and staged development decisions. AI assistance supported literature discovery, specification drafting, code implementation, testing, and documentation. This is not a claim of independent coding authorship, demonstrated methodological mastery, or completed empirical research.

Related writing: [Digital Transformation Without Operational Readiness](https://medium.com/@adamkureshi.hr/digital-transformation-without-operational-readiness-89f54adccf82). [Author GitHub](https://github.com/AdamkKureshi).

## Licence and future work

This P01 branch is available under the [MIT License](LICENSE) for project-owned software and associated documentation, including illustrative configurations. Third-party dependencies retain their respective licences. Future research may address validated measurement, calibrated intervention effects, temporal and interaction models, optimisation, and human decision-making evaluation after appropriate ethics approval. No participant research has been conducted.
