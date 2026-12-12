# Exploratory evaluation v2: goal-first baseline

This comparison was designed after the evaluation-v1 results showed matching completion and answer counts for fixed-order and prerequisite-aware selection. It is a **post-v1 exploratory analysis**, not a replacement for the proposal's fixed-order baseline or its preserved [v1 results](../results/final-v1/report.md). The prepared lecture, eight-concept graph, approved question bank, simulator, BKT parameters, diagnostics, threshold, budget, and measured outcomes are unchanged. The simulator still uses synthetic repeatable opportunities rather than the finite learner question bank.

## Policy change and rationale

The new `goal_first` policy replaces `fixed_order` **only in the v2 comparison**. After the same one-question-per-concept diagnostics, it selects the last below-threshold concept in the required topological order. For a Naïve Bayes target, this initially directs practice to Naïve Bayes even if its prerequisites have low estimates. This deterministic baseline represents direct target practice. It deliberately ignores prerequisite eligibility, while `weakest_first` and `prerequisite_aware` retain their v1 rules. The original `fixed_order` implementation remains available and v1 artifacts are untouched.

The [machine-readable protocol](../experiments/protocol-v2.json) fixes the new disjoint pilot and final seed lists before the v2 runs. Each simulated student starts from the same hidden state and concept-indexed draws under all three v2 policies. The v2 pilot has 20 students per `r` value; final evaluation has 200 students per value. Values of `r` remain 0.25, 0.50, and 1.00. The same six metrics, paired student bootstrap method, 2,000 resamples, trace selection, and 100-answer limit are used. The new bootstrap seed is separate. Differences are policy A minus policy B; completed-only answer means describe different groups of completers.

The v2 runner saves records, summaries, comparisons, selected traces, protocol, report, and manifest in a new output directory. It verifies source and protocol hashes against the pilot freeze before a final run. Outputs are synthetic model results and do not establish an effect on real students. The baseline was selected with knowledge of v1 outcomes, so the v2 comparison is exploratory even though its own seeds and analysis settings were fixed before the v2 pilot and final run.

## Commands

Run these from the repository root, in order, with the project environment installed:

```sh
.venv/bin/python -m scholara.evaluation_v2 run --phase pilot --output results/pilot-v2
.venv/bin/python -m pytest -q
.venv/bin/python -m scholara.evaluation_v2 freeze --input results/pilot-v2 --output experiments/freeze-v2.json
.venv/bin/python -m scholara.evaluation_v2 run --phase final --output results/final-v2
```

Use new output names to repeat a run; the runner preserves existing directories. To recalculate summaries and intervals from a saved bundle without simulating students again:

```sh
.venv/bin/python -m scholara.evaluation_v2 summarize --input results/final-v2 --output results/reanalysis-v2
```

## Produced results

The [pilot](../results/pilot-v2/report.md) contains 180 sessions. It was frozen in [freeze-v2.json](../experiments/freeze-v2.json) before the 1,800-session [final run](../results/final-v2/report.md). The final comparison below uses **different v2 students** from evaluation-v1; compare v2 policies within the same `r` setting, not v1 and v2 counts as paired outcomes.

| `r` | Goal-first completed | Weakest-first completed | Prerequisite-aware completed | Goal-first mean answers | Prerequisite-aware mean answers |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0.25 | 37/200 | 70/200 | 164/200 | 96.605 | 77.570 |
| 0.50 | 111/200 | 133/200 | 176/200 | 88.265 | 74.530 |
| 1.00 | 190/200 | 190/200 | 190/200 | 69.945 | 69.945 |

At `r=0.25`, goal-first minus prerequisite-aware completion was **−63.5 percentage points** (paired bootstrap 95% interval −70.0 to −57.0); goal-first used **19.04 more answers on average**. At `r=0.50`, the completion difference was **−32.5 points** (interval −39.0 to −26.0). At `r=1.00`, all three policies had the same completion counts and mean answers. This pattern is consistent with the simulator's imposed learning penalty for practicing concepts whose direct prerequisites are not truly mastered; it does not establish a human-learning effect.

Completion is not verified understanding. At `r=0.25`, **31/37 goal-first** and **52/164 prerequisite-aware** declared completions were premature according to the simulator's hidden mastery. The [full report](../results/final-v2/report.md) includes all denominators, true-mastery fractions, and paired intervals. All 9 final artifact hashes validated, and reanalysis reproduced the five summary, comparison, and report files byte-for-byte. The test suite passed 323 tests before the pilot freeze and final run.
