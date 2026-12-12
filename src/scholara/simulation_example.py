"""Small synthetic development demonstration, not a final evaluation."""

from scholara.policies import Policy
from scholara.simulator import StudentScenario, run_simulation


def main() -> None:
    print("SYNTHETIC DEVELOPMENT DEMONSTRATION — not final experiment results")
    print("Frozen prerequisites-v1 graph; synthetic opportunities. Target: naive_bayes; r=0.50")
    scenario = StudentScenario(seed=20261125)
    for policy in (Policy.FIXED_ORDER, Policy.WEAKEST_FIRST, Policy.PREREQUISITE_AWARE):
        result = run_simulation(scenario, "naive_bayes", policy, r=0.50)
        session = result.session
        print(f"\n{policy.value}: {session.status.value}, {session.question_count} answers")
        for answer in session.answer_history[:10]:
            print(
                f"  {answer.phase}: {answer.concept}, correct={answer.correct}, "
                f"estimated mastery={answer.updated_mastery:.3f}"
            )
        required = session.required_concepts
        mastered = sum(value for concept, value in result.final_mastery if concept in required)
        print(f"  Evaluator only: true mastery at termination {mastered}/{len(required)}")


if __name__ == "__main__":
    main()
