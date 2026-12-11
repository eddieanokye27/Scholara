"""Local Streamlit interface. Core modules never import this module."""

import base64
from pathlib import Path

import streamlit as st
from scholara.dashboard import ASSETS, goal_diagram, progress_panel

from scholara.content import LECTURE_FILENAME, load_question_bank
from scholara.graph import CONCEPT_IDS, FROZEN_EDGES, GRAPH_VERSION, PrerequisiteGraph
from scholara.visualizations import topic_map, update_walkthrough, history, completion_guidance, title as label
from scholara.persistence import SessionFormatError, SessionIOError, dumps_session, load_session, loads_session, save_session
from scholara.practice import PracticeController
from scholara.session import SessionStatus, start_session


PROJECT_ROOT = Path(__file__).resolve().parents[2]
BANK_PATH = PROJECT_ROOT / "data" / "question_bank.json"
SAVE_PATH = PROJECT_ROOT / "sessions" / "session.json"
LECTURE_PATH = PROJECT_ROOT / LECTURE_FILENAME


def _go(page):
    st.session_state.view = page
    st.rerun()


def _install(session, *, restored=False):
    if session.bank.questions and all(q.review_status == "reviewed" for q in session.bank.questions):
        session.enable_auto_advance()
    if restored and session.status is SessionStatus.ACTIVE:
        session.pause()
    st.session_state.view = "Practice"
    st.session_state.practice = PracticeController(session, restored=restored)
    st.session_state.generation = st.session_state.get("generation", 0) + 1


def _lecture():
    with st.expander("Lecture slides", icon=":material/menu_book:"):
        if not LECTURE_PATH.is_file():
            st.warning("The prepared lecture PDF is missing from the project directory.")
            return
        data = LECTURE_PATH.read_bytes()
        st.download_button("Download lecture PDF", data, file_name=LECTURE_FILENAME, mime="application/pdf")
        if st.checkbox("Show slides", key="show_slides"):
            encoded = base64.b64encode(data).decode("ascii")
            # Only trusted bytes from the fixed prepared lecture enter this iframe.
            st.iframe(
                f'<iframe title="Prepared lecture slides" src="data:application/pdf;base64,{encoded}" '
                'style="width:100%;height:650px;border:0"></iframe>', height=670, alt="Prepared Bayesian networks lecture slides",
            )
            st.caption("If your browser cannot display the slides here, download the PDF above.")


def _storage(controller):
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
    if not SAVE_PATH.exists():
        st.caption("No session in the local save slot.")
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


def _reason_text(explanation):
    if explanation.phase == "diagnostic":
        return "Diagnostics check each required concept once in prerequisite order, even when a prerequisite estimate is below threshold."
    if explanation.rule == "fixed_order":
        return "This is the first below-threshold concept in prerequisite order."
    if explanation.rule == "weakest_first":
        return "This concept has the lowest estimate among all required concepts below threshold."
    return "This concept has the lowest estimate among eligible topics. Its direct prerequisites meet the threshold."


def _reason(selection):
    explanation = selection.explanation
    st.write(_reason_text(explanation))
    st.caption(f"Estimate at selection · {explanation.estimated_mastery:.1%}")
    for parent, estimate in explanation.prerequisite_estimates:
        st.caption(f"{label(parent)} · {estimate:.1%}")


def _status(session):
    if session.status is SessionStatus.COMPLETED:
        st.success("Practice complete: every required mastery estimate reached the threshold. This does not verify understanding.")
        completion_guidance(session)
    elif session.status is SessionStatus.QUESTION_EXHAUSTED:
        st.warning(f"Practice stopped: no unused questions remain for {label(session.exhausted_concept)}. The mastery goal was not reached.")
    elif session.status is SessionStatus.BUDGET_EXHAUSTED:
        st.warning(f"Practice stopped at the {session.question_budget}-question limit. The mastery goal was not reached.")
    elif session.status is SessionStatus.NO_ELIGIBLE_CONCEPT:
        st.warning("Practice stopped because no concept is eligible. The mastery goal was not reached.")
    elif session.status is SessionStatus.PAUSED:
        st.info("Practice is paused. Select Resume practice when ready.")


def _session_context(session):
    phase = "Practice" if session.diagnostics_complete else "Diagnostics"
    st.caption(f"{phase} · {session.diagnostic_index}/{len(session.required_order)} diagnostics answered · "
               f"{session.question_budget - session.question_count} answers remaining")


def _practice(controller):
    session = controller.session
    st.title("Practice")
    if session.auto_advance:
        st.caption(f"Current topic · {label(session.target)} · Advances automatically at {session.threshold:.0%} estimated mastery")
    else:
        st.caption(f"Goal · {label(session.target)}")
    if not controller.playable:
        st.warning("This save contains metadata or unreviewed content. Version 1 saves have no multiple-choice answer keys. You can still inspect or export the saved progress.")
        return
    selection = controller.current()
    _status(session)
    main, rail = st.columns([2.2, 1], gap="medium")
    with main:
        if controller.feedback is not None:
            record = controller.feedback
            question = next(q for q in session.bank.questions if q.identifier == record.question_id)
            with st.container(border=True, key="feedback_card"):
                st.badge(label(record.concept), icon=":material/school:", color="primary")
                st.subheader(question.prompt)
                (st.success if record.correct else st.error)("Correct." if record.correct else "Incorrect.")
                st.markdown(f"**Correct answer**　{question.choices[question.correct_index]}")
                st.write(question.explanation)
                st.metric("Updated mastery estimate", f"{record.updated_mastery:.1%}")
                if controller.advanced_to:
                    st.info(f"Scholara selected {label(controller.advanced_to)} as your next topic using the prerequisite map.")
                if st.button("Continue", type="primary", key="feedback_continue",
                             icon=":material/arrow_forward:", disabled=session.status is SessionStatus.PAUSED):
                    controller.continue_practice()
                    st.rerun()
            with st.container(border=True):
                update_walkthrough(session, record, key="feedback-update")
        elif selection is not None:
            question = selection.question
            with st.container(border=True, key="question_card"):
                st.badge(f"{selection.explanation.phase.capitalize()} · Question {session.question_count + 1}",
                         color="primary", icon=":material/edit_note:")
                st.subheader(label(question.concept))
                st.header(question.prompt, anchor=False)
                key = f"answer-{st.session_state.get('generation', 0)}-{question.identifier}"
                with st.form(f"form-{key}", border=False):
                    choice = st.radio("Choose an answer", range(len(question.choices)),
                                      format_func=lambda index: question.choices[index], index=None, key=key, width="stretch")
                    submitted = st.form_submit_button("Submit answer", key="submit_answer",
                                                      type="primary", icon=":material/check:")
                if submitted:
                    try:
                        controller.submit(question.identifier, choice)
                        st.rerun()
                    except ValueError as exc:
                        st.warning(str(exc))
        else:
            with st.container(border=True):
                st.subheader("Paused session" if session.status is SessionStatus.PAUSED else "Session summary")
                if session.pending:
                    st.write(f"Your {label(session.pending.question.concept)} question is saved for when you resume.")
                st.metric("Questions answered", session.question_count)
                if st.button("View progress", icon=":material/insights:"):
                    _go("Overview")
    with rail:
        with st.container(border=True):
            st.subheader("Session progress", icon=":material/flag:")
            met = sum(v >= session.threshold for v in session.mastery.values())
            st.progress(met / len(session.required_order), text=f"Concepts at threshold · {met}/{len(session.required_order)}")
            _session_context(session)
            if session.status is SessionStatus.ACTIVE and st.button("Pause practice", icon=":material/pause:"):
                session.pause()
                st.rerun()
            if session.status is SessionStatus.PAUSED and st.button("Resume practice", icon=":material/play_arrow:"):
                session.resume()
                st.rerun()
        if selection:
            with st.container(border=True):
                st.subheader("Why this question?", icon=":material/route:")
                _reason(selection)


def _dashboard(controller, graph, target, bank, ready):
    session = controller.session if controller else None
    st.title("Study overview")
    st.caption("Bayesian networks　/　Lecture 09")
    if session:
        _status(session)
    next_step, goal = st.columns([1.12, 1], gap="medium")
    with goal, st.container(border=True, key="goal_card", height="stretch"):
        st.badge("Practice goal", icon=":material/flag:", color="primary")
        st.header(label(target), anchor=False)
        count = len(graph.required_concepts(target)) - 1
        st.caption(f"{count} prerequisite{'s' if count != 1 else ''} · {len(graph.concepts)} concepts in the lecture map")
        st.image(goal_diagram(graph, target), width="stretch",
                 alt=f"Lecture map with {label(target)} circled and its {count} prerequisites highlighted.")
        st.caption("The ring marks your goal. Lime nodes are in scope.")
        if st.button("Explore concept map", type="tertiary", icon=":material/account_tree:"):
            _go("Concept map")
    with next_step, st.container(border=True, key="next_card", height="stretch"):
        active = session and session.status in (SessionStatus.PAUSED, SessionStatus.ACTIVE)
        if not session:
            st.badge("First diagnostic", color="gray", icon=":material/route:")
            st.header(f"Begin with {label(graph.required_order(target)[0])}", anchor=False)
            st.write("Answer one diagnostic per required concept. Scholara uses your responses to choose what to practise next.")
            diagnostics = len(graph.required_order(target))
            st.caption(f"{diagnostics} diagnostic question{'s' if diagnostics != 1 else ''} in this goal")
            if st.button("Start practice", key="primary_action", type="primary", disabled=not ready,
                         icon=":material/arrow_forward:", icon_position="right"):
                _install(start_session(target, bank, auto_advance=True))
                st.rerun()
        else:
            if active and controller.feedback:
                heading, description = label(controller.feedback.concept), "Review your last answer and its Bayesian update before continuing."
            elif active and session.pending:
                heading = label(session.pending.question.concept)
                description = _reason_text(session.pending.explanation)
            elif active:
                heading, description = "Return to practice", "Open practice to see the next question selected for this goal."
            else:
                heading, description = label(session.target), "Inspect feedback and the stopping reason for this session."
            st.badge(session.status.value.replace("_", " ").capitalize(), color="gray", icon=":material/route:")
            st.header(heading, anchor=False)
            st.write(description)
            if st.button("Continue practice" if active else "Review session", key="primary_action",
                         type="primary", icon=":material/arrow_forward:", icon_position="right"):
                _go("Practice")
            _session_context(session)
    progress_panel(graph, target, session)
    if session:
        with st.container(border=True):
            history(session, key=f"session-history-{st.session_state.get('generation', 0)}")


def main():
    st.set_page_config(page_title="Scholara · Adaptive practice", page_icon=":material/school:", layout="wide")
    st.html(ASSETS / "dashboard.css")
    controller = st.session_state.get("practice")
    view = st.session_state.get("view", "Practice" if controller else "Overview")
    bank = None
    try:
        bank = load_question_bank(BANK_PATH)
    except (OSError, ValueError, TypeError) as exc:
        st.error(f"The question bank could not be loaded: {exc}")
    ready = bank is not None and bool(bank.questions) and all(q.review_status == "reviewed" for q in bank.questions)
    if not ready:
        st.info("New practice requires 32 manually reviewed questions with choices, keys, and explanations. The reviewed bank is unavailable.")
    with st.sidebar:
        st.image(str(ASSETS / "wordmark.svg"), width=165, alt="Scholara")
        st.caption("Adaptive practice")
        with st.container(key="nav_area", gap=None):
            for page, icon in (("Overview", "dashboard"), ("Practice", "edit_note"), ("Concept map", "account_tree")):
                with st.container(key="nav_active" if view == page else f"nav_{icon}"):
                    if st.button(page, key=f"open_{icon}", type="secondary" if view == page else "tertiary",
                                 icon=f":material/{icon}:", width="stretch"):
                        _go(page)
        st.divider()
        st.subheader("Practice goal")
        if controller:
            st.write(label(controller.session.target))
            if controller.session.auto_advance:
                st.caption("Scholara moves to an eligible next topic when this one reaches the mastery threshold.")
            with st.expander("Start a new goal"):
                target = st.selectbox("Target concept", CONCEPT_IDS, format_func=label)
                st.caption("A new goal starts fresh. Save your current session to keep it.")
                replace = st.checkbox("Replace current session")
                if st.button("Start practice", disabled=not ready or not replace):
                    _install(start_session(target, bank, auto_advance=True))
                    st.rerun()
        else:
            target = st.selectbox("Target concept", CONCEPT_IDS, format_func=label)
            st.caption("Your goal includes the selected concept and its prerequisites.")
        st.divider()
        _lecture()
        with st.expander("Saved progress", icon=":material/bookmark:"):
            _storage(controller)
    graph = controller.session.graph if controller else PrerequisiteGraph()
    target = controller.session.target if controller else target
    if controller and any(q.review_status == "synthetic" for q in controller.session.bank.questions):
        st.warning("SYNTHETIC TEST FIXTURE — placeholder content for testing.")
    if view == "Concept map":
        st.title("Concept map")
        topic_map(graph, target, controller.session if controller else None,
                  key=f"topic-map-{st.session_state.get('generation', 0)}")
    elif view == "Practice" and controller:
        _practice(controller)
    elif view == "Practice":
        st.title("Practice")
        with st.container(border=True, key="question_card"):
            st.badge("Session setup", color="primary", icon=":material/flag:")
            st.header(label(target), anchor=False)
            st.write(f"Your first diagnostic covers **{label(graph.required_order(target)[0])}**. "
                     "After diagnostics, the tutor chooses practice questions using your estimates.")
            if st.button("Start practice", key="primary_action", type="primary", disabled=not ready,
                         icon=":material/arrow_forward:", icon_position="right"):
                _install(start_session(target, bank, auto_advance=True))
                st.rerun()
    else:
        _dashboard(controller, graph, target, bank, ready)
    if graph.concepts == CONCEPT_IDS and set(graph.edges) == set(FROZEN_EDGES):
        st.caption(f"Frozen prerequisite model · {GRAPH_VERSION}")
    else:
        st.caption("Custom or legacy prerequisite model · Showing the relationships embedded in this save.")


if __name__ == "__main__":
    main()
