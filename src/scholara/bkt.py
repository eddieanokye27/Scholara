"""Single-concept Bayesian knowledge tracing with no forgetting."""

from dataclasses import dataclass
from math import isfinite
from numbers import Real


def _probability(value: Real, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, Real):
        raise TypeError(f"{name} must be a real probability")
    if not 0 <= value <= 1 or not isfinite(value):
        raise ValueError(f"{name} must be finite and between 0 and 1")
    return float(value)


@dataclass(frozen=True)
class BKTParameters:
    """Fixed experimental assumptions from the project proposal."""

    initial_mastery: float = 0.30
    guess: float = 0.25
    slip: float = 0.10
    learning: float = 0.15

    def __post_init__(self) -> None:
        for name in ("initial_mastery", "guess", "slip", "learning"):
            object.__setattr__(self, name, _probability(getattr(self, name), name))


@dataclass(frozen=True)
class BKTUpdate:
    """The prior, Bayesian observation posterior, and next-question mastery."""

    prior: float
    observation_posterior: float
    updated_mastery: float


class ImpossibleObservationError(ValueError):
    """The model assigns zero probability to the observed answer."""


def update_mastery(
    prior: Real, correct: bool, parameters: BKTParameters = BKTParameters()
) -> BKTUpdate:
    """Observe one answer, then apply learning to obtain the next prior.

    ``correct`` must be a bool. A zero-likelihood observation is rejected
    instead of dividing by zero or silently changing the model assumptions.
    """

    prior = _probability(prior, "prior")
    if not isinstance(correct, bool):
        raise TypeError("correct must be a bool")
    if not isinstance(parameters, BKTParameters):
        raise TypeError("parameters must be BKTParameters")

    if correct:
        mastered_likelihood = 1 - parameters.slip
        unmastered_likelihood = parameters.guess
    else:
        mastered_likelihood = parameters.slip
        unmastered_likelihood = 1 - parameters.guess

    mastered_joint = prior * mastered_likelihood
    observation_probability = mastered_joint + (1 - prior) * unmastered_likelihood
    if observation_probability == 0:
        raise ImpossibleObservationError("the observed answer has zero probability")

    posterior = mastered_joint / observation_probability
    updated = posterior + (1 - posterior) * parameters.learning
    return BKTUpdate(prior, posterior, updated)
