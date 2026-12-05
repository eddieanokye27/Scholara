"""Local Streamlit interface. Core modules never import this module."""

import base64
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

from scholara.content import LECTURE_FILENAME, load_question_bank
from scholara.graph import CONCEPT_IDS
from scholara.persistence import SessionFormatError, SessionIOError, dumps_session, load_session, loads_session, save_session
from scholara.practice import PracticeController
from scholara.session import SessionStatus, start_session


PROJECT_ROOT = Path(__file__).resolve().parents[2]
BANK_PATH = PROJECT_ROOT / "data" / "question_bank.json"
SAVE_PATH = PROJECT_ROOT / "sessions" / "session.json"
LECTURE_PATH = PROJECT_ROOT / LECTURE_FILENAME


def label(concept):
    return concept.replace("_", " ").capitalize()


def _install(session, *, restored=False):
    if restored and session.status is SessionStatus.ACTIVE:
        session.pause()
    st.session_state.practice = PracticeController(session, restored=restored)
    st.session_state.generation = st.session_state.get("generation", 0) + 1


def _lecture():
    with st.expander("Lecture slides"):
        if not LECTURE_PATH.is_file():
            st.warning("The prepared lecture PDF is missing from the project directory.")
            return
        data = LECTURE_PATH.read_bytes()
        st.download_button("Download lecture PDF", data, file_name=LECTURE_FILENAME, mime="application/pdf")
        if st.checkbox("Show slides", key="show_slides"):
            encoded = base64.b64encode(data).decode("ascii")
            # Only trusted bytes from the fixed prepared lecture enter this iframe.
            components.html(
                f'<iframe title="Prepared lecture slides" src="data:application/pdf;base64,{encoded}" '
                'style="width:100%;height:650px;border:0"></iframe>', height=670,
            )
            st.caption("If your browser cannot display the slides here, download the PDF above.")


def _storage(controller):
    st.subheader("Saved progress")
    st.caption("Save uses one local slot, replacing its previous save. Download keeps a separate copy.")
    if st.button("Save session", disabled=controller is None):
        try:
            SAVE_PATH.parent.mkdir(parents=True, exist_ok=True)
            save_session(controller.session, SAVE_PATH)
            st.success("Session saved locally.")
        except (SessionFormatError, OSError) as exc:
            st.error(f"Could not save: {exc}")
    if controller is not None:
        try:
            st.download_button("Download session JSON", dumps_session(controller.session),
                               file_name="scholara-session.json", mime="application/json")
        except SessionFormatError as exc:
            st.error(f"Could not prepare download: {exc}")
    replace = st.checkbox("Replace current progress when loading", value=False) if controller else True
    if st.button("Load saved session", disabled=not SAVE_PATH.exists() or not replace):
        try:
            _install(load_session(SAVE_PATH), restored=True)
            st.rerun()
        except (SessionFormatError, SessionIOError) as exc:
            st.error(f"Could not load: {exc}")
    upload = st.file_uploader("Restore a session JSON copy", type=["json"])
    if st.button("Load uploaded session", disabled=upload is None or not replace):
        try:
            _install(loads_session(upload.getvalue().decode("utf-8")), restored=True)
            st.rerun()
        except (SessionFormatError, UnicodeError) as exc:
            st.error(f"Could not load: {exc}")


def _reason(selection):
    explanation = selection.explanation
    concept = label(selection.question.concept)
    if explanation.phase == "diagnostic":
        text = f"An initial diagnostic checks each required concept in prerequisite order. Next: {concept}."
    elif explanation.rule == "fixed_order":
        text = f"{concept} is the first concept below the threshold in prerequisite order."
    elif explanation.rule == "weakest_first":
        text = f"{concept} has the lowest estimated mastery among required concepts below the threshold."
    else:
        text = f"{concept} has the lowest estimated mastery among eligible concepts below the threshold."
    st.info(text)
    st.caption(f"Estimated mastery before this question: {explanation.estimated_mastery:.0%}.")
    if explanation.prerequisite_estimates:
        st.caption("Direct prerequisite estimates: " + "; ".join(
            f"{label(parent)} {estimate:.0%}" for parent, estimate in explanation.prerequisite_estimates
        ))


def _status(session):
    if session.status is SessionStatus.COMPLETED:
        st.success("Practice complete: every required mastery estimate reached the threshold. This does not verify understanding.")
    elif session.status is SessionStatus.QUESTION_EXHAUSTED:
        st.warning(f"Practice stopped: no unused questions remain for {label(session.exhausted_concept)}. The mastery goal was not reached.")
    elif session.status is SessionStatus.BUDGET_EXHAUSTED:
        st.warning(f"Practice stopped at the {session.question_budget}-question limit. The mastery goal was not reached.")
    elif session.status is SessionStatus.NO_ELIGIBLE_CONCEPT:
        st.warning("Practice stopped because no concept is eligible. The mastery goal was not reached.")
    elif session.status is SessionStatus.PAUSED:
        st.info("Practice is paused. Select Resume practice when ready.")


def _practice(controller):
    session = controller.session
    if any(q.review_status == "synthetic" for q in session.bank.questions):
        st.warning("SYNTHETIC TEST FIXTURE — not reviewed study material or experiment results.")
    if not controller.playable:
        st.warning("This session contains metadata or unreviewed content and cannot be answered here. Version 1 saves have no multiple-choice answer keys; no answers were invented during migration.")
        return
    # Stable pending selection; no new selection while feedback is being shown.
    selection = controller.current()
    st.subheader(f"Practice: {label(session.target)}")
    st.caption(f"Answered {session.question_count} of at most {session.question_budget} questions · Goal {session.threshold:.0%}")
    if session.status is SessionStatus.ACTIVE:
        if st.button("Pause practice"):
            session.pause()
            st.rerun()
    elif session.status is SessionStatus.PAUSED:
        if st.button("Resume practice"):
            session.resume()
            st.rerun()
    _status(session)
    with st.expander("Estimated mastery", expanded=True):
        st.caption("These estimates reflect answers and model assumptions; they are not verified understanding.")
        for concept in session.required_order:
            estimate = session.mastery[concept]
            st.progress(estimate, text=f"{label(concept)}: {estimate:.1%}")
    if controller.feedback is not None:
        record = controller.feedback
        question = next(q for q in session.bank.questions if q.identifier == record.question_id)
        st.subheader("Answer feedback")
        st.write(question.prompt)
        (st.success if record.correct else st.error)("Correct." if record.correct else "Incorrect.")
        st.write(f"Correct answer: {question.choices[question.correct_index]}")
        st.write(question.explanation)
        st.caption(f"Updated mastery estimate: {record.updated_mastery:.1%}")
        if st.button("Continue", disabled=session.status is SessionStatus.PAUSED):
            controller.continue_practice()
            st.rerun()
    elif selection is not None:
        _reason(selection)
        question = selection.question
        st.subheader(label(question.concept))
        st.write(question.prompt)
        key = f"answer-{st.session_state.get('generation', 0)}-{question.identifier}"
        with st.form(f"form-{key}"):
            choice = st.radio("Choose an answer", range(len(question.choices)),
                              format_func=lambda index: question.choices[index], index=None, key=key)
            submitted = st.form_submit_button("Submit answer")
        if submitted:
            try:
                controller.submit(question.identifier, choice)
                st.rerun()
            except ValueError as exc:
                st.warning(str(exc))


def main():
    st.set_page_config(page_title="Scholara", page_icon="📘", layout="wide")
    st.title("Scholara")
    st.write("Practise probability with explanations for each next step.")
    st.caption("University research prototype · Bayesian knowledge tracing")
    st.warning("The prerequisite graph is provisional and has not yet been reviewed against the lecture.")
    _lecture()
    controller = st.session_state.get("practice")
    bank = None
    try:
        bank = load_question_bank(BANK_PATH)
    except (OSError, ValueError, TypeError) as exc:
        st.error(f"The question bank could not be loaded: {exc}")
    ready = bank is not None and bool(bank.questions) and all(q.review_status == "reviewed" for q in bank.questions)
    if not ready:
        st.info("Reviewed questions are not available yet. Practice needs 32 manually reviewed multiple-choice questions: four for each of the eight concepts, with answer keys and explanations. The learner demonstration is awaiting this content.")
    with st.sidebar:
        st.header("Practice setup")
        target = st.selectbox("Target concept", CONCEPT_IDS, format_func=label)
        replace = st.checkbox("Replace current session") if controller else True
        if st.button("Start practice", disabled=not ready or not replace, type="primary"):
            _install(start_session(target, bank))
            st.rerun()
        st.caption("Practice follows the prerequisite-aware policy. Each required concept receives one diagnostic question first.")
        _storage(controller)
    if controller is not None:
        _practice(controller)


if __name__ == "__main__":
    main()
