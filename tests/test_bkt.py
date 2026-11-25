from math import inf

import pytest

from scholara.bkt import BKTParameters, ImpossibleObservationError, update_mastery


def test_default_parameters_match_proposal():
    assert BKTParameters() == BKTParameters(0.30, 0.25, 0.10, 0.15)


def test_correct_answer_matches_hand_calculation():
    # P(correct) = .3*.9 + .7*.25 = .445; P(mastered|correct) = .27/.445.
    result = update_mastery(0.30, True)
    expected_posterior = 54 / 89
    assert result.prior == 0.30
    assert result.observation_posterior == pytest.approx(expected_posterior)
    assert result.updated_mastery == pytest.approx(expected_posterior + (1 - expected_posterior) * 0.15)
    assert result.updated_mastery > result.observation_posterior


def test_incorrect_answer_matches_hand_calculation():
    # P(incorrect) = .3*.1 + .7*.75 = .555; posterior = .03/.555.
    result = update_mastery(0.30, False)
    expected_posterior = 2 / 37
    assert result.observation_posterior == pytest.approx(expected_posterior)
    assert result.updated_mastery == pytest.approx(expected_posterior + (1 - expected_posterior) * 0.15)


@pytest.mark.parametrize("prior,correct,posterior", [(0, True, 0), (0, False, 0), (1, True, 1), (1, False, 1)])
def test_prior_boundaries(prior, correct, posterior):
    result = update_mastery(prior, correct)
    assert result.observation_posterior == posterior
    assert 0 <= result.updated_mastery <= 1


@pytest.mark.parametrize("value", [-0.01, 1.01, inf, -inf, float("nan")])
def test_invalid_probability_values(value):
    with pytest.raises(ValueError):
        update_mastery(value, True)
    with pytest.raises(ValueError):
        BKTParameters(guess=value)


@pytest.mark.parametrize("value", [None, "0.3", True])
def test_invalid_probability_types(value):
    with pytest.raises(TypeError):
        update_mastery(value, True)
    with pytest.raises(TypeError):
        BKTParameters(learning=value)


@pytest.mark.parametrize("answer", [0, 1, "correct", None])
def test_correctness_requires_bool(answer):
    with pytest.raises(TypeError):
        update_mastery(0.3, answer)


def test_impossible_observation_is_explicit():
    with pytest.raises(ImpossibleObservationError):
        update_mastery(1, False, BKTParameters(slip=0))
    with pytest.raises(ImpossibleObservationError):
        update_mastery(0, True, BKTParameters(guess=0))


def test_learning_only_happens_after_observation():
    result = update_mastery(0.30, True, BKTParameters(learning=0))
    assert result.updated_mastery == result.observation_posterior
