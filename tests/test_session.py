import pytest

from scholara.bkt import BKTParameters, update_mastery
from scholara.graph import PrerequisiteGraph
from scholara.policies import Policy
from scholara.questions import Question, QuestionBank
from scholara.session import SessionStatus, start_session


def synthetic_bank(concepts, count=4):
    return QuestionBank(tuple(
        Question(f"synthetic-{concept}-{number}", concept, "Synthetic test prompt")
        for concept in concepts for number in range(1, count + 1)
    ))


@pytest.mark.parametrize("policy", list(Policy))
def test_required_filter_and_shared_diagnostic_order(policy):
    graph = PrerequisiteGraph()
    session = start_session("bayes_theorem", synthetic_bank(graph.concepts), policy, graph)
    expected = graph.required_order("bayes_theorem")
    assert session.required_concepts == graph.required_concepts("bayes_theorem")
    assert "independence" not in session.mastery
    for concept in expected:
        selection = session.next_question()
        assert selection.question.concept == concept
        assert selection.explanation.phase == "diagnostic"
        assert selection.explanation.rule == "next_required_concept_in_topological_order"
        assert selection.explanation.estimated_mastery == 0.30
        record = session.submit_answer(selection.question.identifier, False)
        assert record.phase == "diagnostic"
        assert record.concept == concept
        assert record.observation_posterior < record.updated_mastery
    assert session.diagnostics_complete
    assert session.question_count == len(expected)
    assert session.status is SessionStatus.ACTIVE


def test_pending_stability_and_duplicate_or_wrong_answer_rejection():
    session = start_session("events", synthetic_bank(("events",)))
    selection = session.next_question()
    assert session.next_question() is selection
    assert session.presented_question_ids == [selection.question.identifier]
    with pytest.raises(ValueError, match="not currently pending"):
        session.submit_answer("synthetic-events-2", True)
    with pytest.raises(TypeError, match="bool"):
        session.submit_answer(selection.question.identifier, 1)
    assert session.question_count == 0
    assert session.pending is selection
    record = session.submit_answer(selection.question.identifier, True)
    expected = update_mastery(0.30, True)
    assert record.prior == expected.prior
    assert record.observation_posterior == expected.observation_posterior
    assert record.updated_mastery == expected.updated_mastery
    with pytest.raises(ValueError, match="already answered"):
        session.submit_answer(selection.question.identifier, True)
    assert session.next_question().question.identifier == "synthetic-events-2"


def test_pause_and_resume_preserve_pending_question_and_progress():
    session = start_session("events", synthetic_bank(("events",)))
    first = session.next_question()
    session.pause()
    assert session.status is SessionStatus.PAUSED
    assert session.stopping_reason == "paused"
    assert session.next_question() is None
    with pytest.raises(ValueError, match="not active"):
        session.submit_answer(first.question.identifier, True)
    session.resume()
    assert session.next_question() is first
    session.submit_answer(first.question.identifier, False)
    second = session.next_question()
    session.pause()
    session.resume()
    assert session.next_question() is second
    assert session.question_count == 1
    assert len(session.presented_question_ids) == 2


def test_success_requires_all_required_estimates():
    bank = synthetic_bank(("events", "joint_probability"), count=5)
    session = start_session("joint_probability", bank)
    for _ in range(2):
        selection = session.next_question()
        session.submit_answer(selection.question.identifier, True)
    assert session.diagnostics_complete
    assert session.status is SessionStatus.ACTIVE
    for _ in range(2):
        selection = session.next_question()
        assert selection.question.concept == "events"
        session.submit_answer(selection.question.identifier, True)
    assert session.mastery["events"] >= 0.90
    assert session.mastery["joint_probability"] < 0.90
    assert session.status is SessionStatus.ACTIVE
    assert session.next_question().question.concept == "joint_probability"


def test_success_on_final_permitted_answer_precedes_budget_exhaustion():
    session = start_session("events", synthetic_bank(("events",), count=3), question_budget=3)
    for _ in range(3):
        selection = session.next_question()
        session.submit_answer(selection.question.identifier, True)
    assert session.question_count == 3
    assert session.mastery["events"] >= 0.90
    assert session.status is SessionStatus.COMPLETED
    assert session.stopping_reason == "completed"
    assert session.next_question() is None


def test_diagnostic_interrupted_by_budget_without_false_completion():
    session = start_session(
        "joint_probability", synthetic_bank(("events", "joint_probability")), question_budget=1
    )
    selection = session.next_question()
    session.submit_answer(selection.question.identifier, True)
    assert not session.diagnostics_complete
    assert session.diagnostic_index == 1
    assert session.status is SessionStatus.BUDGET_EXHAUSTED
    assert session.question_count == 1
    assert session.next_question() is None


def test_diagnostic_question_exhaustion_records_concept():
    session = start_session("joint_probability", synthetic_bank(("events",), count=1))
    first = session.next_question()
    session.submit_answer(first.question.identifier, False)
    assert session.next_question() is None
    assert not session.diagnostics_complete
    assert session.status is SessionStatus.QUESTION_EXHAUSTED
    assert session.exhausted_concept == "joint_probability"


def test_practice_question_exhaustion_does_not_switch_concepts():
    session = start_session("events", synthetic_bank(("events",), count=1))
    selection = session.next_question()
    session.submit_answer(selection.question.identifier, False)
    assert session.next_question() is None
    assert session.status is SessionStatus.QUESTION_EXHAUSTED
    assert session.exhausted_concept == "events"
    assert session.question_count == 1


def test_budget_exhaustion_after_practice_answer():
    session = start_session("events", synthetic_bank(("events",), count=3), question_budget=2)
    for _ in range(2):
        selection = session.next_question()
        session.submit_answer(selection.question.identifier, False)
    assert session.status is SessionStatus.BUDGET_EXHAUSTED
    assert session.question_count == 2
    assert len(session.presented_question_ids) == 2


def test_repeated_incorrect_then_improving_answers():
    session = start_session("events", synthetic_bank(("events",), count=8), threshold=0.99)
    estimates = []
    for correct in (False, False, True, True, True):
        selection = session.next_question()
        record = session.submit_answer(selection.question.identifier, correct)
        estimates.append(record.updated_mastery)
    assert estimates[1] < estimates[0] < 0.30
    assert estimates[2] < estimates[3] < estimates[4]
    assert session.question_count == 5
    assert len(set(session.presented_question_ids)) == 5


def test_diagnostics_ignore_prerequisite_eligibility():
    session = start_session("joint_probability", synthetic_bank(("events", "joint_probability")))
    first = session.next_question()
    session.submit_answer(first.question.identifier, False)
    second = session.next_question()
    assert session.mastery["events"] < 0.90
    assert second.question.concept == "joint_probability"
    assert second.explanation.prerequisite_estimates[0][0] == "events"


@pytest.mark.parametrize("policy,expected", [
    (Policy.FIXED_ORDER, "events"),
    (Policy.GOAL_FIRST, "bayes_theorem"),
    (Policy.WEAKEST_FIRST, "bayes_theorem"),
    (Policy.PREREQUISITE_AWARE, "events"),
])
def test_session_uses_policy_after_identical_branching_diagnostics(policy, expected):
    graph = PrerequisiteGraph(
        concepts=("events", "joint_probability", "conditional_probability", "bayes_theorem"),
        edges=(
            ("events", "joint_probability"),
            ("events", "conditional_probability"),
            ("joint_probability", "bayes_theorem"),
            ("conditional_probability", "bayes_theorem"),
        ),
    )
    session = start_session("bayes_theorem", synthetic_bank(graph.concepts), policy, graph)
    for correct in (True, True, True, False):
        selection = session.next_question()
        session.submit_answer(selection.question.identifier, correct)
    assert session.diagnostics_complete
    selection = session.next_question()
    assert selection.question.concept == expected
    assert selection.explanation.phase == "practice"
    assert selection.explanation.rule == policy.value
    assert selection.explanation.estimated_mastery == session.mastery[expected]


def test_bank_order_not_identifier_sort_order():
    bank = QuestionBank((
        Question("synthetic-z", "events", "Synthetic prompt"),
        Question("synthetic-a", "events", "Synthetic prompt"),
    ))
    session = start_session("events", bank)
    assert session.next_question().question.identifier == "synthetic-z"
    session.submit_answer("synthetic-z", False)
    assert session.next_question().question.identifier == "synthetic-a"


def test_session_rejects_invalid_configuration_and_bank_ids():
    bank = synthetic_bank(("events",))
    with pytest.raises(ValueError, match="question_budget"):
        start_session("events", bank, question_budget=101)
    with pytest.raises(ValueError, match="threshold"):
        start_session("events", bank, threshold=float("nan"))
    with pytest.raises(ValueError, match="unique"):
        QuestionBank((bank.questions[0], bank.questions[0]))
    with pytest.raises(ValueError, match="unknown concept"):
        Question("bad", "unknown", "Synthetic prompt")


def test_auto_advance_keeps_estimates_and_chooses_eligible_child():
    graph = PrerequisiteGraph(
        concepts=("events", "joint_probability", "conditional_probability"),
        edges=(("events", "joint_probability"), ("events", "conditional_probability"),
               ("joint_probability", "conditional_probability")),
    )
    session = start_session("events", synthetic_bank(graph.concepts), graph=graph, auto_advance=True)
    for _ in range(3):
        question = session.next_question().question
        session.submit_answer(question.identifier, True)
    assert session.target == "joint_probability"
    assert session.status is SessionStatus.ACTIVE
    assert session.mastery["events"] >= session.threshold
    assert session.question_count == 3
    assert session.next_question().question.concept == "joint_probability"
    assert session.next_question().explanation.phase == "diagnostic"
    for _ in range(3):
        question = session.next_question().question
        session.submit_answer(question.identifier, True)
    assert session.target == "conditional_probability"
    assert session.question_count == 6
    assert session.required_order == graph.required_order("conditional_probability")


def test_auto_advance_returns_to_another_branch_when_child_is_blocked():
    graph = PrerequisiteGraph()
    session = start_session("bayes_theorem", synthetic_bank(graph.concepts), graph=graph, auto_advance=True)
    # Naive Bayes is a child, but its other parent is not yet mastered.
    while session.target == "bayes_theorem" and session.status is SessionStatus.ACTIVE:
        question = session.next_question().question
        session.submit_answer(question.identifier, True)
    assert session.target == "independence"
    assert session.mastery["bayes_theorem"] >= session.threshold
    assert session.next_question().question.concept == "independence"
    diagnostic = session.next_question()
    session.submit_answer(diagnostic.question.identifier, True)
    practice = session.next_question()
    assert practice.question.concept == "independence"
    assert practice.explanation.phase == "practice"


def test_auto_advance_respects_budget_and_manual_sessions():
    graph = PrerequisiteGraph(
        concepts=("events", "joint_probability"), edges=(("events", "joint_probability"),),
    )
    bank = synthetic_bank(graph.concepts)
    manual = start_session("events", bank, graph=graph)
    limited = start_session("events", bank, graph=graph, auto_advance=True, question_budget=3)
    for session in (manual, limited):
        for _ in range(3):
            question = session.next_question().question
            session.submit_answer(question.identifier, True)
        assert session.status is SessionStatus.COMPLETED
        assert session.target == "events"
    manual.enable_auto_advance()
    assert manual.target == "joint_probability"
    assert manual.status is SessionStatus.ACTIVE


def test_auto_advance_completes_after_last_topic():
    graph = PrerequisiteGraph(
        concepts=("events", "joint_probability"), edges=(("events", "joint_probability"),),
    )
    session = start_session("events", synthetic_bank(graph.concepts), graph=graph, auto_advance=True)
    for _ in range(6):
        selection = session.next_question()
        session.submit_answer(selection.question.identifier, True)
    assert session.status is SessionStatus.COMPLETED
    assert session.required_concepts == frozenset(graph.concepts)
    assert session.next_question() is None
