from dataclasses import FrozenInstanceError
import os
import random
import subprocess
import sys

import pytest

from scholara.bkt import update_mastery
from scholara.graph import PrerequisiteGraph
from scholara.policies import Policy
from scholara.session import SessionStatus
from scholara.simulator import RandomStreams, SimulatedStudent, StudentScenario, run_simulation


def scripted_draws(monkeypatch, initial=(), response=0.99, learning=0.99):
    """Deterministic boundary fixtures, not sampled student data."""
    def uniform(self, concept, channel, opportunity):
        if channel == "initial":
            return 0.0 if concept in initial else 0.99
        return response if channel == "response" else learning
    monkeypatch.setattr(RandomStreams, "uniform", uniform)


def root_graph():
    return PrerequisiteGraph(concepts=("events",), edges=())


def test_initialization_is_topological_with_exact_point_three_boundary(monkeypatch):
    graph = PrerequisiteGraph(
        concepts=("conditional_probability", "joint_probability", "events"),
        edges=(("events", "joint_probability"), ("joint_probability", "conditional_probability")),
    )
    calls = []

    def uniform(self, concept, channel, opportunity):
        calls.append((concept, channel, opportunity))
        return 0.30 if concept == "joint_probability" else 0.299999

    monkeypatch.setattr(RandomStreams, "uniform", uniform)
    scenario = StudentScenario(10, graph)
    assert dict(scenario.initial_mastery) == {
        "events": True, "joint_probability": False, "conditional_probability": False,
    }
    assert calls == [(concept, "initial", 0) for concept in graph.topological_order()]


def test_initialization_requires_every_parent(monkeypatch):
    graph = PrerequisiteGraph(
        concepts=("events", "joint_probability", "conditional_probability"),
        edges=(("events", "conditional_probability"), ("joint_probability", "conditional_probability")),
    )
    scripted_draws(monkeypatch, initial=("events", "conditional_probability"))
    assert dict(StudentScenario(10, graph).initial_mastery) == {
        "events": True, "joint_probability": False, "conditional_probability": False,
    }


@pytest.mark.parametrize("mastered,draw,expected", [
    (False, 0.249999, True), (False, 0.25, False),
    (True, 0.899999, True), (True, 0.90, False),
])
def test_response_probability_boundaries(monkeypatch, mastered, draw, expected):
    scripted_draws(monkeypatch, ("events",) if mastered else (), response=draw)
    student = SimulatedStudent(StudentScenario(1, root_graph()))
    assert student.respond("events") is expected


@pytest.mark.parametrize("r", [0.25, 0.50, 1.00])
@pytest.mark.parametrize("parents_mastered", [False, True])
@pytest.mark.parametrize("below_threshold", [False, True])
def test_learning_probability_boundaries(monkeypatch, r, parents_mastered, below_threshold):
    graph = PrerequisiteGraph(
        concepts=("events", "joint_probability", "conditional_probability"),
        edges=(("events", "conditional_probability"), ("joint_probability", "conditional_probability")),
    )
    probability = 0.15 if parents_mastered else 0.15 * r
    initial = ("events", "joint_probability") if parents_mastered else ("events",)
    scripted_draws(monkeypatch, initial, learning=probability - 1e-8 if below_threshold else probability)
    student = SimulatedStudent(StudentScenario(1, graph), r)
    assert student.respond("conditional_probability") is False
    step = student.trace[0]
    assert step.learning_probability == pytest.approx(probability)
    assert step.prerequisites_mastered is parents_mastered
    assert step.mastered_after is below_threshold
    assert student.mastery_snapshot()["conditional_probability"] is below_threshold
    assert student.mastery_snapshot()["events"] is True  # No unrelated update.


@pytest.mark.parametrize("response,first_correct", [(0.0, True), (0.5, False)])
def test_response_precedes_learning_and_roots_have_full_learning_rate(monkeypatch, response, first_correct):
    scripted_draws(monkeypatch, response=response, learning=0.0)
    student = SimulatedStudent(StudentScenario(1, root_graph()), r=0.25)
    assert student.respond("events") is first_correct
    assert student.respond("events") is True
    assert student.trace[0].learning_probability == 0.15
    assert student.trace[0].mastered_before is False
    assert student.trace[0].mastered_after is True


def test_learning_rechecks_current_direct_parents_not_transitive_ancestors(monkeypatch):
    graph = PrerequisiteGraph(
        concepts=("events", "joint_probability", "conditional_probability"),
        edges=(("events", "joint_probability"), ("joint_probability", "conditional_probability")),
    )
    scripted_draws(monkeypatch, learning=0.05)
    scenario = StudentScenario(1, graph)
    student = SimulatedStudent(scenario, r=0.25)
    student.respond("conditional_probability")  # Blocked parent: .05 >= .0375.
    assert student.trace[-1].mastered_after is False
    # The proposal allows advanced mastery without prerequisite mastery.
    other = SimulatedStudent(scenario, r=1.00)
    other.respond("joint_probability")
    assert other.mastery_snapshot()["joint_probability"] is True
    assert other.mastery_snapshot()["events"] is False
    other.respond("conditional_probability")
    assert other.trace[-1].prerequisites_mastered is True
    assert other.trace[-1].learning_probability == 0.15
    student.respond("events")
    student.respond("joint_probability")
    student.respond("conditional_probability")
    assert student.trace[-1].prerequisites_mastered is True
    assert student.trace[-1].mastered_after is True


def test_no_forgetting_after_slips_and_failed_learning_draws(monkeypatch):
    scripted_draws(monkeypatch, initial=("events",))
    student = SimulatedStudent(StudentScenario(1, root_graph()))
    for _ in range(5):
        assert student.respond("events") is False
        assert student.mastery_snapshot() == {"events": True}


def test_snapshots_and_paired_students_do_not_share_mutable_state(monkeypatch):
    scripted_draws(monkeypatch, learning=0.0)
    scenario = StudentScenario(1, root_graph())
    first, second = SimulatedStudent(scenario), SimulatedStudent(scenario)
    first.mastery_snapshot()["events"] = True
    assert first.mastery_snapshot()["events"] is False
    first.respond("events")
    assert first.mastery_snapshot()["events"] is True
    assert second.mastery_snapshot()["events"] is False
    assert dict(scenario.initial_mastery)["events"] is False
    with pytest.raises(FrozenInstanceError):
        scenario.seed = 4


def test_concept_draws_do_not_depend_on_interleaving_or_other_students():
    graph = PrerequisiteGraph(concepts=("events", "joint_probability"), edges=())
    scenario = StudentScenario(913, graph)
    first, second = SimulatedStudent(scenario), SimulatedStudent(scenario)
    for concept in ("events", "joint_probability", "events", "joint_probability"):
        first.respond(concept)
    for concept in ("joint_probability", "joint_probability", "events", "events"):
        SimulatedStudent(StudentScenario(123, graph)).respond(concept)
        second.respond(concept)
    key = lambda step: (step.concept, step.opportunity)
    assert sorted(first.trace, key=key) == sorted(second.trace, key=key)
    assert [step.opportunity for step in second.trace] == [0, 1, 0, 1]


def test_streams_are_separate_and_stable_across_python_hash_seeds():
    global_state = random.getstate()
    streams = RandomStreams(913)
    values = [streams.uniform("events", channel, 0) for channel in ("initial", "response", "learning")]
    assert len(set(values)) == 3
    assert all(0 <= value < 1 for value in values)
    assert streams.uniform("events", "response", 0) != streams.uniform("events", "response", 1)
    assert RandomStreams(914).uniform("events", "response", 0) != values[1]
    code = "from scholara.simulator import RandomStreams; print(RandomStreams(913).uniform('events', 'response', 0))"
    for hash_seed in ("0", "123"):
        output = subprocess.check_output(
            [sys.executable, "-c", code], env={**os.environ, "PYTHONHASHSEED": hash_seed}, text=True,
        )
        assert float(output) == values[1]
    assert random.getstate() == global_state


def test_all_policies_share_diagnostics_initial_state_and_opportunity_draws():
    scenario = StudentScenario(913)
    results = [run_simulation(scenario, "naive_bayes", policy) for policy in Policy]
    diagnostic_count = len(scenario.graph.required_order("naive_bayes"))
    assert all(result.initial_mastery == scenario.initial_mastery for result in results)
    assert all(result.trace[:diagnostic_count] == results[0].trace[:diagnostic_count] for result in results)
    common_draws = {}
    for result in results:
        repeated = run_simulation(scenario, "naive_bayes", result.session.policy)
        assert repeated.trace == result.trace
        assert repeated.initial_mastery == result.initial_mastery
        assert repeated.final_mastery == result.final_mastery
        assert repeated.session.answer_history == result.session.answer_history
        assert repeated.session.status is result.session.status
        for step in result.trace:
            key = (step.concept, step.opportunity)
            draws = (step.response_draw, step.learning_draw)
            assert common_draws.setdefault(key, draws) == draws


def test_r_does_not_change_initial_state_or_random_draws():
    scenario = StudentScenario(913, root_graph())
    students = [SimulatedStudent(scenario, r) for r in (0.25, 0.50, 1.00)]
    assert all(student.mastery_snapshot() == dict(scenario.initial_mastery) for student in students)
    for student in students:
        student.respond("events")
    assert students[0].trace == students[1].trace == students[2].trace


@pytest.mark.parametrize("policy", list(Policy))
def test_completion_on_last_budget_answer_and_no_bank_exhaustion(monkeypatch, policy):
    scripted_draws(monkeypatch, response=0.0)
    result = run_simulation(StudentScenario(1, root_graph()), "events", policy, question_budget=3)
    assert result.session.status is SessionStatus.COMPLETED
    assert result.session.question_count == len(result.trace) == 3
    assert result.session.mastery["events"] >= 0.90
    assert dict(result.final_mastery)["events"] is False  # Possible premature completion.
    assert result.session.next_question() is None


@pytest.mark.parametrize("policy", list(Policy))
def test_budget_stops_repeatable_opportunities_at_100(monkeypatch, policy):
    scripted_draws(monkeypatch)
    result = run_simulation(StudentScenario(1, root_graph()), "events", policy)
    assert result.session.status is SessionStatus.BUDGET_EXHAUSTED
    assert result.session.question_count == len(result.trace) == 100
    assert result.trace[-1].opportunity == 99
    assert result.session.exhausted_concept is None


def test_diagnostic_learning_and_budget_interruption(monkeypatch):
    scripted_draws(monkeypatch, learning=0.0)
    result = run_simulation(StudentScenario(1), "joint_probability", question_budget=1)
    session = result.session
    assert session.status is SessionStatus.BUDGET_EXHAUSTED
    assert not session.diagnostics_complete
    assert session.answer_history[0].phase == "diagnostic"
    assert result.trace[0].mastered_after is True
    assert session.mastery["events"] == update_mastery(0.30, False).updated_mastery


def test_policy_boundary_receives_only_estimates_and_graph(monkeypatch):
    import scholara.session as session_module

    actual_select = session_module.select_concept
    calls = []

    def spy(policy, required_order, mastery, graph, threshold):
        assert isinstance(policy, Policy)
        assert isinstance(required_order, tuple)
        assert isinstance(graph, PrerequisiteGraph)
        assert set(mastery) == set(required_order)
        assert all(type(value) is float for value in mastery.values())
        assert threshold == 0.90
        calls.append(dict(mastery))
        return actual_select(policy, required_order, mastery, graph, threshold)

    monkeypatch.setattr(session_module, "select_concept", spy)
    result = run_simulation(StudentScenario(913), "naive_bayes")
    assert calls
    assert not any(isinstance(value, (SimulatedStudent, StudentScenario, RandomStreams))
                   for value in vars(result.session).values())
    assert not hasattr(result.session, "trace")
    assert not hasattr(result.session, "final_mastery")


@pytest.mark.parametrize("r", [0, 0.75, float("nan"), float("inf")])
def test_invalid_learning_settings(r):
    with pytest.raises(ValueError, match="r must"):
        SimulatedStudent(StudentScenario(1), r)


@pytest.mark.parametrize("seed", [True, "1", 1.5])
def test_invalid_seed_types(seed):
    with pytest.raises(TypeError, match="seed"):
        StudentScenario(seed)


def test_invalid_calls_leave_student_unchanged():
    with pytest.raises(ValueError, match="seed"):
        StudentScenario(-1)
    student = SimulatedStudent(StudentScenario(1))
    before = student.mastery_snapshot()
    with pytest.raises(ValueError, match="unknown concept"):
        student.respond("unknown")
    assert student.mastery_snapshot() == before
    assert student.trace == ()
    for budget in (0, 101, True, 1.5):
        with pytest.raises(ValueError, match="question_budget"):
            run_simulation(StudentScenario(1), "events", question_budget=budget)
