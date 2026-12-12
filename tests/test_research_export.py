"""Pure export/replay tests; no participant data or server storage."""
from copy import deepcopy
import csv
from dataclasses import replace
from io import BytesIO, StringIO
import json
from pathlib import Path
from zipfile import ZipFile

import pytest

from src.intervention_catalogue import load_interventions, load_profiles
from src.research_export import (_digest, build_package, csv_tables, json_bytes, replay_package, zip_bytes)
from src.scenario_analysis import STRATEGIES, compare_portfolios, effectiveness_sensitivity
from src.simulation_engine import simulate


@pytest.fixture
def context():
    catalogue = load_interventions()
    baseline = load_profiles()["regulated_healthcare"]["baseline_scores"]
    return {"profile_id": "regulated_healthcare", "catalogue": catalogue,
            "result": simulate(baseline, 60, STRATEGIES["Balanced"], catalogue),
            "organization": "NEVER-EXPORT-ORGANIZATION", "assessor": "NEVER-EXPORT-ASSESSOR"}


def comparison(context):
    catalogue, baseline = context["catalogue"], context["result"]["baseline_scores"]
    results = compare_portfolios(baseline, 60, STRATEGIES, catalogue)
    sweep = effectiveness_sensitivity(baseline, 60, STRATEGIES["Balanced"], catalogue)
    return {"results": results, "opportunity_reference": "Technology-first",
            "active_sensitivity": "Intervention effectiveness", "sensitivity": {
                "dimension": "effectiveness", "runs": [
                    {"label": "Balanced", "parameters": {"multiplier": factor, "intervention_id": None}, "result": r}
                    for factor, r in sweep.items()]}}


def test_roundtrip_and_privacy(context):
    package = build_package(context, comparison(context))
    encoded = json_bytes(package)
    assert b"NEVER-EXPORT" not in encoded
    payload = json.loads(encoded)["payload"]
    assert payload["provenance"]["data_origin"] == "synthetic_hypothetical"
    assert len(payload["catalogue"]) == 8 and len(payload["runs"]) == 8
    assert len(replay_package(json.loads(encoded))) == 8
    assert payload["scope"]["opportunity_differences"][2]["rci_difference"] == pytest.approx(2)
    assert payload["scope"]["sensitivity"] == "included"
    assert payload["scope"]["comparison_ranks"]["Balanced"] == 1


def test_determinism_and_embedded_assumptions(context):
    a = build_package(context, comparison(context))
    b = build_package(context, comparison(context))
    assert json_bytes(a) == json_bytes(b)
    assert zip_bytes(a) == zip_bytes(b)
    saved = deepcopy(a)
    context["catalogue"]["I01"] = replace(context["catalogue"]["I01"], cost=999)
    assert len(replay_package(saved)) == 8


def test_checksum_and_replay_tamper(context):
    package = build_package(context)
    package["payload"]["runs"][0]["outputs"]["simulated_rci"] = 99
    with pytest.raises(ValueError, match="checksum"):
        replay_package(package)
    package["sha256"] = _digest(package["payload"])
    with pytest.raises(ValueError, match="Replay mismatch"):
        replay_package(package)


def test_unsupported_version(context):
    package = build_package(context)
    package["payload"]["model_version"] = "9.0"
    package["sha256"] = _digest(package["payload"])
    with pytest.raises(ValueError, match="version"):
        replay_package(package)


def test_assessment_and_unconfirmed_custom_block(context):
    context["profile_id"] = "assessment"
    with pytest.raises(ValueError):
        build_package(context, custom_confirmed=True)
    context["profile_id"] = "custom"
    with pytest.raises(ValueError):
        build_package(context)
    assert len(replay_package(build_package(context, custom_confirmed=True))) == 1


def test_infeasible_export_no_fake_results(context):
    context["result"] = simulate(context["result"]["baseline_scores"], 0, ["I08"], context["catalogue"])
    package = build_package(context)
    assert not package["payload"]["runs"][0]["outputs"]["feasible"]
    assert package["payload"]["runs"][0]["outputs"]["simulated_rci"] is None
    assert replay_package(package)["S001"]["simulated_scores"] is None
    tables = csv_tables(package)
    rows = list(csv.DictReader(StringIO(tables["domain_scores.csv"].decode())))
    assert len(rows) == 6 and all(row["simulated_score"] == "" for row in rows)


def test_zip_and_csv_linkage(context):
    package = build_package(context, comparison(context))
    with ZipFile(BytesIO(zip_bytes(package))) as archive:
        assert set(archive.namelist()) == {"scenario.json", "runs.csv", "domain_scores.csv",
                                         "intervention_assumptions.csv", "opportunity_differences.csv"}
        assert json.loads(archive.read("scenario.json")) == package
        rows = lambda name: list(csv.DictReader(StringIO(archive.read(name).decode())))
        runs, domains, catalogue = rows("runs.csv"), rows("domain_scores.csv"), rows("intervention_assumptions.csv")
        assert len(runs) == 8 and len(domains) == 48 and len(catalogue) == 48
        assert {r["run_id"] for r in runs} == {r["run_id"] for r in domains}
        assert len(rows("opportunity_differences.csv")) == 3


def test_unavailable_sensitivity(context):
    snapshot = comparison(context)
    snapshot["sensitivity"] = None
    package = build_package(context, snapshot)
    assert package["payload"]["scope"]["sensitivity"] == "not_available"
    assert len(replay_package(package)) == 5


def test_committed_synthetic_reference(context):
    path = Path(__file__).resolve().parents[1] / "research" / "examples" / "healthcare_reference.json"
    package = json.loads(path.read_text(encoding="utf-8"))
    assert package == build_package(context, comparison(context))
    assert len(replay_package(package)) == 8
