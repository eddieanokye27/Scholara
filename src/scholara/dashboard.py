"""Read-only dashboard displays derived from the selected goal and tutor state."""

from html import escape
from pathlib import Path

import streamlit as st

from scholara.visualization_data import topic_rows
from scholara.visualizations import title


ASSETS = Path(__file__).with_name("assets")

STATE_LABELS = {
    "Outside goal": "Outside goal",
    "Required · preview": "In this goal",
    "Threshold met": "Threshold met",
    "Eligible for practice": "Ready to practice",
    "Waiting on prerequisites": "Prerequisite blocked",
}


def goal_diagram(graph, target):
    """A small left-to-right overview of the actual graph and goal ancestry."""
    depths: dict[str, int] = {}
    lanes: dict[int, list[str]] = {}
    for concept in graph.topological_order():
        depth = 1 + max((depths[p] for p in graph.direct_prerequisites(concept)), default=-1)
        depths[concept] = depth
        lanes.setdefault(depth, []).append(concept)
    points = {}
    for depth, lane in lanes.items():
        for index, concept in enumerate(lane):
            x = 20 + 286 * depth / max(1, len(lanes) - 1)
            y = 53 + (index - (len(lane) - 1) / 2) * min(44, 80 / len(lane))
            points[concept] = (x, y)
    required = graph.required_concepts(target)

    # clean vector design
    elements = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 326 106">',
                '<defs><pattern id="dots" width="10" height="10" patternUnits="userSpaceOnUse">'
                '<circle cx="5" cy="5" r="0.8" fill="#426062"/></pattern></defs>',
                '<rect width="326" height="106" fill="url(#dots)"/>']
    for parent, child in graph.edges:
        x, y = points[parent]
        u, v = points[child]
        # Route long edges off the centre line so they do not run through nodes.
        bend = -44 if depths[child] - depths[parent] > 1 else 0
        color = "#9fcf78" if child in required else "#557578"
        elements.append(f'<path d="M{x} {y} C{(x+u)/2} {y+bend} {(x+u)/2} {v+bend} {u} {v}" '
                        f'stroke="{color}" stroke-width="1.8" fill="none"/>')
    for concept, (x, y) in points.items():
        color = "#c6f58a" if concept in required else "#729194"
        if concept == target:
            elements.append(f'<circle cx="{x}" cy="{y}" r="12" fill="#243f35" stroke="{color}"/>')
        elements.append(f'<circle cx="{x}" cy="{y}" r="5.5" fill="{color}" stroke="#0a2427" stroke-width="2"/>')
    return "".join(elements) + "</svg>"


def progress_panel(graph, target, session):
    rows = topic_rows(graph, target, session)
    met = sum(r["state"] == "Threshold met" for r in rows)
    eligible = sum(r["state"] == "Eligible for practice" for r in rows)
    size = len(graph.required_concepts(target))
    with st.container(horizontal=True, gap="small"):
        st.metric("At mastery threshold", f"{met} / {size}" if session else "—",
                  icon=":material/flag:", border=True, width="stretch",
                  help="Required concepts whose estimate meets the session threshold.")
        st.metric("Questions answered", session.question_count if session else 0,
                  icon=":material/checklist:", border=True, width="stretch")
        st.metric("Eligible concepts", eligible if session else "—",
                  icon=":material/account_tree:", border=True, width="stretch",
                  help="Below threshold with all direct prerequisites at threshold. Diagnostics can still ask about blocked concepts.")
    with st.container(border=True):
        st.subheader("Concept progress")
        st.caption(f"Goal · {title(target)}  /  {size} of {len(rows)} concepts in scope. "
                   + (f"Mastery threshold {session.threshold:.0%}." if session else "Estimates appear when you start practice."))
        items = []
        for row in rows:
            estimate = row["estimate"]
            state = row["state"]
            tone = {"Eligible for practice": "ready", "Waiting on prerequisites": "blocked",
                    "Threshold met": "met", "Required · preview": "goal"}.get(state, "outside")
            detail = "Needs " + ", ".join(title(p) for p in row["waiting"]) if row["waiting"] else ""
            score = f"{estimate:.1%}" if estimate is not None else "—"
            fill = f'<i style="width:{estimate:.6%}"></i>' if estimate is not None else ""
            role = ' <small>Goal</small>' if row["target"] else ""
            items.append(f'<li class="{tone}"><div><strong>{escape(title(row["concept"]))}</strong>{role}'
                         f'<div class="needs">{escape(detail)}</div></div>'
                         f'<div class="estimate"><span class="track">{fill}</span><span>{score}</span></div>'
                         f'<span class="state">{STATE_LABELS[state]}</span></li>')
        st.html('<ul class="sch-progress" aria-label="Estimated mastery by concept">' + "".join(items) + "</ul>")
        if session:
            st.caption("Estimates reflect answers and model assumptions. Diagnostics can visit prerequisite-blocked topics.")
