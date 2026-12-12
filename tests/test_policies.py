import pytest

from scholara.graph import PrerequisiteGraph
from scholara.policies import NoEligibleConceptError, Policy, select_concept


def branching_case():
    graph = PrerequisiteGraph(
        concepts=("events", "joint_probability", "conditional_probability", "bayes_theorem"),
        edges=(
            ("events", "joint_probability"),
            ("events", "conditional_probability"),
            ("joint_probability", "bayes_theorem"),
            ("conditional_probability", "bayes_theorem"),
        ),
    )
    return graph, graph.required_order("bayes_theorem")


def test_three_policy_rules_diverge_on_branching_graph():
    graph, order = branching_case()
    estimates = {
        "events": 0.95,
        "joint_probability": 0.50,
        "conditional_probability": 0.92,
        "bayes_theorem": 0.20,
    }
    assert select_concept(Policy.FIXED_ORDER, order, estimates, graph) == "joint_probability"
    assert select_concept(Policy.GOAL_FIRST, order, estimates, graph) == "bayes_theorem"
    assert select_concept(Policy.WEAKEST_FIRST, order, estimates, graph) == "bayes_theorem"
    assert select_concept(Policy.PREREQUISITE_AWARE, order, estimates, graph) == "joint_probability"

    estimates["joint_probability"] = 0.90
    assert select_concept(Policy.PREREQUISITE_AWARE, order, estimates, graph) == "bayes_theorem"


def test_goal_first_uses_reverse_topological_order_after_shared_diagnostics():
    graph, order = branching_case()
    estimates = dict.fromkeys(order, 0.30)
    assert select_concept(Policy.GOAL_FIRST, order, estimates, graph) == "bayes_theorem"
    estimates["bayes_theorem"] = 0.95
    assert select_concept(Policy.GOAL_FIRST, order, estimates, graph) == "conditional_probability"


def test_equal_mastery_uses_fixed_concept_order():
    graph, order = branching_case()
    estimates = dict.fromkeys(order, 0.40)
    estimates["events"] = 0.90
    assert select_concept(Policy.WEAKEST_FIRST, order, estimates, graph) == "joint_probability"
    assert select_concept(Policy.PREREQUISITE_AWARE, order, estimates, graph) == "joint_probability"


def test_completed_and_no_eligible_are_distinct():
    graph, order = branching_case()
    assert select_concept(Policy.PREREQUISITE_AWARE, order, dict.fromkeys(order, 0.90), graph) is None
    with pytest.raises(NoEligibleConceptError):
        select_concept(
            Policy.PREREQUISITE_AWARE,
            ("bayes_theorem",),
            {"bayes_theorem": 0.10, "joint_probability": 0.20, "conditional_probability": 0.20},
            graph,
        )


def test_policy_rejects_missing_or_invalid_estimates():
    graph, order = branching_case()
    with pytest.raises(ValueError, match="missing mastery"):
        select_concept(Policy.FIXED_ORDER, order, {}, graph)
    with pytest.raises(ValueError, match="invalid mastery"):
        select_concept(Policy.FIXED_ORDER, order, dict.fromkeys(order, float("nan")), graph)
