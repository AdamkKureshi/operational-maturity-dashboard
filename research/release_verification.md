# P01 local release verification

**Candidate:** v0.1.0-rc.2 · model v0.1 · export schema v1.0. Publication and cloud deployment have not been performed.

## Scope and evidence

The local candidate preserves the original assessment and extends it with deterministic intervention simulation, comparison, sensitivity and synthetic-only research export. Existing operational documentation and assets remain in the repository.

| Requirement | Evidence |
|---|---|
| Baseline assessment compatibility | Existing assessment, charts, recommendations and CSV control tested; fractional class gaps and invalid inputs corrected |
| Budget and prerequisite enforcement | Unit/regression checks and exhaustive 1,024 portfolio-profile combinations at reference budget |
| Conditional comparison and sensitivity | Worked healthcare references, weighting reversal, effectiveness and budget thresholds |
| Reproducible export | Snapshot checksum, versioned complete catalogue, JSON replay, rank/difference consistency, CSV/ZIP checks |
| Research privacy | Current assessment export blocked, custom hypothetical confirmation and reset, no behavioural logging |
| Local interface | Actual Chromium browser workflow, screenshot review, narrow-screen smoke and real local JSON download/replay |
| Dependencies | Python 3.13.2 on Windows; pinned runtime and development requirements, dependency checks |

RC.1 automated regression: **83 passed, 0 failed (10.90 s)**. Dependency check reported no broken requirements; all declared runtime and test pins were confirmed against the installed environment, and an offline pip dry run found them satisfied. The original UTF-16 requirements file was normalised to UTF-8 without changing any runtime package version. All local links in the release README and new demonstration/verification documents resolve.

## Browser review

The app was run in an isolated disposable headless Chrome 158.0.8127.108 session on 127.0.0.1, with Streamlit usage telemetry disabled and the browser developer toolbar minimal. The QA workflow navigated only to loopback. The review covered the 1600 × 1050 desktop viewport and a 390 × 844 narrow research-export viewport.

Initial inspection identified an incomplete screenshot while the original Plotly charts were loading, a sidebar that consumed space on unrelated tabs, and ambiguous repeated research preview rows for sensitivity runs. The candidate now waits for rendered assessment charts before capturing, defaults the assessment sidebar to collapsed (accessible from the top-left control), labels the project distinctly, displays fixed precision in comparison and export tables, and identifies each sensitivity setting in the research table. The weighting chart uses distinct neutral colours. Twelve screenshots document the desktop workflow, all sensitivity views, an infeasible portfolio and the narrow-screen export layout. Desktop comparison columns fit the reviewed viewport; smaller data grids may require scrolling. Narrow-screen verification is a smoke check, not a complete accessibility or cross-device audit.

The browser workflow selected the Balanced portfolio, confirmed 56.67/100, reduced the budget to 59 and observed the infeasible warning and shortfall, restored 60, examined all three sensitivity views, observed the ranking reversal, downloaded the JSON and replayed 17 runs using the embedded assumptions. It also downloaded the actual ZIP and CSV, checked the five archive members and verified that the JSON and run CSV inside the ZIP exactly matched their standalone downloads. The separate committed synthetic reference replays eight runs.

To repeat the browser review on Windows with installed Chrome:

    python -m pip install -r requirements-qa.txt
    python tools/browser_qa.py

Use a Python environment that provides websocket-client, and the project's `venv/Scripts/python.exe` for the app. The script accepts `--chrome`, `--python` and `--output` overrides. It launches and terminates its own loopback-only server/browser, uses a disposable browser profile and downloads to a temporary directory. The optional QA dependency is separate from the application requirements.

## Local release gate

The release candidate may be reviewed locally. Before public publication, obtain the owner's explicit approval, decide the repository licence, check the exact files intended for publication and verify deployment separately. Do not claim empirical validation, measured implementation effects, commercial demand or participant data. A future hosted environment needs its own execution and privacy checks.

The original public demo remains the pre-P01 dashboard. Nothing in this verification indicates that the extension is deployed.

## RC.2 methodology transparency follow-up

The fifth tab and contextual explanations address the owner's request for explicit in-app origins of the weights, calculations and data. Model equations, profile and intervention JSON, simulation engine, and research export contract remain unchanged. Four interface tests verify the displayed actual datasets, original questionnaire and bands, technology/equal/current custom weights, worked example, disclosure and references, including availability when the active simulation is invalid.

The full regression suite passed with **87 passed, 0 failed (12.33 s)**. Actual browser verification was repeated on loopback, including all original tabs, budget constraints, sensitivity, JSON/ZIP/CSV downloads and replay of the downloaded 17-run example. The methodology overview, weight table, both datasets and formula/reference example were captured and visually reviewed; the full screenshot collection now contains 16 images.

See [in-app transparency](in_app_transparency.md). The revised candidate remains local and unpublished.
