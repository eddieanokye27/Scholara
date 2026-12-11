"""Synthetic students and paired random opportunities; no UI dependencies.

Only correctness crosses from the student into the tutor. Hidden state and
transition traces belong to the simulation driver/evaluator.
"""

from dataclasses import dataclass, field
from hashlib import sha256
import json
from numbers import Real
from random import Random

from scholara.graph import PrerequisiteGraph
from scholara.policies import Policy
from scholara.questions import Question, QuestionBank
from scholara.session import PracticeSession, start_session


@dataclass(frozen=True)
class RandomStreams:
    """Stateless, versioned draws, independent of policy and call order."""

    seed: int

    def __post_init__(self) -> None:
        if isinstance(self.seed, bool) or not isinstance(self.seed, int):
            raise TypeError("seed must be an integer")
        if self.seed < 0:
            raise ValueError("seed must be nonnegative")

    def uniform(self, concept: str, channel: str, opportunity: int) -> float:
        if channel not in ("initial", "response", "learning"):
            raise ValueError("unknown random channel")
        if isinstance(opportunity, bool) or not isinstance(opportunity, int):
            raise TypeError("opportunity must be an integer")
        if opportunity < 0:
            raise ValueError("opportunity must be nonnegative")
        key = json.dumps(
            ["scholara-simulator-v1", self.seed, concept, channel, opportunity],
            separators=(",", ":"), ensure_ascii=True,
        ).encode("utf-8")
        # A fresh local RNG avoids global random state and process-dependent hash().
        return Random(int.from_bytes(sha256(key).digest(), "big")).random()


@dataclass(frozen=True)
class StudentScenario:
    """Immutable initial state reused to start fresh paired policy runs."""

    seed: int
    graph: PrerequisiteGraph = field(default_factory=PrerequisiteGraph)
    initial_mastery: tuple[tuple[str, bool], ...] = field(init=False)

    def __post_init__(self) -> None:
        streams = RandomStreams(self.seed)
        if not isinstance(self.graph, PrerequisiteGraph):
            raise TypeError("graph must be a PrerequisiteGraph")
        mastery: dict[str, bool] = {}
        for concept in self.graph.topological_order():
            parents_mastered = all(
                mastery[parent] for parent in self.graph.direct_prerequisites(concept)
            )
            draw = streams.uniform(concept, "initial", 0)
            mastery[concept] = parents_mastered and draw < 0.30
        object.__setattr__(self, "initial_mastery", tuple(mastery.items()))


@dataclass(frozen=True)
class SimulatorStep:
    """Evaluator-only transition record; never attached to a tutor session."""

    concept: str
    opportunity: int
    mastered_before: bool
    prerequisites_mastered: bool
    response_draw: float
    learning_draw: float
    learning_probability: float
    correct: bool
    mastered_after: bool


class SimulatedStudent:
    """Own hidden state; expose only a boolean answer through respond() so as not to 'hack' the answer."""

    def __init__(self, scenario: StudentScenario, r: float = 0.50) -> None:
        if not isinstance(scenario, StudentScenario):
            raise TypeError("scenario must be a StudentScenario")
        if isinstance(r, bool) or not isinstance(r, Real):
            raise TypeError("r must be a real number")
        if r not in (0.25, 0.50, 1.00):
            raise ValueError("r must be 0.25, 0.50, or 1.00")
        self._graph = scenario.graph
        self._streams = RandomStreams(scenario.seed)
        self._r = float(r)
        self._mastery = dict(scenario.initial_mastery)
        self._counts = dict.fromkeys(self._graph.concepts, 0)
        self._trace: list[SimulatorStep] = []

    def mastery_snapshot(self) -> dict[str, bool]:
        """Copy for evaluation, outside the tutor API."""
        return dict(self._mastery)

    @property
    def trace(self) -> tuple[SimulatorStep, ...]:
        """Ensures we can record the trace of Sim steps"""
        return tuple(self._trace)

    def respond(self, concept: str) -> bool:
        """Answer using pre-learning mastery, then learn once (also in diagnostics)."""
        parents = self._graph.direct_prerequisites(concept)  # Validates before mutation.
        opportunity = self._counts[concept]
        before = self._mastery[concept]
        parents_mastered = all(self._mastery[parent] for parent in parents)
        response_draw = self._streams.uniform(concept, "response", opportunity)
        learning_draw = self._streams.uniform(concept, "learning", opportunity)
        correct = response_draw < (0.90 if before else 0.25) # hardcoded threshold for measuring 'correctness' 
        learning_probability = 0.15 if parents_mastered else 0.15 * self._r
        after = before or learning_draw < learning_probability
        self._mastery[concept] = after
        self._counts[concept] += 1
        self._trace.append(SimulatorStep(
            concept, opportunity, before, parents_mastered, response_draw,
            learning_draw, learning_probability, correct, after,
        ))
        return correct


@dataclass(frozen=True)
class SimulationResult:
    """Evaluator output containing the tutor session and separate hidden records."""

    session: PracticeSession
    initial_mastery: tuple[tuple[str, bool], ...]
    final_mastery: tuple[tuple[str, bool], ...]
    trace: tuple[SimulatorStep, ...]


def run_simulation(
    scenario: StudentScenario,
    target: str,
    policy: Policy = Policy.PREREQUISITE_AWARE,
    r: float = 0.50,
    question_budget: int = 100,
) -> SimulationResult:
    """Run one synthetic session, keeping the student outside the tutor.

    Allocate budget-many metadata slots per required concept. This represents
    repeatable practice without exhaustion before the session budget; it does
    not use, extend, or generate content for the demonstration question bank.
    """
    student = SimulatedStudent(scenario, r)
    if isinstance(question_budget, bool) or not isinstance(question_budget, int) or not 1 <= question_budget <= 100:
        raise ValueError("question_budget must be an integer from 1 to 100")
    order = scenario.graph.required_order(target)
    bank = QuestionBank(tuple(
        Question(
            f"simulation-{concept}-{index}", concept,
            "Synthetic simulation opportunity; no learner-facing question content.",
        )
        for concept in order for index in range(question_budget)
    ))
    session = start_session(target, bank, policy, scenario.graph, question_budget=question_budget)
    while (selection := session.next_question()) is not None:
        correct = student.respond(selection.question.concept)
        session.submit_answer(selection.question.identifier, correct)
    return SimulationResult(
        session, scenario.initial_mastery,
        tuple(student.mastery_snapshot().items()), student.trace,
    )
