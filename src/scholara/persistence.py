"""Versioned, validated JSON saves for tutor sessions only."""

from dataclasses import asdict
from copy import deepcopy
import json
from math import isfinite
import os
from pathlib import Path
import tempfile

from scholara.bkt import BKTParameters
from scholara.graph import PrerequisiteGraph
from scholara.policies import Policy
from scholara.questions import Question, QuestionBank
from scholara.session import PracticeSession, SessionStatus, start_session


SCHEMA_VERSION = 3


class SessionFormatError(ValueError):
    """A save is malformed, incompatible, or inconsistent with session rules."""


class SessionIOError(OSError):
    """A session file could not be read or atomically written."""


def _plain(value):
    if isinstance(value, dict):
        return {key: _plain(item) for key, item in value.items()}
    if isinstance(value, (tuple, list)):
        return [_plain(item) for item in value]
    return value


def _document(session: PracticeSession) -> dict:
    # Explicit allowlist: never serialize arbitrary session attributes or simulator state.
    return _plain({
        "schema_version": SCHEMA_VERSION,
        "config": {
            "target": session.target,
            "starting_target": session.starting_target,
            "auto_advance": session.auto_advance,
            "policy": session.policy.value,
            "graph": asdict(session.graph),
            "parameters": asdict(session.parameters),
            "threshold": session.threshold,
            "question_budget": session.question_budget,
            "bank": [asdict(question) for question in session.bank.questions],
        },
        "state": {
            "required_order": session.required_order,
            "required_concepts": sorted(session.required_concepts),
            "mastery": session.mastery,
            "diagnostic_index": session.diagnostic_index,
            "presented_question_ids": session.presented_question_ids,
            "answered_question_ids": session.answered_question_ids,
            "answer_history": [asdict(answer) for answer in session.answer_history],
            "pending": asdict(session.pending) if session.pending is not None else None,
            "status": session.status.value,
            "stopping_reason": session.stopping_reason,
            "exhausted_concept": session.exhausted_concept,
        },
    })


def _object(value, keys, path):
    if type(value) is not dict or set(value) != set(keys):
        raise SessionFormatError(f"{path}: expected object with fields {', '.join(keys)}")
    return value


def _strings(value, path):
    if type(value) is not list or any(type(item) is not str for item in value):
        raise SessionFormatError(f"{path}: expected array of strings")
    return value


def _match(actual, expected, path):
    """Compare replayed values recursively, without Python's True == 1 coercion."""
    if type(expected) is dict:
        _object(actual, expected.keys(), path)
        for key, value in expected.items():
            _match(actual[key], value, f"{path}.{key}")
    elif type(expected) is list:
        if type(actual) is not list or len(actual) != len(expected):
            raise SessionFormatError(f"{path}: inconsistent array length or type")
        for index, (item, value) in enumerate(zip(actual, expected)):
            _match(item, value, f"{path}[{index}]")
    else:
        if type(expected) is float:
            valid_type = type(actual) in (int, float)
            valid_type = valid_type and isfinite(actual)
        else:
            valid_type = type(actual) is type(expected)
        if not valid_type or actual != expected:
            raise SessionFormatError(f"{path}: value disagrees with session rules")


def _restore(document) -> PracticeSession:
    """Rebuild an isolated session from observable answers and verify all state."""
    try:
        _object(document, ("schema_version", "config", "state"), "save")
        version = document["schema_version"]
        if type(version) is not int or version not in (1, 2, SCHEMA_VERSION):
            raise SessionFormatError(f"unsupported schema_version: {version!r}")
        if version == 1:
            document = _migrate_v1(document)
        if version in (1, 2):
            document = _migrate_v2(document)
        config = _object(document["config"], (
            "target", "starting_target", "auto_advance", "policy", "graph", "parameters", "threshold", "question_budget", "bank",
        ), "config")
        graph_data = _object(config["graph"], ("concepts", "edges"), "config.graph")
        concepts = _strings(graph_data["concepts"], "config.graph.concepts")
        if type(graph_data["edges"]) is not list:
            raise SessionFormatError("config.graph.edges: expected array")
        edges = tuple(tuple(_strings(edge, "config.graph.edges[]")) for edge in graph_data["edges"])
        graph = PrerequisiteGraph(tuple(concepts), edges)
        parameters = _object(config["parameters"], (
            "initial_mastery", "guess", "slip", "learning",
        ), "config.parameters")
        if type(config["bank"]) is not list:
            raise SessionFormatError("config.bank: expected array")
        bank = QuestionBank(tuple(
            Question(**_object(question, (
                "identifier", "concept", "prompt", "choices", "correct_index",
                "explanation", "review_status", "reviewed_by",
            ), "config.bank[]"))
            for question in config["bank"]
        ))
        session = start_session(
            config["starting_target"], bank, Policy(config["policy"]), graph,
            BKTParameters(**parameters), config["threshold"], config["question_budget"],
            config["auto_advance"],
        )
        state = _object(document["state"], _document(session)["state"].keys(), "state")
        if type(state["answer_history"]) is not list or len(state["answer_history"]) > session.question_budget:
            raise SessionFormatError("state.answer_history: expected array within question budget")
        for index, answer in enumerate(state["answer_history"]):
            answer = _object(answer, (
                "question_id", "phase", "concept", "correct", "prior",
                "observation_posterior", "updated_mastery",
            ), f"state.answer_history[{index}]")
            selection = session.next_question()
            if selection is None or answer["question_id"] != selection.question.identifier:
                raise SessionFormatError(f"state.answer_history[{index}]: unexpected question")
            record = session.submit_answer(selection.question.identifier, answer["correct"])
            _match(answer, _plain(asdict(record)), f"state.answer_history[{index}]")

        status = SessionStatus(state["status"])
        if state["pending"] is not None:
            session.next_question()
        if status is SessionStatus.PAUSED:
            session.pause()
        elif status is not SessionStatus.ACTIVE and session.status is SessionStatus.ACTIVE:
            # Exhaustion is observed by next_question(), not by submitting an answer.
            session.next_question()
        _match(document, _document(session), "save")
        return session
    except SessionFormatError:
        raise
    except (TypeError, ValueError, KeyError, OverflowError) as exc:
        raise SessionFormatError(f"invalid session save: {exc}") from exc


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise SessionFormatError(f"duplicate JSON field: {key}")
        result[key] = value
    return result


def _migrate_v1(document):
    """Old metadata stays metadata; never invent choices, answers, or review claims."""
    document = deepcopy(document)
    def extend(question):
        _object(question, ("identifier", "concept", "prompt"), "version 1 question")
        question.update(choices=[], correct_index=None, explanation="", review_status="metadata", reviewed_by="")
    for question in document["config"]["bank"]:
        extend(question)
    pending = document["state"]["pending"]
    if pending is not None:
        extend(pending["question"])
    document["schema_version"] = 2
    return document


def _migrate_v2(document):
    """Legacy saves keep their selected goal and original stopping behavior."""
    document = deepcopy(document)
    document["config"]["starting_target"] = document["config"]["target"]
    document["config"]["auto_advance"] = False
    document["schema_version"] = SCHEMA_VERSION
    return document


def _finite_float(value):
    result = float(value)
    if not isfinite(result):
        raise SessionFormatError("non-finite numbers are not permitted")
    return result


def _reject_constant(value):
    raise SessionFormatError(f"non-finite number is not permitted: {value}")


def dumps_session(session: PracticeSession) -> str:
    """Serialize validated tutor state for a JSON download."""
    if not isinstance(session, PracticeSession):
        raise TypeError("session must be a PracticeSession")
    try:
        document = _document(session)
        _restore(document)
        return json.dumps(document, ensure_ascii=True, indent=2, allow_nan=False) + "\n"
    except (TypeError, ValueError, AttributeError, OverflowError) as exc:
        raise SessionFormatError(f"cannot save invalid session: {exc}") from exc


def loads_session(contents: str) -> PracticeSession:
    """Validate JSON text, explicitly migrating version 1 metadata saves."""
    try:
        document = json.loads(
            contents, object_pairs_hook=_unique_object,
            parse_float=_finite_float, parse_constant=_reject_constant,
        )
        return _restore(document)
    except (ValueError, RecursionError) as exc:
        raise SessionFormatError(str(exc)) from exc


def save_session(session: PracticeSession, path: str | os.PathLike) -> None:
    """Validate, then atomically replace path with a UTF-8 tutor session save.

    Parent directories must already exist. A failed write leaves an existing
    destination intact. Raises SessionFormatError or SessionIOError.
    """
    encoded = dumps_session(session)
    destination = Path(path)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=destination.parent,
            prefix=f".{destination.name}.", suffix=".tmp", delete=False,
        ) as handle:
            temporary = Path(handle.name)
            handle.write(encoded)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, destination)
    except OSError as exc:
        raise SessionIOError(f"cannot save session to {destination}: {exc}") from exc
    finally:
        if temporary is not None:
            try:
                temporary.unlink(missing_ok=True)
            except OSError:
                pass  # Cleanup must not obscure the original filesystem failure.


def load_session(path: str | os.PathLike) -> PracticeSession:
    """Load a validated session without advancing it or resuming a pause."""
    source = Path(path)
    try:
        contents = source.read_text(encoding="utf-8")
    except UnicodeError as exc:
        raise SessionFormatError(f"{source}: save must be valid UTF-8") from exc
    except OSError as exc:
        raise SessionIOError(f"cannot load session from {source}: {exc}") from exc
    try:
        return loads_session(contents)
    except (ValueError, RecursionError) as exc:
        raise SessionFormatError(f"{source}: {exc}") from exc
