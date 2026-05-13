import json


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

    return ((raw_score - min_score) / (max_score - min_score)) * 100


def calculate_scores(responses):
    """
    Calculate domain and overall maturity scores.
    """

    domain_scores = []

    for domain_id, domain_data in responses.items():

        scores = domain_data["scores"]

        average_raw_score = sum(scores) / len(scores)

        normalized_score = normalize_score(average_raw_score)

        domain_scores.append({
            "id": domain_id,
            "name": domain_data["name"],
            "raw_score": round(average_raw_score, 2),
            "score": round(normalized_score, 1)
        })

    overall_score = (
        sum(item["score"] for item in domain_scores)
        / len(domain_scores)
    )

    return {
        "overall_score": round(overall_score, 1),
        "domain_scores": domain_scores
    }


def get_maturity_stage(score, stages):
    """
    Match score to maturity stage.
    """

    for stage in stages:

        if stage["min"] <= score <= stage["max"]:

            return stage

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