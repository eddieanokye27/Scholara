"""Native Streamlit visual explanations; never advances the tutor session."""

import json

import pandas as pd
import streamlit as st

from scholara.visualization_data import dependent_targets, mastery_history, topic_rows, update_stages


def title(concept):
    names = {"bayes_theorem": "Bayes’ theorem", "naive_bayes": "Naïve Bayes"}
    return names.get(concept, concept.replace("_", " ").capitalize())


def _map_dot(rows, edges):
    """Let the native Graphviz layout route every direct edge around labels."""
    colors = {"Outside goal": "#203638", "Required · preview": "#244644",
              "Threshold met": "#31523b", "Eligible for practice": "#26494b",
              "Waiting on prerequisites": "#523f2e"}
    current = next((row for row in rows if row["current"]), None)
    parents = set(current["parents"]) if current else set()
    lines = ['digraph topics {', 'graph [rankdir=TB, bgcolor="transparent", nodesep=.30, ranksep=.32];',
             'node [shape=box, style="rounded,filled", fontsize=12, margin=".13,.08", '
             'fontname="Helvetica", fontcolor="#f1f6f4"];',
             'edge [color="#72918f", arrowsize=.7];']
    for row in rows:
        concept = row["concept"]
        roles = [role for role, active in (("Goal", row["target"]), ("Current", row["current"]),
                                           ("Current prerequisite", concept in parents)) if active]
        estimate = "" if row["estimate"] is None else f"{row['estimate']:.1%} estimated"
        name = title(concept).replace(" ", "\n") if len(title(concept)) > 17 else title(concept)
        label = "\n".join(filter(None, [name, " · ".join(roles), estimate, row["state"]]))
        border = "#c6f58a" if row["target"] or row["current"] else "#8ad0c9" if concept in parents else "#557173"
        lines.append(f'{concept} [label={json.dumps(label, ensure_ascii=False)}, fillcolor="{colors[row["state"]]}", '
                     f'color="{border}", penwidth={2.5 if roles else 1}];')
    for source, dest in edges:
        emphasis = ' [color="#a5d7bc", penwidth=2.5]' if current and dest == current["concept"] else ''
        lines.append(f"{source} -> {dest}{emphasis};")
    return "\n".join([*lines, "}"])


def topic_map(graph, target, session=None, *, key="topics"):
    rows = topic_rows(graph, target, session)
    st.caption(f"Goal · {title(target)}　 /　 Prerequisite → dependent concept")
    chart, details = st.columns([1.7, 1], gap="medium")
    with chart, st.container(border=True):
        st.graphviz_chart(_map_dot(rows, graph.edges), width="stretch",
                          alt=f"Prerequisites for {title(target)}. Labels identify goal, current topic, its direct prerequisites and each estimate.")
    with details, st.container(border=True):
        st.subheader("Topic details", icon=":material/account_tree:")
        default = next((row["concept"] for row in rows if row["current"]), target)
        concept = st.selectbox("Inspect topic", graph.concepts, index=graph.concepts.index(default),
                               format_func=title, key=f"{key}-inspect")
        row = next(r for r in rows if r["concept"] == concept)
        st.badge(row["state"], color="orange" if row["waiting"] else "gray")
        st.metric("Estimated mastery", "—" if row["estimate"] is None else f"{row['estimate']:.1%}")
        st.markdown("**Direct prerequisites**")
        st.write(", ".join(title(p) for p in row["parents"]) or "None required")
        if row["waiting"]:
            st.write(f"Practice requires {session.threshold:.0%} in " +
                     ", ".join(f"{title(p)} (now {session.mastery[p]:.1%})" for p in row["waiting"]) + ".")
        elif row["state"] == "Eligible for practice":
            st.write("Below threshold and ready for prerequisite-aware practice.")
        elif row["state"] == "Threshold met":
            st.write(f"The estimate meets this session’s {session.threshold:.0%} threshold.")
        elif row["state"] == "Outside goal":
            st.write("This topic is outside the selected goal and has no session estimate.")
        st.caption("Goal marks the final target. Current marks the pending question and Current prerequisite marks its direct parents.")
        st.caption("Diagnostics may ask about a topic before its prerequisites meet the practice threshold.")
    with st.expander("Topic map as text"):
        st.table(pd.DataFrame([{"Topic": title(r["concept"]), "Role": " / ".join(
            role for role, yes in [("Goal",r["target"]),("Current",r["current"])] if yes),
            "Estimate": "Not tracked" if r["estimate"] is None else f"{r['estimate']:.1%}",
            "State": r["state"], "Prerequisites": ", ".join(title(p) for p in r["parents"]) or "None"} for r in rows]),
            alt="All graph topics with goal/current labels, mastery estimates, practice eligibility, and direct prerequisites.")


def update_walkthrough(session, record, *, key):
    st.subheader("How this answer changed the estimate")
    st.caption(f"{title(record.concept)} · {record.phase} · {'Correct' if record.correct else 'Incorrect'} response · {record.question_id}")
    stages = update_stages(record)
    for column, stage, delta in zip(st.columns(3), stages, [None,
        record.observation_posterior-record.prior, record.updated_mastery-record.observation_posterior]):
        column.metric(stage["Stage"], f"{stage['Probability']:.2%}",
                      delta=None if delta is None else f"{delta*100:+.2f} percentage points", delta_color="off")
    st.echarts_chart({"animationDuration": 200, "animationDurationUpdate": 200,
        "dataset": {"source": pd.DataFrame(stages)}, "tooltip": {"trigger": "axis", "valueFormatter": "percent"},
        "grid": {"left": 65, "right": 25, "top": 20, "bottom": 40},
        "xAxis": {"type": "category"}, "yAxis": {"min": 0, "max": 1, "axisLabel": {"formatter": "percent"}},
        "series": [{"type": "bar", "encode": {"x": "Stage", "y": "Probability"},
                    "label": {"show": True, "position": "top", "formatter": "percent"}}]},
        height=240, key=key, alt=f"{title(record.concept)}: prior {record.prior:.2%}, after answer {record.observation_posterior:.2%}, after assumed learning {record.updated_mastery:.2%}.")
    st.caption(f"Evidence changed the estimate by {(record.observation_posterior-record.prior)*100:+.2f} percentage points. The separate model learning adjustment added {(record.updated_mastery-record.observation_posterior)*100:.2f} points. This adjustment is an assumption, not measured learning or verified understanding.")
    with st.expander("See the Bayesian calculation"):
        p = session.parameters
        likelihood_m = 1-p.slip if record.correct else p.slip
        likelihood_u = p.guess if record.correct else 1-p.guess
        st.markdown(f"Guess probability **{p.guess:.2%}** allows correct answers without mastery. Slip probability **{p.slip:.2%}** allows mistakes despite mastery. Learning probability **{p.learning:.2%}** supplies a separate transition after observing the answer.")
        st.latex(r"q=\frac{p\,P(a\mid M)}{p\,P(a\mid M)+(1-p)P(a\mid\neg M)}")
        st.code(f"q = ({record.prior:.8f} * {likelihood_m:.8f}) / "
                f"({record.prior:.8f} * {likelihood_m:.8f} + (1 - {record.prior:.8f}) * {likelihood_u:.8f})\n"
                f"q = {record.observation_posterior:.8f}")
        st.latex(r"p_{next}=q+(1-q)T")
        st.code(f"p_next = {record.observation_posterior:.8f} + (1 - {record.observation_posterior:.8f}) * {p.learning:.8f}\np_next = {record.updated_mastery:.8f}")


def history(session, *, key):
    st.subheader("Mastery over this session")
    concept = st.selectbox("History topic", session.required_order, format_func=title, key=f"{key}-topic")
    rows = mastery_history(session, concept)
    st.echarts_chart({"animation": False, "dataset": {"source": pd.DataFrame(rows)},
        "tooltip": {"trigger": "axis"}, "grid": {"left": 65, "right": 25, "top": 35, "bottom": 50},
        "xAxis": {"type": "value", "min": 0, "minInterval": 1, "name": "Answered questions", "nameLocation": "middle", "nameGap": 30},
        "yAxis": {"min": 0, "max": 1, "axisLabel": {"formatter": "percent"}},
        "series": [{"type": "line", "step": "end", "smooth": False,
                    "encode": {"x": "Answer", "y": "Estimate", "tooltip": ["Answer", "Estimate", "Observation"]},
                    "markLine": {"symbol": "none", "data": [{"yAxis": session.threshold, "name": "Goal threshold"}],
                                 "label": {"formatter": f"Goal {session.threshold:.0%}"}}}]},
        height=280, key=key, alt=f"{title(concept)} estimated mastery after each answer, starting at {session.parameters.initial_mastery:.1%}; goal threshold {session.threshold:.0%}.")
    st.caption("Steps change only after recorded answers. Other topics' answers leave this estimate unchanged. These probabilities are model estimates, not confidence intervals or measured learning.")
    with st.expander("History as text"):
        st.table(pd.DataFrame(rows), alt=f"Exact recorded history for {title(concept)}, including unchanged estimates.")
    if session.answer_history:
        with st.expander("Review earlier Bayesian updates"):
            index = st.selectbox("Inspect an earlier answer", range(len(session.answer_history)), index=len(session.answer_history)-1,
                format_func=lambda i: f"{i+1}. {title(session.answer_history[i].concept)} — {'correct' if session.answer_history[i].correct else 'incorrect'}", key=f"{key}-record")
            update_walkthrough(session, session.answer_history[index], key=f"{key}-update")


def completion_guidance(session):
    if session.auto_advance:
        st.markdown(f"**Practice finished with {len(session.required_order)} tracked concepts at the threshold.**")
        if session.question_count >= session.question_budget and len(session.required_order) < len(session.graph.concepts):
            st.caption("The answer limit was reached after completing this topic, so the session cannot open another one.")
        else:
            st.caption("No further eligible topic remains in this prerequisite map.")
        return
    st.markdown(f"**Goal completed: {title(session.target)} and its {len(session.required_order)-1} prerequisite concepts.**")
    next_topics = dependent_targets(session.graph, session.target)
    if next_topics:
        st.markdown("Optional future targets: " + ", ".join(title(c) for c in next_topics) + ". Their other prerequisites may still need practice.")
    st.caption("A new target starts a fresh session. Mastery estimates are not carried between targets; this session will not expand automatically.")
