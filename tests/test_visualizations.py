from copy import deepcopy
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from scholara.graph import PrerequisiteGraph
from scholara.content import load_question_bank
from scholara.persistence import dumps_session, loads_session
from scholara.practice import PracticeController
from scholara.session import start_session
from scholara.visualization_data import mastery_history, topic_rows, update_stages, dependent_targets


def session(target="joint_probability"):
    return start_session(target, load_question_bank("data/question_bank.json"))


def answer(s, correct=True):
    pending = s.next_question()
    return s.submit_answer(pending.question.identifier, correct)


def test_preview_and_outside_topics_do_not_have_invented_estimates():
    graph = PrerequisiteGraph()
    assert all(row["estimate"] is None for row in topic_rows(graph,"naive_bayes"))
    rows = {r["concept"]:r for r in topic_rows(graph,"events",session("events"))}
    assert rows["joint_probability"]["state"] == "Outside goal"
    assert rows["joint_probability"]["estimate"] is None
    assert rows["events"]["target"]


@pytest.mark.parametrize("estimate,state", [(.89999,"Waiting on prerequisites"),(.90,"Eligible for practice"),(.95,"Eligible for practice")])
def test_parent_threshold_and_diagnostic_bypass_are_distinct(estimate,state):
    s=session()
    answer(s,False)
    s.mastery["events"]=estimate
    pending=s.next_question()  # Diagnostic asks joint probability regardless of eligibility.
    assert pending.question.concept == "joint_probability"
    row=next(r for r in topic_rows(s.graph,s.target,s) if r["concept"]=="joint_probability")
    assert row["current"] and row["state"]==state
    s.mastery["joint_probability"]=.90
    assert next(r for r in topic_rows(s.graph,s.target,s) if r["concept"]=="joint_probability")["state"]=="Threshold met"


def test_history_has_baseline_and_keeps_unpractised_concepts_constant():
    s=session()
    first=answer(s,False)
    second=answer(s,True)
    rows=mastery_history(s,"events")
    assert [r["Estimate"] for r in rows]==[s.parameters.initial_mastery,first.updated_mastery,first.updated_mastery]
    assert [r["Observation"] for r in rows]==["Initial model estimate","Incorrect","Other concept; estimate unchanged"]
    assert mastery_history(s,"joint_probability")[-1]["Estimate"]==second.updated_mastery
    assert [r["Probability"] for r in update_stages(first)]==[first.prior,first.observation_posterior,first.updated_mastery]
    with pytest.raises(ValueError):
        mastery_history(s,"naive_bayes")


def test_restored_custom_graph_visual_data_match_without_mutation():
    s=start_session("joint_probability", load_question_bank("data/question_bank.json"),
                    graph=PrerequisiteGraph(concepts=("events","joint_probability"), edges=()))
    answer(s,False)
    s.next_question()
    restored=loads_session(dumps_session(s))
    before=deepcopy(vars(restored))
    assert topic_rows(s.graph,s.target,s)==topic_rows(restored.graph,restored.target,restored)
    assert len(topic_rows(restored.graph,restored.target,restored))==2
    assert mastery_history(s,"joint_probability")==mastery_history(restored,"joint_probability")
    assert vars(restored)==before
    assert dependent_targets(restored.graph,"events")==()


def test_preview_goal_switch_changes_map_scope():
    app=AppTest.from_file(str(Path(__file__).resolve().parents[1] / "streamlit_app.py")).run()
    assert not app.exception
    app.button(key="open_account_tree").click().run()
    spec = app.get("graphviz_chart")[0].proto.spec
    assert "Outside goal" in spec
    for parent, child in PrerequisiteGraph().edges:
        assert f"{parent} -> {child};" in spec
    app.sidebar.selectbox[0].select("naive_bayes").run()
    assert not app.exception
    spec = app.get("graphviz_chart")[0].proto.spec
    assert "Outside goal" not in spec
    assert spec.count("Required · preview") == 8
    assert "%" not in spec


def test_chart_inspection_preserves_feedback_and_pending_state():
    s=session()
    answer(s,False)
    record=answer(s,True)
    controller=PracticeController(s,restored=True)
    app=AppTest.from_file(str(Path(__file__).resolve().parents[1] / "streamlit_app.py"))
    app.session_state["practice"]=controller
    app.run()
    assert not app.exception
    before=dumps_session(s)
    app.button(key="open_account_tree").click().run()
    next(w for w in app.selectbox if w.label=="Inspect topic").select("events").run()
    app.button(key="open_dashboard").click().run()
    next(w for w in app.selectbox if w.label=="History topic").select("events").run()
    next(w for w in app.selectbox if w.label=="Inspect an earlier answer").select(0).run()
    assert not app.exception
    assert controller.feedback==record and s.pending is None
    assert dumps_session(s)==before
    assert any("assumption, not measured learning" in caption.value for caption in app.caption)
    app.button(key="primary_action").click().run()
    assert any(item.value == "Correct." for item in app.success)
    next(b for b in app.button if b.label=="Continue").click().run()
    pending=s.pending
    app.button(key="open_account_tree").click().run()
    next(w for w in app.selectbox if w.label=="Inspect topic").select("joint_probability").run()
    app.run()
    assert not app.exception
    assert s.pending is pending and s.question_count==2


def test_overview_reflects_actual_unlock_and_keeps_pending_decision():
    s = session()
    # Finish diagnostics, then bring the root across threshold through practice.
    for correct in [True, False, True, True]:
        answer(s, correct)
    pending = s.next_question()
    assert pending.question.concept == "joint_probability"
    app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "streamlit_app.py"))
    app.session_state["practice"] = PracticeController(s)
    app.session_state["view"] = "Overview"
    before = dumps_session(s)
    app.run()
    assert not app.exception
    metrics = {m.label: m.value for m in app.metric}
    assert metrics["Eligible concepts"] == "1"
    assert metrics["At mastery threshold"] == "1 / 2"
    assert metrics["Questions answered"] == "4"
    assert any("lowest estimate among eligible" in m.value for m in app.markdown)
    app.button(key="open_account_tree").click().run()
    assert "Current prerequisite" in app.get("graphviz_chart")[0].proto.spec
    assert dumps_session(s) == before
