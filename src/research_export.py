"""Versioned, local, synthetic-only reproducibility packages and offline replay."""

import argparse
import csv
from dataclasses import asdict
from hashlib import sha256
from io import BytesIO, StringIO
import json
from math import isclose
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from .scenario_analysis import STRATEGIES, opportunity_cost
from .simulation_engine import DOMAINS, MODEL_VERSION, Intervention, simulate, validate_catalogue

SCHEMA_VERSION = "1.0"
SYNTHETIC_PROFILES = {"resource_constrained", "technology_rich", "capability_balanced", "regulated_healthcare"}
PORTFOLIO_LABELS = {*STRATEGIES, "Current simulator selection"}
INPUT_FIELDS = ("baseline_scores", "budget", "selected_interventions", "weights", "effectiveness_multipliers")
OUTPUT_FIELDS = ("feasible", "constraint_violations", "total_cost", "remaining_budget", "budget_utilisation",
                 "baseline_rci", "simulated_scores", "domain_score_changes", "simulated_rci", "rci_change",
                 "minimum_domain_score", "gain_per_budget_unit")


def _canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)


def _digest(payload):
    return sha256(_canonical(payload).encode("utf-8")).hexdigest()


def _pick(result, fields):
    # Copy only the explicitly documented data fields, never the surrounding UI state.
    return {field: result[field] for field in fields}


def _run(run_id, analysis, portfolio, result, parameters=None):
    if portfolio not in PORTFOLIO_LABELS:
        raise ValueError("Portfolio label is not a recognised synthetic scenario label")
    return {"run_id": run_id, "analysis": analysis, "portfolio": portfolio,
            "parameters": parameters or {}, "inputs": _pick(result, INPUT_FIELDS),
            "outputs": _pick(result, OUTPUT_FIELDS)}


def _ranks(results):
    values = [r["simulated_rci"] for r in results.values() if r["feasible"]]
    return {label: (1 + sum(value > r["simulated_rci"] and
                             not isclose(value, r["simulated_rci"], rel_tol=0, abs_tol=1e-9)
                             for value in values) if r["feasible"] else None)
            for label, r in results.items()}


def build_package(context, comparison=None, *, custom_confirmed=False):
    """Snapshot the currently computed results plus full catalogue, with a strict provenance gate."""
    profile = context["profile_id"]
    if profile not in SYNTHETIC_PROFILES and not (profile == "custom" and custom_confirmed is True):
        raise ValueError("Research export supports only predefined or explicitly confirmed hypothetical profiles")
    catalogue = context["catalogue"]
    validate_catalogue(catalogue)
    runs = [_run("S001", "simulation", "Current simulator selection", context["result"])]
    comparison_status = "not_selected"
    sensitivity_status = "not_selected"
    sensitivity_dimension = None
    reference = None
    differences = []
    ranks = {}
    if comparison:
        comparison_status = "included"
        results = comparison["results"]
        ranks = _ranks(results)
        for i, (label, result) in enumerate(results.items(), 1):
            runs.append(_run(f"C{i:03}", "comparison", label, result))
        reference = comparison["opportunity_reference"]
        if reference is not None and reference not in results:
            raise ValueError("Unknown opportunity comparison reference")
        if reference is not None and results[reference]["feasible"]:
            for label, result in results.items():
                if label != reference and result["feasible"]:
                    differences.append({"alternative": label, "rci_difference": opportunity_cost(results[reference], result)})
        sensitivity = comparison["sensitivity"]
        sensitivity_dimension = comparison["active_sensitivity"]
        sensitivity_status = "included" if sensitivity else "not_available"
        if sensitivity:
            kind = sensitivity["dimension"]
            if kind not in {"effectiveness", "weighting", "budget"}:
                raise ValueError("Unrecognised sensitivity analysis")
            for i, row in enumerate(sensitivity["runs"], 1):
                runs.append(_run(f"T{i:03}", kind, row["label"], row["result"], row["parameters"]))

    payload = {
        "schema_version": SCHEMA_VERSION, "model_version": MODEL_VERSION,
        "provenance": {"profile_id": profile, "data_origin": "synthetic_hypothetical",
                       "cost_unit": "hypothetical budget units", "effect_unit": "capability score points",
                       "interpretation": "Deterministic illustrative simulation; no empirical calibration or forecast."},
        "scope": {"comparison": comparison_status, "active_sensitivity": sensitivity_dimension,
                  "sensitivity": sensitivity_status, "opportunity_reference": reference,
                  "opportunity_differences": differences, "comparison_ranks": ranks},
        "catalogue": [asdict(catalogue[key]) for key in sorted(catalogue)],
        "runs": runs,
    }
    # A JSON round trip detaches the snapshot and ensures tuples/keys have portable types.
    payload = json.loads(_canonical(payload))
    return {"payload": payload, "sha256": _digest(payload)}


def json_bytes(package):
    return (json.dumps(package, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode("utf-8")


def _equivalent(expected, observed):
    """Compare nested numerical outputs at documented floating-point tolerance."""
    if isinstance(expected, bool) or isinstance(observed, bool):
        return type(expected) is type(observed) and expected == observed
    if isinstance(expected, (int, float)) and isinstance(observed, (int, float)):
        return isclose(expected, observed, rel_tol=1e-12, abs_tol=1e-9)
    if isinstance(expected, dict) and isinstance(observed, dict):
        return expected.keys() == observed.keys() and all(_equivalent(v, observed[k]) for k, v in expected.items())
    if isinstance(expected, list) and isinstance(observed, list):
        return len(expected) == len(observed) and all(_equivalent(a, b) for a, b in zip(expected, observed))
    return expected == observed


def replay_package(package):
    """Verify hash/version and re-evaluate each run from embedded assumptions, not local config."""
    payload = package["payload"]
    if package["sha256"] != _digest(payload):
        raise ValueError("Package checksum does not match its contents")
    if payload["schema_version"] != SCHEMA_VERSION or payload["model_version"] != MODEL_VERSION:
        raise ValueError("Unsupported export schema or model version")
    provenance = payload["provenance"]
    if provenance["data_origin"] != "synthetic_hypothetical" or provenance["profile_id"] not in SYNTHETIC_PROFILES | {"custom"}:
        raise ValueError("Unsupported research export provenance")
    catalogue = {}
    for row in payload["catalogue"]:
        item = Intervention(**{**row, "prerequisites": tuple(row["prerequisites"])})
        if item.id in catalogue:
            raise ValueError("Duplicate catalogue ID")
        catalogue[item.id] = item
    validate_catalogue(catalogue)
    replayed = {}
    comparisons = {}
    for run in payload["runs"]:
        run_id = run["run_id"]
        if run_id in replayed:
            raise ValueError("Duplicate run ID")
        inputs = run["inputs"]
        result = simulate(inputs["baseline_scores"], inputs["budget"], inputs["selected_interventions"], catalogue,
                          strategic_weights=inputs["weights"], effectiveness_multipliers=inputs["effectiveness_multipliers"])
        observed = _pick(result, OUTPUT_FIELDS)
        if not _equivalent(run["outputs"], observed):
            raise ValueError(f"Replay mismatch in {run_id}")
        replayed[run_id] = observed
        if run["analysis"] == "comparison":
            comparisons[run["portfolio"]] = result
    if not replayed:
        raise ValueError("Package contains no runs")
    reference = payload["scope"]["opportunity_reference"]
    differences = []
    if reference is not None:
        if reference not in comparisons:
            raise ValueError("Unknown opportunity comparison reference")
        if comparisons[reference]["feasible"]:
            differences = [{"alternative": label, "rci_difference": opportunity_cost(comparisons[reference], result)}
                           for label, result in comparisons.items() if label != reference and result["feasible"]]
    if not _equivalent(payload["scope"]["opportunity_differences"], differences):
        raise ValueError("Replay mismatch in opportunity differences")
    if not _equivalent(payload["scope"]["comparison_ranks"], _ranks(comparisons)):
        raise ValueError("Replay mismatch in comparison ranks")
    return replayed


def _csv_bytes(rows, fields):
    handle = StringIO(newline="")
    writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return handle.getvalue().encode("utf-8")


def csv_tables(package):
    """Tidy full-precision views linked by run_id; the JSON is authoritative for replay."""
    payload = package["payload"]
    runs, domains, interventions = [], [], []
    for run in payload["runs"]:
        inp, out = run["inputs"], run["outputs"]
        runs.append({"run_id": run["run_id"], "analysis": run["analysis"], "portfolio": run["portfolio"],
                     "parameters_json": _canonical(run["parameters"]), "budget": inp["budget"],
                     "comparison_rank": payload["scope"]["comparison_ranks"].get(run["portfolio"])
                     if run["analysis"] == "comparison" else None,
                     "selected_interventions_json": _canonical(inp["selected_interventions"]),
                     "multipliers_json": _canonical(inp["effectiveness_multipliers"]),
                     **{key: out[key] for key in OUTPUT_FIELDS
                        if key not in {"constraint_violations", "simulated_scores", "domain_score_changes"}},
                     "constraint_violations_json": _canonical(out["constraint_violations"])})
        for d in DOMAINS:
            domains.append({"run_id": run["run_id"], "domain_id": d,
                            "baseline_score": inp["baseline_scores"][d], "weight": inp["weights"][d],
                            "simulated_score": out["simulated_scores"][d] if out["simulated_scores"] is not None else None,
                            "score_change": out["domain_score_changes"][d] if out["domain_score_changes"] is not None else None})
    for item in payload["catalogue"]:
        for d in DOMAINS:
            interventions.append({"intervention_id": item["id"], "name": item["name"], "version": item["version"],
                                  "cost": item["cost"], "duration_months": item["duration_months"], "domain_id": d,
                                  "assumed_effect": item["effects"][d], "prerequisites_json": _canonical(item["prerequisites"]),
                                  "assumption_source": item["assumption_source"]})
    differences = [{"reference": payload["scope"]["opportunity_reference"], **row}
                   for row in payload["scope"]["opportunity_differences"]]
    return {
        "runs.csv": _csv_bytes(runs, list(runs[0])),
        "domain_scores.csv": _csv_bytes(domains, list(domains[0])),
        "intervention_assumptions.csv": _csv_bytes(interventions, list(interventions[0])),
        "opportunity_differences.csv": _csv_bytes(differences, ["reference", "alternative", "rci_difference"]),
    }


def zip_bytes(package):
    """Create an in-memory archive without user names, timestamps, or server files."""
    handle = BytesIO()
    with ZipFile(handle, "w") as archive:
        for name, content in {"scenario.json": json_bytes(package), **csv_tables(package)}.items():
            info = ZipInfo(name)  # fixed default timestamp, independent of user or session
            archive.writestr(info, content, compress_type=ZIP_DEFLATED)
    return handle.getvalue()


def main(argv=None):
    parser = argparse.ArgumentParser(description="Verify and replay a P01 synthetic scenario export.")
    parser.add_argument("scenario", type=Path, help="Exported scenario.json")
    args = parser.parse_args(argv)
    try:
        package = json.loads(args.scenario.read_text(encoding="utf-8"))
        replayed = replay_package(package)
    except (ValueError, OSError, KeyError, TypeError) as exc:
        parser.exit(1, f"Replay failed: {exc}\n")
    print(f"Verified and replayed {len(replayed)} run(s) with embedded model {MODEL_VERSION} assumptions.")


if __name__ == "__main__":
    main()
