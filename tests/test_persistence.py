import json

import pytest

import scholara.persistence as persistence
from scholara.bkt import BKTParameters
from scholara.graph import PrerequisiteGraph
from scholara.persistence import SessionFormatError, SessionIOError, load_session, save_session
from scholara.policies import Policy
from scholara.questions import Question, QuestionBank
from scholara.session import SessionStatus, start_session


def synthetic_session(policy=Policy.PREREQUISITE_AWARE, count=8, **kwargs):
    graph = PrerequisiteGraph(
        concepts=("events", "joint_probability"), edges=(("events", "joint_probability"),),
    )
    bank = QuestionBank(tuple(
        Question(f"synthetic-{concept}-{index}", concept, "Synthetic prompt: café ∩ Ω")
        for index in reversed(range(count)) for concept in graph.concepts
    ))
    return start_session("joint_probability", bank, policy, graph, **kwargs)


def answer(session, correct):
    selection = session.next_question()
    return session.submit_answer(selection.question.identifier, correct)


def assert_same(first, second):
    assert vars(first) == vars(second)
    assert first is not second


@pytest.mark.parametrize("policy", list(Policy))
@pytest.mark.parametrize("answers", [(), (False,), (True, False), (False, False, True)])
@pytest.mark.parametrize("pending,paused", [(False, False), (True, False), (False, True), (True, True)])
def test_diagnostic_and_practice_round_trips(tmp_path, policy, answers, pending, paused):
    session = synthetic_session(policy, parameters=BKTParameters(0.2, 0.2, 0.05, 0.1), threshold=0.95)
    for correct in answers:
        answer(session, correct)
    if pending:
        session.next_question()
    if paused:
        session.pause()
    before = persistence._document(session)
    path = tmp_path / "session.json"
    save_session(session, path)
    restored = load_session(path)
    assert_same(session, restored)
    assert persistence._document(session) == before  # Save/load did not advance the original.
    assert restored.bank.questions[0].prompt.endswith("café ∩ Ω")
    assert restored.bank.questions[0].identifier.endswith("-7")  # Preserve bank order.
    if paused:
        assert restored.next_question() is None
        session.resume()
        restored.resume()
    for correct in (True, False, True, True, True, True, True, True, True):
        assert session.next_question() == restored.next_question()
        if session.next_question() is None:
            break
        assert answer(session, correct) == answer(restored, correct)
        assert_same(session, restored)


@pytest.mark.parametrize("kind", ["completed", "budget", "diagnostic_budget", "diagnostic_exhausted", "practice_exhausted"])
def test_terminal_round_trips(tmp_path, kind):
    session = synthetic_session(count=3, question_budget=6 if kind == "completed" else 100)
    if kind == "completed":
        while session.status is SessionStatus.ACTIVE:
            answer(session, True)
        assert session.status is SessionStatus.COMPLETED  # Last permitted answer succeeds.
    elif kind in ("budget", "diagnostic_budget"):
        session = synthetic_session(question_budget=3 if kind == "budget" else 1)
        while session.status is SessionStatus.ACTIVE:
            answer(session, False)
        assert session.status is SessionStatus.BUDGET_EXHAUSTED
    elif kind == "diagnostic_exhausted":
        session = synthetic_session(count=0)
        assert session.next_question() is None
        assert session.status is SessionStatus.QUESTION_EXHAUSTED
    else:
        session = synthetic_session(count=1)
        answer(session, False)
        answer(session, False)
        assert session.next_question() is None
        assert session.status is SessionStatus.QUESTION_EXHAUSTED
    path = tmp_path / "terminal.json"
    save_session(session, path)
    restored = load_session(path)
    assert_same(session, restored)
    assert restored.next_question() is None
    with pytest.raises(ValueError, match="paused"):
        restored.resume()


def test_ready_to_exhaust_is_distinct_from_observed_exhaustion(tmp_path):
    session = synthetic_session(count=0)
    path = tmp_path / "empty.json"
    save_session(session, path)
    restored = load_session(path)
    assert restored.status is SessionStatus.ACTIVE
    assert restored.next_question() is None
    assert restored.status is SessionStatus.QUESTION_EXHAUSTED


def test_loaded_sessions_do_not_share_mutable_state(tmp_path):
    session = synthetic_session()
    path = tmp_path / "session.json"
    save_session(session, path)
    first, second = load_session(path), load_session(path)
    answer(first, True)
    assert second.question_count == session.question_count == 0
    assert second.mastery == session.mastery


def valid_document(tmp_path):
    session = synthetic_session()
    answer(session, False)
    answer(session, True)
    session.next_question()
    session.pause()
    path = tmp_path / "session.json"
    save_session(session, path)
    return path, json.loads(path.read_text())


@pytest.mark.parametrize("keys,value", [
    (("schema_version",), 999), (("schema_version",), True), (("schema_version",), 1.0),
    (("config", "policy"), "unknown"), (("config", "target"), "unknown"),
    (("config", "question_budget"), True), (("config", "question_budget"), 101),
    (("config", "threshold"), -0.1), (("config", "parameters", "guess"), "0.25"),
    (("config", "graph", "concepts"), ["events", "events"]),
    (("config", "graph", "edges"), [["events", "joint_probability"], ["joint_probability", "events"]]),
    (("config", "bank", 0, "identifier"), ""),
    (("config", "bank", 0, "concept"), "unknown"),
    (("state", "mastery", "events"), 0.5),
    (("state", "diagnostic_index"), True), (("state", "diagnostic_index"), 2.0),
    (("state", "required_order"), ["joint_probability", "events"]),
    (("state", "required_concepts"), ["events"]),
    (("state", "presented_question_ids"), ["unknown"]),
    (("state", "answered_question_ids"), []),
    (("state", "answer_history", 0, "correct"), 0),
    (("state", "answer_history", 0, "phase"), "practice"),
    (("state", "answer_history", 0, "concept"), "joint_probability"),
    (("state", "answer_history", 0, "question_id"), "unknown"),
    (("state", "answer_history", 0, "prior"), 0.4),
    (("state", "answer_history", 0, "observation_posterior"), 0.5),
    (("state", "answer_history", 0, "updated_mastery"), 0.5),
    (("state", "pending", "question", "identifier"), "unknown"),
    (("state", "pending", "explanation", "rule"), "weakest_first"),
    (("state", "pending", "explanation", "estimated_mastery"), True),
    (("state", "pending", "explanation", "prerequisite_estimates"), [["unknown", 0.9]]),
    (("state", "status"), "completed"), (("state", "status"), "unknown"),
    (("state", "stopping_reason"), "completed"),
    (("state", "exhausted_concept"), "events"),
])
def test_inconsistent_fields_are_rejected(tmp_path, keys, value):
    path, document = valid_document(tmp_path)
    current = document
    for key in keys[:-1]:
        current = current[key]
    current[keys[-1]] = value
    path.write_text(json.dumps(document))
    with pytest.raises(SessionFormatError):
        load_session(path)


@pytest.mark.parametrize("mutation", ["missing", "extra", "duplicate_bank", "duplicate_history", "duplicate_ids", "wrong_bank_order"])
def test_missing_extra_duplicate_and_reordered_data_rejected(tmp_path, mutation):
    path, document = valid_document(tmp_path)
    if mutation == "missing":
        del document["config"]["parameters"]["guess"]
    elif mutation == "extra":
        document["state"]["hidden_mastery"] = {"events": True}
    elif mutation == "duplicate_bank":
        document["config"]["bank"].append(document["config"]["bank"][0])
    elif mutation == "duplicate_history":
        document["state"]["answer_history"].append(document["state"]["answer_history"][0])
    elif mutation == "duplicate_ids":
        document["state"]["answered_question_ids"] *= 2
    else:
        document["config"]["bank"].reverse()
    path.write_text(json.dumps(document))
    with pytest.raises(SessionFormatError):
        load_session(path)


@pytest.mark.parametrize("contents", [
    "{", "[]", "null", '{"schema_version":1,"schema_version":1}',
    '{"x":NaN}', '{"x":Infinity}', '{"x":-Infinity}', '{"x":1e999}',
])
def test_malformed_json_duplicate_fields_and_nonfinite_numbers(tmp_path, contents):
    path = tmp_path / "bad.json"
    path.write_text(contents)
    with pytest.raises(SessionFormatError):
        load_session(path)


def test_invalid_encoding_and_filesystem_errors(tmp_path):
    path = tmp_path / "bad.json"
    path.write_bytes(b"\xff")
    with pytest.raises(SessionFormatError, match="UTF-8"):
        load_session(path)
    with pytest.raises(SessionIOError, match="cannot load"):
        load_session(tmp_path / "missing.json")
    with pytest.raises(SessionIOError, match="cannot save"):
        save_session(synthetic_session(), tmp_path / "missing" / "session.json")


@pytest.mark.parametrize("failure", ["write", "flush", "fsync", "replace"])
def test_atomic_failure_preserves_existing_save_and_cleans_temp(tmp_path, monkeypatch, failure):
    path = tmp_path / "session.json"
    session = synthetic_session()
    save_session(session, path)
    original = path.read_bytes()
    answer(session, False)

    def fail(*args, **kwargs):
        raise OSError("injected filesystem failure")

    if failure in ("write", "flush"):
        factory = persistence.tempfile.NamedTemporaryFile

        class FailingFile:
            def __init__(self, *args, **kwargs):
                self.handle = factory(*args, **kwargs)

            def __enter__(self):
                return self

            def __exit__(self, *args):
                self.handle.close()

            def __getattr__(self, name):
                if name == failure:
                    return fail
                return getattr(self.handle, name)

        monkeypatch.setattr(persistence.tempfile, "NamedTemporaryFile", FailingFile)
    else:
        monkeypatch.setattr(persistence.os, failure, fail)
    with pytest.raises(SessionIOError, match="injected filesystem failure"):
        save_session(session, path)
    assert path.read_bytes() == original
    assert list(tmp_path.iterdir()) == [path]
    assert load_session(path).question_count == 0


def test_invalid_session_cannot_overwrite_valid_save(tmp_path):
    path = tmp_path / "session.json"
    session = synthetic_session()
    save_session(session, path)
    original = path.read_bytes()
    session.mastery["events"] = float("nan")
    with pytest.raises(SessionFormatError):
        save_session(session, path)
    assert path.read_bytes() == original


def test_saves_allowlist_tutor_state_only(tmp_path):
    session = synthetic_session()
    session.hidden_mastery = {"events": True}  # Even accidental extra attributes are excluded.
    session.random_streams = "evaluator-only fixture"
    path = tmp_path / "session.json"
    save_session(session, path)
    text = path.read_text()
    assert "hidden_mastery" not in text
    assert "random_streams" not in text
    assert not hasattr(load_session(path), "hidden_mastery")


def test_v1_metadata_migration_is_explicit_and_does_not_invent_content(tmp_path):
    path, document = valid_document(tmp_path)
    document["schema_version"] = 1
    del document["config"]["starting_target"]
    del document["config"]["auto_advance"]
    old_fields = ("identifier", "concept", "prompt")
    document["config"]["bank"] = [
        {key: question[key] for key in old_fields} for question in document["config"]["bank"]
    ]
    pending = document["state"]["pending"]
    pending["question"] = {key: pending["question"][key] for key in old_fields}
    path.write_text(json.dumps(document))
    restored = load_session(path)
    assert restored.status is SessionStatus.PAUSED
    assert restored.question_count == 2
    assert restored.pending.question.review_status == "metadata"
    assert restored.pending.question.choices == ()
    assert restored.pending.question.correct_index is None
    # Core replay/continuation still works with externally supplied correctness.
    restored.resume()
    restored.submit_answer(restored.pending.question.identifier, True)
    save_session(restored, path)
    assert json.loads(path.read_text())["schema_version"] == 3


def test_v2_save_migrates_without_enabling_auto_advance(tmp_path):
    path, document = valid_document(tmp_path)
    document["schema_version"] = 2
    del document["config"]["starting_target"]
    del document["config"]["auto_advance"]
    path.write_text(json.dumps(document))
    restored = load_session(path)
    assert restored.auto_advance is False
    assert restored.starting_target == restored.target == "joint_probability"


def test_auto_advance_round_trip_after_goal_transition(tmp_path):
    graph = PrerequisiteGraph(
        concepts=("events", "joint_probability"), edges=(("events", "joint_probability"),),
    )
    bank = QuestionBank(tuple(
        Question(f"synthetic-{concept}-{index}", concept, "Synthetic prompt")
        for concept in graph.concepts for index in range(4)
    ))
    session = start_session("events", bank, graph=graph, auto_advance=True)
    for _ in range(3):
        answer(session, True)
    assert session.target == "joint_probability"
    session.next_question()
    path = tmp_path / "progress.json"
    save_session(session, path)
    restored = load_session(path)
    assert_same(session, restored)
    assert restored.pending.question.concept == "joint_probability"


def test_auto_advance_round_trip_after_branch_fallback(tmp_path):
    graph = PrerequisiteGraph()
    bank = QuestionBank(tuple(
        Question(f"synthetic-{concept}-{index}", concept, "Synthetic prompt")
        for concept in graph.concepts for index in range(4)
    ))
    session = start_session("bayes_theorem", bank, graph=graph, auto_advance=True)
    while session.target == "bayes_theorem":
        answer(session, True)
    assert session.target == "independence"
    answer(session, True)  # New topic's diagnostic.
    session.next_question()  # Its first practice selection.
    path = tmp_path / "branch.json"
    save_session(session, path)
    assert_same(session, load_session(path))


def test_v2_multiple_choice_content_round_trip_and_download_text(tmp_path):
    from scholara.persistence import dumps_session, loads_session
    question = Question("synthetic-mcq", "events", "Synthetic grading fixture",
                        ("Placeholder A", "Placeholder B"), 1, "Synthetic explanation", "synthetic")
    session = start_session("events", QuestionBank((question,)))
    pending = session.next_question()
    restored = loads_session(dumps_session(session))
    assert restored.pending == pending
    assert restored.pending.question.grade(0) is False
    assert restored.pending.question.grade(1) is True
    assert restored.bank == session.bank
    document = json.loads(dumps_session(session))
    document["state"]["pending"]["question"]["correct_index"] = 0
    with pytest.raises(SessionFormatError):
        loads_session(json.dumps(document))


def test_custom_graph_is_preserved_when_restoring(tmp_path):
    legacy = PrerequisiteGraph(edges=(("events", "independence"),))
    session = start_session("independence", QuestionBank(()), graph=legacy)
    path = tmp_path / "legacy-graph.json"
    save_session(session, path)
    restored = load_session(path)
    assert restored.graph.edges == legacy.edges
    assert "conditional_probability" not in restored.required_concepts
    assert "conditional_probability" in PrerequisiteGraph().required_concepts("independence")
