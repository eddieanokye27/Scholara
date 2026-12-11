from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import scholara.ui as ui
from scholara.graph import PrerequisiteGraph
from scholara.persistence import load_session, save_session
from scholara.practice import PracticeController
from scholara.questions import Question, QuestionBank
from scholara.session import SessionStatus, start_session


APP = Path(__file__).resolve().parents[1] / "streamlit_app.py"


def fixture_session(count=4, budget=100):
    # Structural fixtures only: no educational question generation or human-review claims.
    bank = QuestionBank(tuple(
        Question(f"synthetic-ui-{i}", "events", "Synthetic UI fixture; not study material.",
                 ("Placeholder A", "Placeholder B"), 0, "Synthetic test explanation.", "synthetic")
        for i in range(count)
    ))
    return start_session("events", bank,
                         graph=PrerequisiteGraph(concepts=("events",), edges=()), question_budget=budget)


def click(app, name):
    next(button for button in app.button if button.label == name).click().run()
    assert not app.exception
    return app


def new_app(session=None):
    app = AppTest.from_file(str(APP))
    if session is not None:
        app.session_state["practice"] = PracticeController(session)
    app.run()
    assert not app.exception
    return app


def submit(app, choice=0):
    app.radio[0].set_value(choice)
    return click(app, "Submit answer")


def test_empty_state_without_reviewed_content(monkeypatch):
    monkeypatch.setattr(ui, "load_question_bank", lambda path: QuestionBank(()))
    app = new_app()
    assert any("32 manually reviewed" in item.value for item in app.info)
    assert next(b for b in app.button if b.label == "Start practice").disabled
    assert any("Frozen prerequisite model" in item.value for item in app.caption)
    assert not app.radio


def test_actual_reviewed_bank_enables_practice():
    app = new_app()
    assert not next(b for b in app.button if b.label == "Start practice").disabled
    assert not any("32 manually reviewed" in item.value for item in app.info)
    click(app, "Start practice")
    session = app.session_state["practice"].session
    assert session.pending.question.identifier == "events-01"
    assert app.radio
    assert not any("SYNTHETIC" in item.value for item in app.warning)
    assert any("Frozen prerequisite model" in item.value for item in app.caption)


def test_feedback_reruns_and_duplicate_submission_guard():
    session = fixture_session()
    app = new_app(session)
    pending = session.pending
    app.run()
    assert session.next_question() is pending
    assert len(session.presented_question_ids) == 1
    assert any("SYNTHETIC" in item.value for item in app.warning)
    click(app, "Submit answer")  # No answer selected.
    assert session.question_count == 0
    submit(app, 1)
    assert session.question_count == 1
    assert session.answer_history[0].correct is False
    assert any("Incorrect" in item.value for item in app.error)
    assert any("Synthetic test explanation" in item.value for item in app.markdown)
    assert not app.radio  # Cannot submit again while feedback is visible.
    app.run()
    assert session.pending is None
    assert len(session.presented_question_ids) == 1
    assert session.question_count == 1
    controller = app.session_state["practice"]
    with pytest.raises(ValueError, match="feedback"):
        controller.submit(pending.question.identifier, 0)
    click(app, "Continue")
    assert session.pending.question.identifier != pending.question.identifier
    with pytest.raises(ValueError, match="pending"):
        controller.submit(pending.question.identifier, 0)
    assert len(session.presented_question_ids) == 2


def test_completed_app_smoke():
    session = fixture_session(count=3, budget=3)
    app = new_app(session)
    for number in range(3):
        submit(app)
        assert session.question_count == number + 1
        assert any(item.value == "Correct." for item in app.success)
        if number < 2:
            click(app, "Continue")
    assert session.status is SessionStatus.COMPLETED
    assert any("Practice complete" in item.value for item in app.success)
    click(app, "Continue")
    assert not app.radio
    assert session.question_count == 3


def test_paused_saved_restored_app_smoke(tmp_path, monkeypatch):
    monkeypatch.setattr(ui, "SAVE_PATH", tmp_path / "session.json")
    session = fixture_session()
    app = new_app(session)
    submit(app)
    click(app, "Continue")
    pending = session.pending
    click(app, "Pause practice")
    click(app, "Save session")
    assert load_session(ui.SAVE_PATH).pending == pending
    # New browser session loads from the local slot, not an injected controller.
    restored_app = new_app()
    click(restored_app, "Load saved session")
    restored = restored_app.session_state["practice"].session
    assert restored.status is SessionStatus.PAUSED
    assert restored.pending == pending
    assert restored.question_count == 1
    assert not restored_app.radio
    click(restored_app, "Resume practice")
    assert restored.pending == pending
    submit(restored_app)
    assert restored.question_count == 2


def test_active_save_load_requires_explicit_resume_and_restores_feedback(tmp_path, monkeypatch):
    monkeypatch.setattr(ui, "SAVE_PATH", tmp_path / "active.json")
    session = fixture_session()
    app = new_app(session)
    submit(app, 1)
    click(app, "Save session")
    assert load_session(ui.SAVE_PATH).status is SessionStatus.ACTIVE
    restored_app = new_app()
    click(restored_app, "Load saved session")
    restored = restored_app.session_state["practice"].session
    assert restored.status is SessionStatus.PAUSED
    assert any("Incorrect" in item.value for item in restored_app.error)
    assert next(b for b in restored_app.button if b.label == "Continue").disabled
    click(restored_app, "Resume practice")
    assert not restored_app.radio  # Feedback must still be acknowledged.
    click(restored_app, "Continue")
    assert restored_app.radio
    assert restored.question_count == 1


@pytest.mark.parametrize("count,budget,status,message", [
    (1, 100, SessionStatus.QUESTION_EXHAUSTED, "no unused questions"),
    (4, 1, SessionStatus.BUDGET_EXHAUSTED, "question limit"),
])
def test_app_stopping_states(count, budget, status, message):
    session = fixture_session(count, budget)
    app = new_app(session)
    submit(app, 1)
    click(app, "Continue")
    assert session.status is status
    assert not app.radio
    assert any(message in item.value for item in app.warning)
    assert not any("Practice complete" in item.value for item in app.success)


def test_failed_load_does_not_replace_current_session(tmp_path, monkeypatch):
    monkeypatch.setattr(ui, "SAVE_PATH", tmp_path / "bad.json")
    ui.SAVE_PATH.write_text("{")
    session = fixture_session()
    app = new_app(session)
    next(c for c in app.checkbox if c.label == "Replace current progress when loading").check().run()
    click(app, "Load saved session")
    assert app.session_state["practice"].session is session
    assert any("Could not load" in item.value for item in app.error)
    assert session.question_count == 0


def test_metadata_session_cannot_be_graded_in_ui(tmp_path, monkeypatch):
    monkeypatch.setattr(ui, "SAVE_PATH", tmp_path / "metadata.json")
    session = start_session("events", QuestionBank((Question("old", "events", "Legacy metadata"),)))
    save_session(session, ui.SAVE_PATH)
    app = new_app()
    click(app, "Load saved session")
    assert not app.radio
    assert any("no multiple-choice answer keys" in item.value for item in app.warning)


def test_start_action_uses_selected_target_without_claiming_fixture_review(monkeypatch):
    from unittest.mock import Mock
    # Mock readiness declarations only; the returned session remains labeled synthetic.
    bank = Mock(questions=[Mock(review_status="reviewed")])
    monkeypatch.setattr(ui, "load_question_bank", lambda path: bank)
    created = fixture_session()
    factory = Mock(return_value=created)
    monkeypatch.setattr(ui, "start_session", factory)
    app = new_app()
    app.sidebar.selectbox[0].select("bayes_theorem").run()
    click(app, "Start practice")
    factory.assert_called_once_with("bayes_theorem", bank, auto_advance=True)
    assert app.session_state["practice"].session is created
    assert any("SYNTHETIC" in item.value for item in app.warning)
    app.sidebar.selectbox[0].select("events").run()
    assert app.session_state["practice"].session is created
    assert len(created.presented_question_ids) == 1


def test_fixed_lecture_viewer_renders_component_and_missing_file_state(tmp_path, monkeypatch):
    app = new_app()
    next(c for c in app.checkbox if c.label == "Show slides").check().run()
    assert not app.exception
    assert app.get("iframe")
    monkeypatch.setattr(ui, "LECTURE_PATH", tmp_path / "missing.pdf")
    app = new_app()
    assert any("lecture PDF is missing" in item.value for item in app.warning)


def test_reviewed_practice_moves_to_child_without_new_goal():
    app = new_app()
    click(app, "Start practice")
    session = app.session_state["practice"].session
    assert session.auto_advance
    for index in range(3):
        submit(app, session.pending.question.correct_index)
        if index < 2:
            click(app, "Continue")
    assert session.target == "joint_probability"
    assert session.status is SessionStatus.ACTIVE
    assert any("selected Joint probability" in item.value for item in app.info)
    click(app, "Continue")
    assert session.pending.question.concept == "joint_probability"
    assert session.pending.explanation.phase == "diagnostic"
