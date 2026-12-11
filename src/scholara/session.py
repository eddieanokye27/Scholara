"""In-memory practice sessions using observable answers and BKT estimates."""

from dataclasses import dataclass
from enum import Enum
from math import isfinite
from numbers import Real

from scholara.bkt import BKTParameters, update_mastery
from scholara.graph import PrerequisiteGraph
from scholara.policies import NoEligibleConceptError, Policy, select_concept
from scholara.questions import Question, QuestionBank


class SessionStatus(str, Enum):
    ACTIVE = "active"
    PAUSED = "paused"
    COMPLETED = "completed"
    QUESTION_EXHAUSTED = "question_exhausted"
    BUDGET_EXHAUSTED = "budget_exhausted"
    NO_ELIGIBLE_CONCEPT = "no_eligible_concept"


@dataclass(frozen=True)
class DecisionExplanation:
    phase: str
    selected_concept: str
    estimated_mastery: float
    rule: str
    prerequisite_estimates: tuple[tuple[str, float], ...]


@dataclass(frozen=True)
class QuestionSelection:
    question: Question
    explanation: DecisionExplanation


@dataclass(frozen=True)
class AnswerRecord:
    question_id: str
    phase: str
    concept: str
    correct: bool
    prior: float
    observation_posterior: float
    updated_mastery: float


class PracticeSession:
    """A stateful tutor session with no simulator state or UI dependency."""

    def __init__(
        self,
        target: str,
        bank: QuestionBank,
        policy: Policy = Policy.PREREQUISITE_AWARE,
        graph: PrerequisiteGraph | None = None,
        parameters: BKTParameters | None = None,
        threshold: float = 0.90,
        question_budget: int = 100,
        auto_advance: bool = False,
    ) -> None:
        if not isinstance(bank, QuestionBank):
            raise TypeError("bank must be a QuestionBank")
        if not isinstance(policy, Policy):
            raise ValueError("unknown policy")
        if parameters is None:
            parameters = BKTParameters()
        if not isinstance(parameters, BKTParameters):
            raise TypeError("parameters must be BKTParameters")
        if isinstance(threshold, bool) or not isinstance(threshold, Real) or not 0 <= threshold <= 1 or not isfinite(threshold):
            raise ValueError("threshold must be a finite probability")
        if isinstance(question_budget, bool) or not isinstance(question_budget, int) or not 1 <= question_budget <= 100:
            raise ValueError("question_budget must be an integer from 1 to 100")
        if not isinstance(auto_advance, bool):
            raise TypeError("auto_advance must be a bool")

        self.graph = graph if graph is not None else PrerequisiteGraph()
        if not isinstance(self.graph, PrerequisiteGraph):
            raise TypeError("graph must be a PrerequisiteGraph")
        self.starting_target = target
        self.target = target
        self.required_concepts = self.graph.required_concepts(target)
        self.required_order = self.graph.required_order(target)
        self.bank = bank
        self.policy = policy
        self.parameters = parameters
        self.threshold = float(threshold)
        self.question_budget = question_budget
        self.auto_advance = auto_advance
        self.mastery = {concept: parameters.initial_mastery for concept in self.required_order}
        self.diagnostic_index = 0
        self.presented_question_ids: list[str] = []
        self.answered_question_ids: list[str] = []
        self.answer_history: list[AnswerRecord] = []
        self.pending: QuestionSelection | None = None
        self.status = SessionStatus.ACTIVE
        self.stopping_reason: str | None = None
        self.exhausted_concept: str | None = None

    @property
    def diagnostics_complete(self) -> bool:
        return self.diagnostic_index == len(self.required_order)

    @property
    def question_count(self) -> int:
        return len(self.answered_question_ids)

    def _stop(self, status: SessionStatus, concept: str | None = None) -> None:
        self.status = status
        self.stopping_reason = status.value
        self.exhausted_concept = concept

    def _goal_met(self) -> bool:
        return all(self.mastery[concept] >= self.threshold for concept in self.required_order)

    def _advance_goal(self) -> bool:
        """Extend a completed lesson to one eligible child, then another eligible topic."""

        if not self.auto_advance or self.question_count >= self.question_budget:
            return False
        order = self.graph.topological_order()
        direct_children = {
            child for parent, child in self.graph.edges if parent == self.target
        }
        for candidates in (
            (concept for concept in order if concept in direct_children),
            (concept for concept in order if concept not in direct_children),
        ):
            for concept in candidates:
                if concept in self.required_concepts:
                    continue
                if all(
                    self.mastery.get(parent, -1) >= self.threshold
                    for parent in self.graph.direct_prerequisites(concept)
                ):
                    self.target = concept
                    self.required_concepts = self.required_concepts | {concept}
                    self.required_order = (*self.required_order, concept)
                    self.mastery[concept] = self.parameters.initial_mastery
                    self.status = SessionStatus.ACTIVE
                    self.stopping_reason = None
                    return True
        return False

    def enable_auto_advance(self) -> None:
        """Turn on graph progression for a UI session, including a completed save."""

        self.auto_advance = True
        if self.status is SessionStatus.COMPLETED:
            self._advance_goal()

    def next_question(self) -> QuestionSelection | None:
        """Return a stable pending question, or select one if active."""

        if self.status is not SessionStatus.ACTIVE:
            return None
        if self.pending is not None:
            return self.pending
        if self.diagnostics_complete and self._goal_met():
            self._stop(SessionStatus.COMPLETED)
            if not self._advance_goal():
                return None
        if self.question_count >= self.question_budget:
            self._stop(SessionStatus.BUDGET_EXHAUSTED)
            return None

        if not self.diagnostics_complete:
            phase = "diagnostic"
            concept = self.required_order[self.diagnostic_index]
            rule = "next_required_concept_in_topological_order"
        else:
            phase = "practice"
            rule = self.policy.value
            try:
                concept = select_concept(
                    self.policy, self.required_order, self.mastery, self.graph, self.threshold
                )
            except NoEligibleConceptError:
                self._stop(SessionStatus.NO_ELIGIBLE_CONCEPT)
                return None
            if concept is None:
                self._stop(SessionStatus.COMPLETED)
                return None

        question = self.bank.first_unused(concept, set(self.presented_question_ids))
        if question is None:
            self._stop(SessionStatus.QUESTION_EXHAUSTED, concept)
            return None
        prerequisites = tuple(
            (parent, self.mastery[parent])
            for parent in self.graph.direct_prerequisites(concept)
        )
        explanation = DecisionExplanation(
            phase=phase,
            selected_concept=concept,
            estimated_mastery=self.mastery[concept],
            rule=rule,
            prerequisite_estimates=prerequisites,
        )
        self.pending = QuestionSelection(question, explanation)
        self.presented_question_ids.append(question.identifier)
        return self.pending

    def submit_answer(self, question_id: str, correct: bool) -> AnswerRecord:
        """Record one answer to the pending question and update its estimate."""

        if question_id in self.answered_question_ids:
            raise ValueError(f"question {question_id!r} was already answered")
        if self.status is not SessionStatus.ACTIVE:
            raise ValueError("session is not active")
        if self.pending is None or self.pending.question.identifier != question_id:
            raise ValueError("question is not currently pending")

        selection = self.pending
        concept = selection.question.concept
        update = update_mastery(self.mastery[concept], correct, self.parameters)
        record = AnswerRecord(
            question_id=question_id,
            phase=selection.explanation.phase,
            concept=concept,
            correct=correct,
            prior=update.prior,
            observation_posterior=update.observation_posterior,
            updated_mastery=update.updated_mastery,
        )
        self.mastery[concept] = update.updated_mastery
        self.answered_question_ids.append(question_id)
        self.answer_history.append(record)
        self.pending = None
        if record.phase == "diagnostic":
            self.diagnostic_index += 1

        # Diagnostics must finish first. A final-answer success wins over budget.
        if self.diagnostics_complete and self._goal_met():
            self._stop(SessionStatus.COMPLETED)
            self._advance_goal()
        elif self.question_count >= self.question_budget:
            self._stop(SessionStatus.BUDGET_EXHAUSTED)
        return record

    def pause(self) -> None:
        if self.status is not SessionStatus.ACTIVE:
            raise ValueError("only an active session can be paused")
        self.status = SessionStatus.PAUSED
        self.stopping_reason = SessionStatus.PAUSED.value

    def resume(self) -> None:
        if self.status is not SessionStatus.PAUSED:
            raise ValueError("only a paused session can be resumed")
        self.status = SessionStatus.ACTIVE
        self.stopping_reason = None


def start_session(
    target: str,
    bank: QuestionBank,
    policy: Policy = Policy.PREREQUISITE_AWARE,
    graph: PrerequisiteGraph | None = None,
    parameters: BKTParameters | None = None,
    threshold: float = 0.90,
    question_budget: int = 100,
    auto_advance: bool = False,
) -> PracticeSession:
    """Create an in-memory session; call next_question to present its first question."""

    return PracticeSession(target, bank, policy, graph, parameters, threshold, question_budget, auto_advance)
