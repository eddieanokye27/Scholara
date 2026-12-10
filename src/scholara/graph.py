"""Prerequisite graph operations, independent of tutor policy and UI."""

from collections import deque
from dataclasses import dataclass
from heapq import heappop, heappush
from math import isfinite
from numbers import Real
from typing import Collection, Mapping


# Stable identifiers and tie order for the eight concepts in the proposal.
CONCEPT_IDS = (
    "events",
    "joint_probability",
    "conditional_probability",
    "independence",
    "total_probability",
    "bayes_theorem",
    "conditional_independence",
    "naive_bayes",
)

# Historical pre-review model, retained for callers and legacy-save tests.
# New sessions use FROZEN_EDGES below. See docs/prerequisite-model.md.
PROVISIONAL_EDGES = (
    ("events", "joint_probability"),
    ("events", "conditional_probability"),
    ("joint_probability", "conditional_probability"),
    ("conditional_probability", "independence"),
    ("conditional_probability", "total_probability"),
    ("conditional_probability", "bayes_theorem"),
    ("total_probability", "bayes_theorem"),
    ("conditional_probability", "conditional_independence"),
    ("independence", "conditional_independence"),
    ("bayes_theorem", "naive_bayes"),
    ("conditional_independence", "naive_bayes"),
)


GRAPH_VERSION = "prerequisites-v1"
FROZEN_EDGES = PROVISIONAL_EDGES  # Reviewed teaching order; includes independence-04's notation.


@dataclass(frozen=True)
class PrerequisiteGraph:
    """A DAG over a chosen subset of the eight stable concept identifiers.

    An edge (A, B) states that A is a direct prerequisite of B. Graph order
    follows ``concepts`` for BFS neighbours and topological ties.
    """

    concepts: tuple[str, ...] = CONCEPT_IDS
    edges: tuple[tuple[str, str], ...] = FROZEN_EDGES

    def __post_init__(self) -> None:
        concepts = tuple(self.concepts)
        edges = tuple(tuple(edge) for edge in self.edges)
        object.__setattr__(self, "concepts", concepts)
        object.__setattr__(self, "edges", edges)

        if len(concepts) != len(set(concepts)):
            raise ValueError("concept identifiers must be unique")
        if any(concept not in CONCEPT_IDS for concept in concepts):
            raise ValueError("graph contains an unknown concept identifier")
        if len(edges) != len(set(edges)):
            raise ValueError("duplicate prerequisite edge")
        for edge in edges:
            if len(edge) != 2:
                raise ValueError("each edge must have two concept identifiers")
            source, target = edge
            if source not in concepts or target not in concepts:
                raise ValueError("edge contains an unknown concept identifier")
            if source == target:
                raise ValueError("self-loops are not allowed")
        self.topological_order()  # Also rejects cycles at construction time.

    def _check_concept(self, concept: str) -> None:
        if concept not in self.concepts:
            raise ValueError(f"unknown concept identifier: {concept!r}")

    def direct_prerequisites(self, concept: str) -> tuple[str, ...]:
        """Return direct prerequisites in the graph's fixed concept order."""

        self._check_concept(concept)
        parents = {source for source, target in self.edges if target == concept}
        return tuple(node for node in self.concepts if node in parents)

    def prerequisites(self, target: str) -> tuple[str, ...]:
        """Backward BFS of transitive prerequisites, excluding the target."""

        self._check_concept(target)
        seen = {target}
        found = []
        queue = deque([target])
        while queue:
            for parent in self.direct_prerequisites(queue.popleft()):
                if parent not in seen:
                    seen.add(parent)
                    found.append(parent)
                    queue.append(parent)
        return tuple(found)

    def required_concepts(self, target: str) -> frozenset[str]:
        """Return the target and every transitive prerequisite."""

        return frozenset((target, *self.prerequisites(target)))

    def topological_order(self, concepts: Collection[str] | None = None) -> tuple[str, ...]:
        """Sort a selected induced subgraph; break ties by concept order."""

        selected = set(self.concepts if concepts is None else concepts)
        if not selected.issubset(self.concepts):
            raise ValueError("selection contains an unknown concept identifier")
        rank = {concept: index for index, concept in enumerate(self.concepts)}
        indegree = {concept: 0 for concept in selected}
        children = {concept: [] for concept in selected}
        for source, target in self.edges:
            if source in selected and target in selected:
                indegree[target] += 1
                children[source].append(target)
        ready = []
        for concept, degree in indegree.items():
            if degree == 0:
                heappush(ready, (rank[concept], concept))
        ordered = []
        while ready:
            _, concept = heappop(ready)
            ordered.append(concept)
            for child in children[concept]:
                indegree[child] -= 1
                if indegree[child] == 0:
                    heappush(ready, (rank[child], child))
        if len(ordered) != len(selected):
            raise ValueError("prerequisite graph contains a cycle")
        return tuple(ordered)

    def required_order(self, target: str) -> tuple[str, ...]:
        """Put a target's required concepts in prerequisite order."""

        return self.topological_order(self.required_concepts(target))

    def is_eligible(
        self, concept: str, mastery: Mapping[str, Real], threshold: Real = 0.90
    ) -> bool:
        """A concept is eligible when all direct parents meet the threshold.

        Missing parent estimates are an error; root concepts need no estimates.
        """

        self._check_concept(concept)
        if isinstance(threshold, bool) or not isinstance(threshold, Real) or not 0 <= threshold <= 1 or not isfinite(threshold):
            raise ValueError("threshold must be a finite probability")
        estimates = []
        for parent in self.direct_prerequisites(concept):
            if parent not in mastery:
                raise ValueError(f"missing mastery estimate for {parent!r}")
            estimate = mastery[parent]
            if isinstance(estimate, bool) or not isinstance(estimate, Real) or not 0 <= estimate <= 1 or not isfinite(estimate):
                raise ValueError(f"invalid mastery estimate for {parent!r}")
            estimates.append(estimate)
        return all(estimate >= threshold for estimate in estimates)
