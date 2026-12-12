"""Deterministic concept selection from estimated mastery only."""

from enum import Enum
from math import isfinite
from numbers import Real
from typing import Mapping, Sequence

from scholara.graph import PrerequisiteGraph


class Policy(str, Enum):
    FIXED_ORDER = "fixed_order"
    GOAL_FIRST = "goal_first"
    WEAKEST_FIRST = "weakest_first"
    PREREQUISITE_AWARE = "prerequisite_aware"


class NoEligibleConceptError(ValueError):
    """Below-threshold concepts exist, but none is eligible."""


def select_concept(
    policy: Policy,
    required_order: Sequence[str],
    mastery: Mapping[str, float],
    graph: PrerequisiteGraph,
    threshold: float = 0.90,
) -> str | None:
    """Choose a below-threshold concept, or None if all are mastered.

    The fixed order is topological. Equal estimates use graph.concepts order.
    Question availability is deliberately outside the policy interface.
    """

    if not isinstance(policy, Policy):
        raise ValueError("unknown policy")
    if len(required_order) != len(set(required_order)):
        raise ValueError("required order contains duplicates")
    graph.topological_order(required_order)  # Validate membership in the graph.
    positions = {concept: index for index, concept in enumerate(required_order)}
    if any(
        positions[source] >= positions[target]
        for source, target in graph.edges
        if source in positions and target in positions
    ):
        raise ValueError("required order must be topological")
    if isinstance(threshold, bool) or not isinstance(threshold, Real) or not 0 <= threshold <= 1 or not isfinite(threshold):
        raise ValueError("threshold must be a finite probability")
    for concept in required_order:
        if concept not in mastery:
            raise ValueError(f"missing mastery estimate for {concept!r}")
        value = mastery[concept]
        if isinstance(value, bool) or not isinstance(value, Real) or not 0 <= value <= 1 or not isfinite(value):
            raise ValueError(f"invalid mastery estimate for {concept!r}")

    candidates = [concept for concept in required_order if mastery[concept] < threshold]
    if not candidates:
        return None
    if policy is Policy.FIXED_ORDER:
        return candidates[0]
    if policy is Policy.GOAL_FIRST:
        return candidates[-1]
    if policy is Policy.PREREQUISITE_AWARE:
        candidates = [concept for concept in candidates if graph.is_eligible(concept, mastery, threshold)]
        if not candidates:
            raise NoEligibleConceptError("no below-threshold concept has mastered direct prerequisites")
    rank = {concept: index for index, concept in enumerate(graph.concepts)}
    return min(candidates, key=lambda concept: (mastery[concept], rank[concept]))
