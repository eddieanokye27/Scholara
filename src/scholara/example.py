"""Synthetic terminal demonstration. Run with ``python -m scholara.example``."""

from scholara.bkt import BKTParameters, update_mastery
from scholara.graph import PrerequisiteGraph


def main() -> None:
    graph = PrerequisiteGraph()
    target = "naive_bayes"
    print("SYNTHETIC EXAMPLE — no lecture questions or student data")
    print(f"Target: {target}")
    print("Required concepts in prerequisite order:")
    for concept in graph.required_order(target):
        print(f"  {concept}")

    answers = (True, False, True)
    mastery = BKTParameters().initial_mastery
    print("Scripted answers for conditional_probability:")
    for number, correct in enumerate(answers, start=1):
        update = update_mastery(mastery, correct)
        print(
            f"  {number}: {'correct' if correct else 'incorrect'}; "
            f"prior={update.prior:.4f}, "
            f"observation posterior={update.observation_posterior:.4f}, "
            f"after learning={update.updated_mastery:.4f}"
        )
        mastery = update.updated_mastery


if __name__ == "__main__":
    main()
