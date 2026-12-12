# Evaluation protocol v1

Protocol specified on 2026-12-09 before final outcomes were examined. The authoritative configuration is [protocol-v1.json](../experiments/protocol-v1.json). After the development pilot and implementation tests pass, the freeze command records its manifest hash, the protocol hash, and source hashes in experiments/freeze-v1.json. Final runs verify the protocol and source hashes against that freeze. Existing output directories are preserved.

## Design and pairing

The target is naive_bayes with all eight concepts and the frozen prerequisites-v1 graph. All three existing policies use the same BKT parameters (initial 0.30, guess 0.25, slip 0.10, learning 0.15), threshold 0.90, and budget 100. One diagnostic per required concept uses topological order, bypasses eligibility, updates BKT and simulator learning, and consumes an answer. Success requires completed diagnostics and every required estimate at least 0.90. Success at answer 100 takes precedence over budget exhaustion.

Initialization samples concepts in topological order, with mastery probability 0.30 only when every direct parent is mastered. Responses use hidden mastery before learning, with correctness probabilities 0.90/0.25. An unmastered concept learns after the answer with probability 0.15 when its current direct parents are mastered, otherwise 0.15r. There is no forgetting. Root concepts use 0.15. These rules also apply in diagnostics. Only the practiced concept changes. Tutor learning stays at 0.15 for every r.

The 20 pilot seeds are the explicit list 202612090001 through 202612090020. Final seeds are the explicit list 202612100001 through 202612100200. Both lists are stored in the protocol, disjoint from each other and the earlier single-student example. The pilot has 180 sessions. The final evaluation has 200 students × three r values × three policies = 1,800 sessions.

Each seed constructs one immutable StudentScenario reused for fresh policy runs at every r in {0.25, 0.50, 1.00}. Initial states and response/learning draws share the simulator's existing SHA-256 indexed stream version scholara-simulator-v1. Pairing also applies across r, although the planned comparisons are within each r. Concept interleaving cannot shift another concept's draws. Shared draws need not produce identical responses when policies create different mastery states. Only boolean correctness crosses into the tutor, and policies see only graph, estimates, required order and threshold.

Fixed-order practices the first weak concept in topological order. Weakest-first ignores eligibility. Prerequisite-aware practices the weakest eligible concept based on direct parent estimates. Ties use the frozen graph concept order. Repeatable synthetic opportunities prevent finite-bank exhaustion. The 32-question learner bank supplies no responses or content to this experiment.

## Outcomes

Every session records seed, target, policy, r, status, answers, required count, true mastery fraction after the final learning transition, completion and premature completion.

- Completion rate uses all 200 students as denominator.
- Total answers and mean answers across all sessions include failures at 100.
- Completed-session mean answers uses only declared completions, including premature completions. Counts of completions and failures accompany it.
- True mastery fraction is the mean of mastered required concepts / 8 at termination, including failures.
- Premature completion means declared completion with at least one required hidden concept still unmastered.
- Premature rate uses all students as denominator. The conditional premature rate uses declared completions as denominator.

An empty conditional denominator yields JSON null, a blank CSV cell, and an undefined report value. Prematurity is checked after final simulator learning, as specified by the response/learning timing. It is possible to finish the final response unmastered and then learn on that opportunity. Completion remains a tutor estimate.

## Uncertainty and planned comparisons

For each r, compare each of the three unordered policy pairs in enum order. Every difference is policy A minus policy B. Rates and mastery fractions are proportions, so multiplying a difference by 100 expresses percentage points. Answer differences are in questions.

Use 2,000 bootstrap replicates with a separate seed 202612110001. Within a setting, sample N student indices with replacement and reuse that sample for all policies and metrics. Reusing the same bootstrap seed at each r makes the index samples identical across settings. Compute each policy's metrics on the resampled cohort before subtracting. This retains pairing, including for conditional ratios.

The 95% percentile interval uses the 2.5th and 97.5th percentiles with linear interpolation at (B - 1)p of sorted defined differences. Skip undefined conditional replicates, report the valid count, and show a null interval when the observed difference is undefined or fewer than 95% of resamples are valid. Intervals are marginal, with no multiple-comparison adjustment. These settings were chosen before final results.

Completed-only comparisons use different subsets under different policies. They describe the sessions that each policy declared complete and do not estimate a causal efficiency difference on a common subset. Assess them alongside completion, failures, all-session counts and true mastery. Lower counts can accompany premature completion.

## Trace selection and interpretation

For each r and policy, select the lowest seed in each of three categories, true completion, premature completion, and budget exhaustion. Export every answer's BKT update and every hidden transition, initial and final hidden states. An absent category has a null record. These examples follow a rule fixed before outcomes and need not represent average performance.

The environment encodes prerequisite effects by assumption. At r=1 the learning penalty disappears, while initialization remains prerequisite-structured. The graph and BKT parameters are assumed, with no fitted student data. Results concern this simulator and this target. Multiple comparisons, 200 sampled students and a fixed budget limit interpretation. Real learners may behave differently.

## Reproduction

From the repository root, run a development pilot into a new directory.

```sh
.venv/bin/python -m scholara.evaluation run --phase pilot --output results/pilot-v1
.venv/bin/python -m pytest -q
.venv/bin/python -m scholara.evaluation freeze --input results/pilot-v1 --output experiments/freeze-v1.json
.venv/bin/python -m scholara.evaluation run --phase final --output results/final-v1
```

A checkout containing the recorded freeze can rerun into a fresh output directory, using the frozen sources. Reproduce analysis from the preserved final records without simulating again.

```sh
.venv/bin/python -m scholara.evaluation summarize --input results/final-v1 --output results/reanalysis-v1
```

Bundles contain JSON/CSV records, JSON/CSV summaries and comparisons, a Markdown report, protocol copy, selected traces, and a manifest recording Python version, Git revision/dirty state, source hashes and artifact hashes. Reanalysis verifies artifact integrity and retains the original manifest. Byte-identical summary/report outputs can be compared with the original. Bundle publication uses a temporary sibling directory and rename, so failures leave no published partial bundle.
