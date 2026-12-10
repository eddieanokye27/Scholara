"""Read-only presentation data from observable tutor state. No Streamlit imports."""

from scholara.graph import PrerequisiteGraph
from scholara.session import PracticeSession


def topic_rows(graph: PrerequisiteGraph, target: str, session: PracticeSession | None = None):
    required = graph.required_concepts(target)
    rows = []
    for concept in graph.concepts:
        estimate = session.mastery.get(concept) if session else None
        waiting = []
        if concept not in required:
            state = "Outside goal"
        elif session is None:
            state = "Required · preview"
        elif estimate >= session.threshold:
            state = "Threshold met"
        else:
            waiting = [p for p in graph.direct_prerequisites(concept) if session.mastery[p] < session.threshold]
            state = "Waiting on prerequisites" if waiting else "Eligible for practice"
        rows.append(dict(concept=concept, estimate=estimate, state=state,
                         target=concept == target,
                         current=bool(session and session.pending and session.pending.question.concept == concept),
                         parents=graph.direct_prerequisites(concept), waiting=tuple(waiting)))
    return rows


def mastery_history(session: PracticeSession, concept: str):
    if concept not in session.required_concepts:
        raise ValueError("history is available only for required concepts")
    estimate = session.parameters.initial_mastery
    rows = [{"Answer": 0, "Estimate": estimate, "Observation": "Initial model estimate"}]
    for index, record in enumerate(session.answer_history, 1):
        observation = "Other concept; estimate unchanged"
        if record.concept == concept:
            estimate = record.updated_mastery
            observation = "Correct" if record.correct else "Incorrect"
        rows.append({"Answer": index, "Estimate": estimate, "Observation": observation})
    return rows


def update_stages(record):
    return [
        {"Stage": "Prior", "Probability": record.prior},
        {"Stage": "After answer", "Probability": record.observation_posterior},
        {"Stage": "After learning", "Probability": record.updated_mastery},
    ]


def dependent_targets(graph: PrerequisiteGraph, target: str):
    return tuple(c for c in graph.concepts if target in graph.direct_prerequisites(c))
