"""Checks on the actual AI-drafted, user-reviewed bank."""

from collections import Counter
from fractions import Fraction as F
from pathlib import Path

import pytest

from scholara.content import load_question_bank
from scholara.graph import CONCEPT_IDS


BANK_PATH = Path(__file__).resolve().parents[1] / "data" / "question_bank.json"


def test_bank_coverage_grading_and_review_status():
    bank = load_question_bank(BANK_PATH)
    assert len(bank.questions) == 32
    assert Counter(q.concept for q in bank.questions) == dict.fromkeys(CONCEPT_IDS, 4)
    for question in bank.questions:
        assert len(question.choices) == 4
        assert question.review_status == "reviewed"
        assert question.reviewed_by == "Project owner (review confirmed in chat)"
        assert sum(question.grade(index) for index in range(4)) == 1


@pytest.mark.parametrize("identifier,expected", [
    ("events-03", 1 - F("0.28")),
    ("events-04", 1 - F("0.35")),
    ("joint_probability-02", F("0.40") * F("0.30")),
    ("joint_probability-03", F("0.10") + F("0.12") + F("0.06")),
    ("joint_probability-04", F("0.40") * F("0.30") * F("0.50")),
    ("conditional_probability-02", F("0.18") / F("0.60")),
    ("total_probability-02", F("0.80") * F("0.60") + F("0.10") * F("0.40")),
    ("total_probability-03", F("0.20") * F("0.50") + F("0.40") * F("0.30") + F("0.30") * F("0.20")),
    ("bayes_theorem-02", F("0.60") * F("0.20") / (F("0.60") * F("0.20") + F("0.10") * F("0.80"))),
    ("bayes_theorem-03", F("0.90") * F("0.01") / (F("0.90") * F("0.01") + F("0.10") * F("0.99"))),
    ("bayes_theorem-04", F("0.15") / (F("0.06") + F("0.09") + F("0.15"))),
    ("conditional_independence-02", F("0.70") * F("0.20")),
    ("naive_bayes-03", (F("0.50") * F("0.60") * F("0.40")) / (
        F("0.50") * F("0.60") * F("0.40") + F("0.50") * F("0.30") * F("0.60")
    )),
])
def test_selected_numeric_answers_match_independent_exact_calculations(identifier, expected):
    question = next(q for q in load_question_bank(BANK_PATH).questions if q.identifier == identifier)
    selected = question.choices[question.correct_index]
    assert F(selected.split()[0]) == expected


def test_naive_bayes_decision_uses_prior_and_both_likelihoods():
    question = next(q for q in load_question_bank(BANK_PATH).questions if q.identifier == "naive_bayes-02")
    score_h1 = F("0.40") * F("0.80") * F("0.50")
    score_h2 = F("0.60") * F("0.20") * F("0.40")
    assert score_h1 > score_h2
    assert question.choices[question.correct_index] == f"H1, with score {float(score_h1)}."
