"""Synthetic functional demonstrations. Run with python -m scholara.session_example."""

from scholara.graph import PrerequisiteGraph
from scholara.policies import Policy, select_concept
from scholara.questions import Question, QuestionBank
from scholara.session import PracticeSession, start_session


def synthetic_bank(concepts: tuple[str, ...], count: int) -> QuestionBank:
    return QuestionBank(tuple(
        Question(f"synthetic-{concept}-{number}", concept, "Synthetic practice placeholder")
        for concept in concepts for number in range(1, count + 1)
    ))


def run_script(label: str, session: PracticeSession, answers: tuple[bool, ...]) -> None:
    print(f"\n{label}")
    for correct in answers:
        selection = session.next_question()
        if selection is None:
            break
        explanation = selection.explanation
        print(
            f"  {explanation.phase}: {explanation.selected_concept} "
            f"(estimated mastery {explanation.estimated_mastery:.3f}; "
            f"rule {explanation.rule}; prerequisites {explanation.prerequisite_estimates})"
        )
        record = session.submit_answer(selection.question.identifier, correct)
        print(
            f"    {'correct' if correct else 'incorrect'}: prior {record.prior:.3f}, "
            f"observation posterior {record.observation_posterior:.3f}, "
            f"after learning {record.updated_mastery:.3f}"
        )
    if session.status.value == "active":
        session.next_question()  # Reveal exhaustion after the last scripted answer.
    print(
        f"  status={session.status.value}; reason={session.stopping_reason}; "
        f"answered={session.question_count}; diagnostics_complete={session.diagnostics_complete}; "
        f"exhausted_concept={session.exhausted_concept}"
    )


def main() -> None:
    print("SYNTHETIC FUNCTIONAL EXAMPLES — no reviewed questions or experiment results")
    graph = PrerequisiteGraph(
        concepts=("events", "joint_probability", "conditional_probability", "bayes_theorem"),
        edges=(
            ("events", "joint_probability"),
            ("events", "conditional_probability"),
            ("joint_probability", "bayes_theorem"),
            ("conditional_probability", "bayes_theorem"),
        ),
    )
    estimates = {
        "events": 0.95,
        "joint_probability": 0.50,
        "conditional_probability": 0.92,
        "bayes_theorem": 0.20,
    }
    order = graph.required_order("bayes_theorem")
    print("\nSynthetic branching-graph estimates and policy choices:")
    for policy in Policy:
        print(f"  {policy.value}: {select_concept(policy, order, estimates, graph)}")

    for policy in Policy:
        run_script(
            f"Complete session with {policy.value}",
            start_session("joint_probability", synthetic_bank(("events", "joint_probability"), 3), policy),
            (True,) * 6,
        )
    run_script(
        "Repeated incorrect answers, then improvement",
        start_session("events", synthetic_bank(("events",), 5), threshold=0.99),
        (False, False, True, True, True),
    )
    run_script(
        "Question exhaustion",
        start_session("events", synthetic_bank(("events",), 1)),
        (False,),
    )
    run_script(
        "Budget exhaustion during diagnostics",
        start_session("joint_probability", synthetic_bank(("events", "joint_probability"), 2), question_budget=1),
        (True,),
    )
    paused = start_session("events", synthetic_bank(("events",), 1))
    pending = paused.next_question()
    paused.pause()
    print(f"\nPause/resume: status={paused.status.value}; reason={paused.stopping_reason}")
    paused.resume()
    print(f"  same pending question after resume: {paused.next_question() is pending}")


if __name__ == "__main__":
    main()
