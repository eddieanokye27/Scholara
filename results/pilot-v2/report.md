# Pilot synthetic simulation evaluation — evaluation-v2 exploratory

Goal-first replaces fixed-order in this separately versioned comparison. The baseline was chosen after evaluation-v1 outcomes were known; these results do not supersede that experiment.

All rates are proportions. Differences are policy A minus policy B. Intervals are marginal paired-student 95% percentile intervals.

| r | Policy | Completed / N | Failures | Mean answers, all | Mean answers, completed | True mastery fraction | Premature / all | Premature / completed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.25 | goal_first | 5/20 | 15 | 93.8500 | 75.4000 | 0.5500 | 3/20 | 3/5 |
| 0.25 | weakest_first | 11/20 | 9 | 88.6000 | 79.2727 | 0.7438 | 5/20 | 5/11 |
| 0.25 | prerequisite_aware | 18/20 | 2 | 73.4000 | 70.4444 | 0.9250 | 5/20 | 5/18 |
| 0.5 | goal_first | 12/20 | 8 | 85.9500 | 76.5833 | 0.8250 | 7/20 | 7/12 |
| 0.5 | weakest_first | 17/20 | 3 | 78.1000 | 74.2353 | 0.8875 | 7/20 | 7/17 |
| 0.5 | prerequisite_aware | 20/20 | 0 | 67.2500 | 67.2500 | 0.9563 | 7/20 | 7/20 |
| 1.0 | goal_first | 20/20 | 0 | 66.5500 | 66.5500 | 0.9563 | 7/20 | 7/20 |
| 1.0 | weakest_first | 20/20 | 0 | 66.5500 | 66.5500 | 0.9563 | 7/20 | 7/20 |
| 1.0 | prerequisite_aware | 20/20 | 0 | 66.5500 | 66.5500 | 0.9563 | 7/20 | 7/20 |

Completed-only means use different policy-dependent groups of students. Interpret them alongside failure counts and all-session answers. A lower answer count can accompany premature completion.

| r | A | B | Metric | Difference | Lower 95% | Upper 95% | Valid replicates |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0.25 | goal_first | weakest_first | completion_rate | -0.3000 | -0.5000 | -0.1000 | 2000/2000 |
| 0.25 | goal_first | weakest_first | mean_answers | 5.2500 | 1.9500 | 9.8500 | 2000/2000 |
| 0.25 | goal_first | weakest_first | completed_mean_answers | -3.8727 | -12.6646 | 2.8542 | 1991/2000 |
| 0.25 | goal_first | weakest_first | true_mastery_fraction | -0.1937 | -0.3000 | -0.1000 | 2000/2000 |
| 0.25 | goal_first | weakest_first | premature_rate | -0.1000 | -0.2500 | 0.0000 | 2000/2000 |
| 0.25 | goal_first | weakest_first | premature_given_completion | 0.1455 | -0.2324 | 0.5744 | 1991/2000 |
| 0.25 | goal_first | prerequisite_aware | completion_rate | -0.6500 | -0.8500 | -0.4500 | 2000/2000 |
| 0.25 | goal_first | prerequisite_aware | mean_answers | 20.4500 | 14.4000 | 26.9512 | 2000/2000 |
| 0.25 | goal_first | prerequisite_aware | completed_mean_answers | 4.9556 | -4.5556 | 12.9422 | 1991/2000 |
| 0.25 | goal_first | prerequisite_aware | true_mastery_fraction | -0.3750 | -0.4938 | -0.2562 | 2000/2000 |
| 0.25 | goal_first | prerequisite_aware | premature_rate | -0.1000 | -0.2500 | 0.0000 | 2000/2000 |
| 0.25 | goal_first | prerequisite_aware | premature_given_completion | 0.3222 | -0.1111 | 0.7778 | 1991/2000 |
| 0.25 | weakest_first | prerequisite_aware | completion_rate | -0.3500 | -0.5500 | -0.1500 | 2000/2000 |
| 0.25 | weakest_first | prerequisite_aware | mean_answers | 15.2000 | 10.0487 | 21.4000 | 2000/2000 |
| 0.25 | weakest_first | prerequisite_aware | completed_mean_answers | 8.8283 | 1.0077 | 15.9907 | 2000/2000 |
| 0.25 | weakest_first | prerequisite_aware | true_mastery_fraction | -0.1813 | -0.2938 | -0.0813 | 2000/2000 |
| 0.25 | weakest_first | prerequisite_aware | premature_rate | 0.0000 | -0.1500 | 0.1500 | 2000/2000 |
| 0.25 | weakest_first | prerequisite_aware | premature_given_completion | 0.1768 | -0.0288 | 0.4286 | 2000/2000 |
| 0.5 | goal_first | weakest_first | completion_rate | -0.2500 | -0.4500 | -0.1000 | 2000/2000 |
| 0.5 | goal_first | weakest_first | mean_answers | 7.8500 | 3.4488 | 13.2500 | 2000/2000 |
| 0.5 | goal_first | weakest_first | completed_mean_answers | 2.3480 | -2.0260 | 7.2219 | 2000/2000 |
| 0.5 | goal_first | weakest_first | true_mastery_fraction | -0.0625 | -0.1125 | -0.0188 | 2000/2000 |
| 0.5 | goal_first | weakest_first | premature_rate | 0.0000 | -0.1500 | 0.1500 | 2000/2000 |
| 0.5 | goal_first | weakest_first | premature_given_completion | 0.1716 | -0.0196 | 0.4018 | 2000/2000 |
| 0.5 | goal_first | prerequisite_aware | completion_rate | -0.4000 | -0.6500 | -0.2000 | 2000/2000 |
| 0.5 | goal_first | prerequisite_aware | mean_answers | 18.7000 | 12.7487 | 25.3512 | 2000/2000 |
| 0.5 | goal_first | prerequisite_aware | completed_mean_answers | 9.3333 | 2.7143 | 16.1446 | 2000/2000 |
| 0.5 | goal_first | prerequisite_aware | true_mastery_fraction | -0.1313 | -0.2250 | -0.0500 | 2000/2000 |
| 0.5 | goal_first | prerequisite_aware | premature_rate | 0.0000 | -0.1500 | 0.1500 | 2000/2000 |
| 0.5 | goal_first | prerequisite_aware | premature_given_completion | 0.2333 | 0.0346 | 0.4667 | 2000/2000 |
| 0.5 | weakest_first | prerequisite_aware | completion_rate | -0.1500 | -0.3000 | 0.0000 | 2000/2000 |
| 0.5 | weakest_first | prerequisite_aware | mean_answers | 10.8500 | 6.3000 | 16.3000 | 2000/2000 |
| 0.5 | weakest_first | prerequisite_aware | completed_mean_answers | 6.9853 | 2.7383 | 11.1755 | 2000/2000 |
| 0.5 | weakest_first | prerequisite_aware | true_mastery_fraction | -0.0688 | -0.1312 | -0.0188 | 2000/2000 |
| 0.5 | weakest_first | prerequisite_aware | premature_rate | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 0.5 | weakest_first | prerequisite_aware | premature_given_completion | 0.0618 | 0.0000 | 0.1615 | 2000/2000 |
| 1.0 | goal_first | weakest_first | completion_rate | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 1.0 | goal_first | weakest_first | mean_answers | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 1.0 | goal_first | weakest_first | completed_mean_answers | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 1.0 | goal_first | weakest_first | true_mastery_fraction | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 1.0 | goal_first | weakest_first | premature_rate | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 1.0 | goal_first | weakest_first | premature_given_completion | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 1.0 | goal_first | prerequisite_aware | completion_rate | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 1.0 | goal_first | prerequisite_aware | mean_answers | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 1.0 | goal_first | prerequisite_aware | completed_mean_answers | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 1.0 | goal_first | prerequisite_aware | true_mastery_fraction | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 1.0 | goal_first | prerequisite_aware | premature_rate | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 1.0 | goal_first | prerequisite_aware | premature_given_completion | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 1.0 | weakest_first | prerequisite_aware | completion_rate | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 1.0 | weakest_first | prerequisite_aware | mean_answers | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 1.0 | weakest_first | prerequisite_aware | completed_mean_answers | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 1.0 | weakest_first | prerequisite_aware | true_mastery_fraction | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 1.0 | weakest_first | prerequisite_aware | premature_rate | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 1.0 | weakest_first | prerequisite_aware | premature_given_completion | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |

Undefined conditional estimates are JSON null and blank CSV cells. Intervals require a defined point estimate and at least 95% valid resamples. Intervals have no multiple-comparison adjustment.

Traces select the smallest seed within each outcome category for each policy and r. A null record means the category was absent. Trace hidden states are evaluator-only.

These outcomes describe the specified synthetic environment. Initialization remains prerequisite-structured even at r=1. Parameters and prerequisite relationships are assumptions. Human learning benefits require separate evidence.
