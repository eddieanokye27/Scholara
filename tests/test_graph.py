import pytest

from scholara.graph import CONCEPT_IDS, FROZEN_EDGES, PrerequisiteGraph


def test_stable_identifiers_and_frozen_graph():
    assert len(CONCEPT_IDS) == 8
    assert PrerequisiteGraph().edges == FROZEN_EDGES


def test_frozen_snapshot_and_independence_dependency():
    import json
    from pathlib import Path
    from scholara.graph import GRAPH_VERSION

    snapshot = json.loads((Path(__file__).resolve().parents[1] / "data/prerequisite_graph_v1.json").read_text())
    assert snapshot["model_id"] == GRAPH_VERSION
    assert snapshot["status"] == "frozen"
    assert tuple(snapshot["concepts"]) == CONCEPT_IDS
    assert tuple(tuple(edge) for edge in snapshot["edges"]) == FROZEN_EDGES
    graph = PrerequisiteGraph()
    # The product definition alone needs joint probability, but the approved
    # independence-04 question also uses conditional probability explicitly.
    assert graph.direct_prerequisites("independence") == ("conditional_probability",)
    assert graph.required_concepts("independence") == frozenset({
        "events", "joint_probability", "conditional_probability", "independence",
    })
    assert graph.is_eligible("independence", {"conditional_probability": 0.90})
    assert not graph.is_eligible("independence", {"conditional_probability": 0.89})


def test_direction_transitive_prerequisites_and_unrelated_concepts():
    graph = PrerequisiteGraph()
    assert graph.direct_prerequisites("conditional_probability") == ("events", "joint_probability")
    assert graph.prerequisites("conditional_probability") == ("events", "joint_probability")
    assert graph.required_concepts("bayes_theorem") == frozenset({
        "events", "joint_probability", "conditional_probability", "total_probability", "bayes_theorem"
    })
    assert "independence" not in graph.required_concepts("bayes_theorem")
    assert graph.prerequisites("events") == ()
    assert graph.required_concepts("events") == frozenset({"events"})


def test_backward_bfs_discovers_nearest_parents_first():
    graph = PrerequisiteGraph()
    assert graph.prerequisites("naive_bayes") == (
        "bayes_theorem", "conditional_independence", "conditional_probability",
        "total_probability", "independence", "events", "joint_probability"
    )


def test_topological_sort_is_deterministic_across_edge_order():
    forward = PrerequisiteGraph()
    reverse = PrerequisiteGraph(edges=tuple(reversed(FROZEN_EDGES)))
    assert forward.topological_order() == reverse.topological_order()
    assert forward.required_order("naive_bayes") == reverse.required_order("naive_bayes")
    order = forward.required_order("naive_bayes")
    assert order[0] == "events"
    assert order[-1] == "naive_bayes"
    for source, target in FROZEN_EDGES:
        assert order.index(source) < order.index(target)


def test_ties_follow_stable_concept_order():
    graph = PrerequisiteGraph(edges=())
    assert graph.topological_order(set(CONCEPT_IDS)) == CONCEPT_IDS


@pytest.mark.parametrize("edges", [
    (("events", "events"),),
    (("events", "joint_probability"), ("joint_probability", "events")),
    (("unknown", "events"),),
    (("events", "unknown"),),
])
def test_invalid_edges_rejected(edges):
    with pytest.raises(ValueError):
        PrerequisiteGraph(edges=edges)


def test_unknown_concept_and_duplicate_edges_rejected():
    graph = PrerequisiteGraph()
    with pytest.raises(ValueError):
        graph.required_concepts("unknown")
    with pytest.raises(ValueError):
        graph.topological_order({"unknown"})
    with pytest.raises(ValueError):
        PrerequisiteGraph(concepts=("events", "unknown"), edges=())
    with pytest.raises(ValueError):
        PrerequisiteGraph(edges=(("events", "joint_probability"),) * 2)


def test_eligibility_at_below_and_above_threshold():
    graph = PrerequisiteGraph()
    assert graph.is_eligible("events", {})
    assert not graph.is_eligible("conditional_probability", {"events": 0.89, "joint_probability": 1.0})
    assert graph.is_eligible("conditional_probability", {"events": 0.90, "joint_probability": 0.90})
    assert graph.is_eligible("conditional_probability", {"events": 0.95, "joint_probability": 1.0})


def test_eligibility_requires_valid_parent_estimates():
    graph = PrerequisiteGraph()
    with pytest.raises(ValueError, match="missing mastery"):
        graph.is_eligible("conditional_probability", {"events": 0.9})
    with pytest.raises(ValueError, match="invalid mastery"):
        graph.is_eligible("joint_probability", {"events": float("nan")})
    with pytest.raises(ValueError, match="invalid mastery"):
        graph.is_eligible("conditional_probability", {"events": 0.1, "joint_probability": float("nan")})
    with pytest.raises(ValueError, match="threshold"):
        graph.is_eligible("events", {}, threshold=1.1)
