# Frozen prerequisite model: prerequisites-v1

Status: **frozen for the planned experiments on 2026-12-09**. Review performed by Codex at the project owner's request, using the prepared lecture and approved bank. Human approval is not a prerequisite for this modeling decision. This is a documented, content-informed experimental assumption, not a prerequisite structure established through student data or an independent expert review.

The authoritative snapshot is `data/prerequisite_graph_v1.json`, with the concept order, all 11 edges, freeze date, model ID, and SHA-256 hashes of the lecture and question-bank files examined. New sessions use `FROZEN_EDGES` in `graph.py`. All existing edges are retained after review; no questions, probabilities, policy rules, or seeds were changed to obtain particular results. No final experiments have been run.

## Meaning of an edge

`A -> B` means that this tutor requires estimated mastery of A before **practice** of B, after shared diagnostics. It describes a chosen instructional dependency for the prepared questions, not a theorem that B is impossible to understand without A. Diagnostics intentionally ignore prerequisite eligibility. Every required concept must eventually meet the threshold, including ancestors of the target.

Only direct parents control eligibility and the simulator's reduced learning rate. Estimated mastery can fall after a slip; simulated advanced concepts can become mastered with unmastered parents. Therefore a direct edge cannot automatically be removed merely because a transitive path exists: it can change both tutor decisions and simulated learning. The graph is not the Bayesian network over random variables depicted in the lecture.

## Edge-by-edge review

References use one-based physical pages of `L9 - Bayesian Networks.pdf`. Question identifiers refer to `data/question_bank.json`.

| Retained edge | Content-based justification | Source and modeling judgment |
| --- | --- | --- |
| Events -> Joint probability | A joint probability represents simultaneous event assignments or an intersection. | PDF pp. 12–13; `events-01/02`, `joint_probability-01`. Event-set foundations are assumed background in this lecture. |
| Events -> Conditional probability | Conditional questions distinguish the evidence event from the queried event and require positive-probability conditioning. | PDF pp. 11, 19; `conditional_probability-01/04`. Kept directly because event interpretation is itself required, even if a joint-probability estimate is high. |
| Joint probability -> Conditional probability | The ratio P(A given B) uses P(A and B) as its numerator. | PDF p. 19; `conditional_probability-02`. |
| Conditional probability -> Independence | Independence is checked both through a product criterion and by whether observing B changes P(A). | `independence-04` explicitly uses P(A given B); PDF pp. 36–39 compare conditional and marginal probabilities. This is an instructional order for the whole bank, not a mathematical necessity for the product definition. |
| Conditional probability -> Total probability | Evidence probabilities are computed from likelihoods P(E given H) and their weights. | PDF pp. 4, 9; `total_probability-01/02/04`. Joint probability and events are inherited prerequisites. |
| Conditional probability -> Bayes' theorem | Posterior and likelihood have different conditioning directions; confusing them is an assessed error. | PDF pp. 4, 6; `conditional_probability-03`, `bayes_theorem-01`. Kept as an explicit direct dependency even when total probability is already estimated mastered. |
| Total probability -> Bayes' theorem | The denominator requires summing evidence probabilities over an exhaustive partition; the bank tests full numerical posterior calculations. | PDF p. 4; `bayes_theorem-02/03/04`. Bayes' identity with an already supplied denominator is simpler, but that is not the full assessed task. |
| Conditional probability -> Conditional independence | The definition and counterexamples compare probabilities with the same condition and with additional evidence. | PDF pp. 6, 9, 14; `conditional_independence-01/03`. |
| Independence -> Conditional independence | Conditional independence adapts the independence criterion within a condition, and the bank distinguishes it from marginal independence. | PDF pp. 6, 14; `conditional_independence-02/04`. A chosen conceptual scaffolding, not the only teaching order. |
| Bayes' theorem -> Naïve Bayes | Class scores combine likelihoods and priors; requested posteriors require normalization, and class selection uses an argmax. | PDF pp. 7–8; `naive_bayes-02/03/04`. |
| Conditional independence -> Naïve Bayes | The classifier assumes full conditional feature factorization given each class. | PDF pp. 6, 8; `naive_bayes-01`. Ordinary pairwise independence alone does not supply this assumption. |

An alternative `Joint probability -> Independence` would suffice for the product-definition subset of that topic. It was considered and rejected for version 1 because the approved bank also assesses the conditional-invariance characterization. Changing that prerequisite later should include reviewing the question objectives, not silently changing the edge.

## Frozen graph

```mermaid
flowchart TD
    E[Events] --> J[Joint probability]
    E --> C[Conditional probability]
    J --> C
    C --> I[Independence]
    C --> T[Total probability]
    C --> B[Bayes' theorem]
    T --> B
    C --> CI[Conditional independence]
    I --> CI
    B --> N[Naïve Bayes]
    CI --> N
```

## Limits and experimental consequences

- The lecture assumes some basic probability concepts rather than explicitly teaching them. The approved bank includes prerequisite refreshers; that distinction remains documented in the question-bank source mapping.
- Retained edges deliberately favor a conservative teaching sequence. Other reasonable graphs exist. Conclusions must be conditional on this graph, not described as evidence of universally correct educational prerequisites.
- The simulator encodes prerequisite effects by construction. Varying r tests sensitivity to the learning penalty; even at r=1, initialization remains prerequisite-structured. This is not a human learning trial.
- Changing direct parents can change eligible concepts, diagnostics, initial hidden-mastery distributions, and learning probabilities. Keep the same frozen graph under every policy. Future graph changes require a new model version and rerunning affected experiments; do not select edges using final-evaluation outcomes.
- The graph freeze does not freeze the entire experiment. Final/development seed sets, evaluation target, metric definitions, bootstrap settings, and reproduction commands must still be specified in milestone 6. Fixed parameters and stopping rules remain those in the proposal.

## Compatibility and verification

`PROVISIONAL_EDGES` remains the historical public name for compatibility. The version 1 frozen edges currently equal that tuple; new code should use `FROZEN_EDGES` and `GRAPH_VERSION`. Saved sessions already embed their own concepts and edges. Loading continues to use those embedded graphs without replacement; structurally matching graphs are recognized as version 1 by the UI, while custom/different graphs are labeled separately. No session-save schema change is needed.

Tests check snapshot agreement, deterministic ordering, the bank-dependent Independence prerequisites, threshold eligibility, and preservation of a differing saved graph. The existing mathematical, policy, persistence, simulator-fairness, and UI checks also remain required. The snapshot hashes identify reviewed inputs; editing the bank or lecture calls for reassessing whether these justifications still apply.

Verification on 2026-12-09: 259 tests passed. A temporary running-app check returned ready, displayed the frozen-model notice, and logged no new warning or traceback; the server was then stopped. No visual layout change was made.
