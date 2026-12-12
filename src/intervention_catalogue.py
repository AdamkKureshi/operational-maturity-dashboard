"""Load the explicitly synthetic, versioned P01 JSON configurations."""

import json
from pathlib import Path
from .simulation_engine import Intervention, MODEL_VERSION, scores, validate_catalogue

DATA_DIR = Path(__file__).resolve().parents[1] / "data"


def read_config(path):
    with Path(path).open(encoding="utf-8") as handle:
        config = json.load(handle)
    if config.get("version") != MODEL_VERSION or config.get("synthetic") is not True:
        raise ValueError("configuration must match model version and declare synthetic provenance")
    return config


def load_interventions(path=DATA_DIR / "interventions.json"):
    config = read_config(path)
    catalogue = {}
    for row in config["interventions"]:
        item = Intervention(**{**row, "prerequisites": tuple(row["prerequisites"])})
        if item.id in catalogue:
            raise ValueError(f"duplicate intervention ID: {item.id}")
        catalogue[item.id] = item
    validate_catalogue(catalogue)
    return catalogue


def load_profiles(path=DATA_DIR / "organisational_profiles.json"):
    config = read_config(path)
    profiles = {}
    for row in config["profiles"]:
        key = row["id"]
        if not isinstance(key, str) or not key or key in profiles:
            raise ValueError("profile IDs must be unique nonempty strings")
        if row.get("synthetic") is not True:
            raise ValueError("profile must declare synthetic provenance")
        profiles[key] = {**row, "baseline_scores": scores(row["baseline_scores"])}
    return profiles
