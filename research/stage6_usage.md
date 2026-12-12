# Stage 6 research exports and reproducibility

## Purpose and scope

The fourth application tab, **Research exports**, packages the current synthetic or explicitly hypothetical scenario and its displayed comparative and sensitivity results. This is computational research reproducibility, not a behavioural study. The original assessment, single-portfolio simulation and comparative interface remain available.

The public repository and online demonstration are unchanged. Run the local application with:

    .\venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1

## Reproducible workflow

1. Select a predefined synthetic organisational profile in Transformation simulator, or a custom hypothetical profile with no patient, participant or confidential organisation information.
2. Specify a budget, portfolio and strategic weights.
3. Open Strategy comparison, select alternatives, choose a reference if desired, and select one sensitivity dimension and settings.
4. Open Research exports. The app builds a snapshot from the same live results, using the full input and catalogue precision, and verifies each run before offering downloads.
5. Download the JSON scenario, the ZIP package (recommended), or the run-level CSV.
6. To export a different sensitivity dimension, select it in Strategy comparison and prepare a separate snapshot. Inactive modes are not included. Invalid active sensitivity inputs produce an explicit unavailable status, not stale results.

Current maturity assessment baselines are excluded from research exports even when reviewed for simulation. Custom profile export requires explicit hypothetical-data confirmation and changes to custom scores clear that confirmation. The original assessment's CSV remains available in its own tab and is not part of the research package.

## Files and replay

| File | Purpose |
|---|---|
| scenario.json | Authoritative complete package: schema/model versions, provenance, full catalogue, scope, exact run inputs and outputs, ranking and difference tables, SHA-256 checksum |
| runs.csv | One row per computational run, including feasibility, cost, indices, comparison rank and sensitivity settings |
| domain_scores.csv | Six rows per run, linked by run ID |
| intervention_assumptions.csv | Six rows per intervention, with hypothetical cost, effects, dependencies and provenance |
| opportunity_differences.csv | Signed RCI differences relative to the selected feasible comparison reference |

The ZIP includes all five files; CSV files are convenient analytical views. JSON is authoritative for replay. No time, participant or session identifier is emitted. IDs S001, C001, T001 etc. are deterministic computational row identifiers, not respondent identifiers.

From the repository root, replay an exported JSON file:

    .\venv\Scripts\python.exe -m src.research_export p01_scenario.json

Replace the filename with the actual local path. A bundled fictional example is available at `research/examples/healthcare_reference.json`:

    .\venv\Scripts\python.exe -m src.research_export research/examples/healthcare_reference.json

The replay checks supported schema/model versions, the SHA-256 of canonical JSON payload, reconstructs the catalogue from the embedded values, re-evaluates each run and checks computed outputs, comparison ranks and opportunity differences. Numeric outputs use relative tolerance 1e-12 and absolute tolerance 1e-9; strings, booleans and nulls match exactly. SHA-256 is a content consistency checksum, not a digital signature. An adversary can recompute it; the replay additionally detects inconsistent saved outcomes. Neither procedure establishes empirical validity or authenticity.

With the reference example (Balanced current scenario, four alternatives and three global-effectiveness settings), eight runs replay. The JSON and ZIP serialization are deterministic for identical captured input/results. The module creates no server files or persistent research logs. Downloading makes a client-side file; the user chooses how to store it.

## Verification and boundaries

Run the full regression suite with `python -m pytest -q` in the isolated environment. It covers exact replay of the synthetic example, checksum and output tampering, version/provenance gates, deterministic serialisation, CSV linkages and nulls, ZIP membership, active sensitivity exports, and original application functionality.

See [data dictionary](research_data_dictionary.md) and [prospective research protocol](prospective_research_protocol.md). Participant data collection, recruitment, confidence ratings and behavioural logging are not implemented or authorised by this stage. Model costs, effects and profiles remain illustrative; the RCI is a provisional composite and not a forecast.
