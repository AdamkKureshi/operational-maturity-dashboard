import json
from math import fsum, isfinite
from numbers import Real


def load_model(path):
    """
    Load maturity model configuration.
    """

    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def normalize_score(raw_score, min_score=1, max_score=5):
    """
    Convert raw score (1–5) into normalized score (0–100).
    """

    if not all(isinstance(v, Real) and not isinstance(v, bool) and isfinite(v)
               for v in (raw_score, min_score, max_score)):
        raise ValueError("Scores and bounds must be finite numbers")
    if not min_score < max_score or not min_score <= raw_score <= max_score:
        raise ValueError("Score or bounds outside valid range")
    return ((raw_score - min_score) / (max_score - min_score)) * 100


def calculate_scores(responses):
    """
    Calculate domain and overall maturity scores.
    """

    if not isinstance(responses, dict) or not responses:
        raise ValueError("At least one domain response is required")
    domain_scores = []
    unrounded_scores = []

    for domain_id, domain_data in responses.items():

        if not isinstance(domain_data, dict) or "scores" not in domain_data or "name" not in domain_data:
            raise ValueError(f"Invalid responses for {domain_id}")
        scores = domain_data["scores"]
        if not isinstance(scores, (list, tuple)) or not scores:
            raise ValueError(f"No scores for {domain_id}")
        for rating in scores:
            normalize_score(rating)

        average_raw_score = fsum(scores) / len(scores)

        normalized_score = normalize_score(average_raw_score)

        unrounded_scores.append(normalized_score)
        domain_scores.append({
            "id": domain_id,
            "name": domain_data["name"],
            "raw_score": round(average_raw_score, 2),
            "score": round(normalized_score, 1)
        })

    overall_score = fsum(unrounded_scores) / len(domain_scores)

    return {
        "overall_score": round(overall_score, 1),
        "domain_scores": domain_scores
    }


def get_maturity_stage(score, stages):
    """
    Match score to maturity stage.
    """

    # Preserve the published integer stages; fractional gaps always enter the
    # next stage (e.g. 20.1 is Reactive). Bounds are checked against 0–100.
    if isinstance(score, Real) and not isinstance(score, bool) and isfinite(score) and 0 <= score <= 100:
        previous_max = None
        for stage in stages:
            lower = stage["min"] if previous_max is None else previous_max
            if (score >= lower if previous_max is None else score > lower) and score <= stage["max"]:
                return stage
            previous_max = stage["max"]

    return {
        "name": "Unclassified",
        "description": "No matching maturity classification found."
    }


def generate_recommendations(results, model):
    """
    Generate recommendations for weak domains.
    """

    threshold = model.get("recommendation_threshold", 60)

    recommendation_lookup = {
        domain["id"]: domain["recommendation"]
        for domain in model["domains"]
    }

    recommendations = []

    for domain_score in results["domain_scores"]:

        if domain_score["score"] < threshold:

            recommendations.append({
                "domain": domain_score["name"],
                "score": domain_score["score"],
                "recommendation": recommendation_lookup.get(
                    domain_score["id"],
                    "Review operational maturity in this domain."
                )
            })

    recommendations.sort(key=lambda x: x["score"])

    return recommendations
