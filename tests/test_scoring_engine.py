from pathlib import Path

import pytest

from scoring_engine import calculate_scores, generate_recommendations, get_maturity_stage, load_model, normalize_score

MODEL = load_model(Path(__file__).resolve().parents[1] / "maturity_model.json")


def responses(rating):
    return {d["id"]: {"name": d["name"], "scores": [rating] * 3} for d in MODEL["domains"]}


@pytest.mark.parametrize("rating,expected", [(1, 0), (3, 50), (5, 100)])
def test_existing_calculation(rating, expected):
    result = calculate_scores(responses(rating))
    assert result["overall_score"] == expected
    assert len(result["domain_scores"]) == 6
    assert all(d["score"] == expected for d in result["domain_scores"])


@pytest.mark.parametrize("score,label", [
    (0, "Chaotic"), (20, "Chaotic"), (20.1, "Reactive"), (21, "Reactive"),
    (40, "Reactive"), (40.5, "Semi-Structured"), (60.5, "Emerging Systems"),
    (80.5, "Operationally Mature"), (100, "Operationally Mature")])
def test_fractional_boundaries(score, label):
    assert get_maturity_stage(score, MODEL["stages"])["name"] == label


def test_recommendations():
    assert len(generate_recommendations(calculate_scores(responses(3)), MODEL)) == 6
    assert not generate_recommendations(calculate_scores(responses(5)), MODEL)


@pytest.mark.parametrize("bad", [None, {}, {"process": {"name": "Process", "scores": []}},
                                {"process": {"name": "Process", "scores": [7]}},
                                {"process": {"name": "Process", "scores": [float("nan")]}}])
def test_invalid_responses(bad):
    with pytest.raises(ValueError):
        calculate_scores(bad)


def test_normalization():
    assert normalize_score(2.5) == 37.5
    with pytest.raises(ValueError):
        normalize_score(3, 5, 5)
