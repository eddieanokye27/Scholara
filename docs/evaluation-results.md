# Final simulation findings

The frozen evaluation-v1 protocol produced 1,800 final synthetic sessions with Python 3.13.5. There were 200 paired student seeds at each of three r settings, each evaluated under all three policies. The preceding development pilot used 20 disjoint seeds and 180 sessions. The full test suite passed 291 tests before the final run.

## Observed outcomes

| r | Policy | Completion | Mean answers, all | Mean answers, completed | True mastery | Premature / all | Premature / completed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0.25 | fixed_order | 167/200 (83.5%) | 77.16 | 72.65 | 88.06% | 64/200 (32.0%) | 64/167 (38.3%) |
| 0.25 | weakest_first | 74/200 (37.0%) | 90.80 | 75.14 | 67.94% | 45/200 (22.5%) | 45/74 (60.8%) |
| 0.25 | prerequisite_aware | 167/200 (83.5%) | 77.16 | 72.65 | 88.12% | 64/200 (32.0%) | 64/167 (38.3%) |
| 0.50 | fixed_order | 185/200 (92.5%) | 73.19 | 71.01 | 91.50% | 80/200 (40.0%) | 80/185 (43.2%) |
| 0.50 | weakest_first | 147/200 (73.5%) | 81.41 | 74.70 | 86.19% | 81/200 (40.5%) | 81/147 (55.1%) |
| 0.50 | prerequisite_aware | 185/200 (92.5%) | 73.19 | 71.01 | 91.50% | 80/200 (40.0%) | 80/185 (43.2%) |
| 1.00 | fixed_order | 194/200 (97.0%) | 68.48 | 67.51 | 93.06% | 85/200 (42.5%) | 85/194 (43.8%) |
| 1.00 | weakest_first | 194/200 (97.0%) | 68.48 | 67.51 | 93.31% | 85/200 (42.5%) | 85/194 (43.8%) |
| 1.00 | prerequisite_aware | 194/200 (97.0%) | 68.48 | 67.51 | 93.06% | 85/200 (42.5%) | 85/194 (43.8%) |

All 293 non-completed sessions stopped at the 100-answer budget. The repeatable opportunities prevented question exhaustion. The remaining 1,507 sessions met the tutor stopping rule. Completed-session means include premature completions.

## Paired comparisons

The table below expresses prerequisite-aware minus weakest-first. Rate and mastery differences are percentage points. Positive completion and mastery differences favor prerequisite-aware; negative answer differences indicate fewer answers. These are 95% marginal percentile intervals from 2,000 paired student bootstrap resamples.

| r | Metric | Difference | 95% interval |
| --- | --- | --- | --- |
| 0.25 | completion_rate | +46.50 | [+39.50, +53.00] |
| 0.25 | mean_answers | -13.64 | [-15.40, -11.76] |
| 0.25 | true_mastery_fraction | +20.19 | [+17.25, +23.06] |
| 0.25 | premature_rate | +9.50 | [+3.00, +16.00] |
| 0.25 | premature_given_completion | -22.49 | [-32.25, -12.70] |
| 0.50 | completion_rate | +19.00 | [+13.50, +24.50] |
| 0.50 | mean_answers | -8.22 | [-9.62, -6.76] |
| 0.50 | true_mastery_fraction | +5.31 | [+3.56, +7.13] |
| 0.50 | premature_rate | -0.50 | [-5.00, +3.50] |
| 0.50 | premature_given_completion | -11.86 | [-16.99, -7.07] |
| 1.00 | completion_rate | -0.00 | [-0.00, -0.00] |
| 1.00 | mean_answers | -0.00 | [-0.00, -0.00] |
| 1.00 | true_mastery_fraction | -0.25 | [-0.50, -0.06] |
| 1.00 | premature_rate | -0.00 | [-0.00, -0.00] |
| 1.00 | premature_given_completion | -0.00 | [-0.00, -0.00] |

The full report preserves all three pairwise comparisons and all six metrics. Every comparison had 2,000 defined resamples. Intervals have no multiple-comparison adjustment.

## Interpretation and failures

Under the assumed prerequisite learning penalties, prerequisite-aware completed more sessions and had higher final true mastery than weakest-first. At r=1 all three policies had identical paired completion flags and answer counts. Weakest-first had a small higher mean true mastery fraction at r=1, a difference of 0.25 percentage points; the differing hidden fractions occurred only in budget-exhausted sessions.

Fixed-order and prerequisite-aware had identical completion flags, question counts and premature flags for every paired student at all three r settings. Their true mastery fractions differed for seven budget failures at r=0.25 and two budget failures at each of r=0.50 and r=1.00. These observations provide no completion or answer-count advantage over fixed-order in this experiment.

A mechanistic explanation is that both policies complete prerequisite estimates before practicing their dependents, and concepts at threshold are no longer selected. With no forgetting, per-concept random streams and unchanged parent states after a parent finishes practice, rearranging eligible branches can preserve the number of opportunities each concept needs. The 100-answer cutoff can leave different branches partially practiced. This is an interpretation of this model and the observed traces.

Higher completion alone can include more false mastery declarations. At r=0.25 prerequisite-aware had 64 premature completions versus 45 for weakest-first, but also 167 completions versus 74. Among declared completions, the premature proportions were 38.3% and 60.8%, respectively. Both denominators are needed. Across r, prerequisite-aware premature proportions among completions ranged from 38.3% to 43.8%. Guessing, slips and assumed BKT parameters allow estimates to cross 0.90 while hidden mastery is incomplete.

Completed-only answer means compare different groups under each policy. All-session means include the failures at 100 answers. Neither alone measures reliable learning efficiency.

## Predeclared example traces

For every r and policy, traces select the lowest seed for true completion, premature completion and budget exhaustion. For prerequisite-aware at r=0.25 the selected examples are the following.

| Seed | Outcome | Answers | Final hidden mastery |
| --- | --- | --- | --- |
| 202612100001 | True completion | 64 | 8/8 |
| 202612100002 | Premature completion | 85 | 7/8; naive_bayes unmastered |
| 202612100014 | Budget exhausted | 100 | 6/8; conditional_independence and naive_bayes unmastered |

The traces file contains all 27 predeclared examples with each answer, BKT update and hidden learning transition. Hidden values belong to the evaluator and are absent from the learner interface and policy inputs.

## Artifacts and limits

See [the full final report](../results/final-v1/report.md), [per-session records](../results/final-v1/records.csv), [comparisons](../results/final-v1/comparisons.csv), [traces](../results/final-v1/traces.json), [protocol](evaluation-protocol.md) and [freeze record](../experiments/freeze-v1.json). The manifest includes Python version, Git revision, dirty-worktree flag, source hashes and artifact hashes. The source hashes identify the actual uncommitted implementation used for this run.

This study uses assumed parameters, a frozen instructional graph and a single target. The simulator encodes prerequisite effects. At r=1 its initialization still follows the graph. The uncertainty intervals describe sampling variability in this simulated population under these assumptions. These outcomes support conclusions about this model; human learning effectiveness requires separate evidence.

Reanalysis reproduced seven record/summary/report artifacts byte-for-byte. A second full 1,800-session run reproduced all nine deterministic artifacts, including traces and the protocol copy.

Remaining work includes the project report, presentation, live demonstrations and any separately scoped evaluation visualization. The existing learner interface continues to show tutor session data.
