# Final synthetic simulation evaluation — evaluation-v2 exploratory

Goal-first replaces fixed-order in this separately versioned comparison. The baseline was chosen after evaluation-v1 outcomes were known; these results do not supersede that experiment.

All rates are proportions. Differences are policy A minus policy B. Intervals are marginal paired-student 95% percentile intervals.

| r | Policy | Completed / N | Failures | Mean answers, all | Mean answers, completed | True mastery fraction | Premature / all | Premature / completed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.25 | goal_first | 37/200 | 163 | 96.6050 | 81.6486 | 0.4994 | 31/200 | 31/37 |
| 0.25 | weakest_first | 70/200 | 130 | 91.7000 | 76.2857 | 0.6569 | 40/200 | 40/70 |
| 0.25 | prerequisite_aware | 164/200 | 36 | 77.5700 | 72.6463 | 0.8856 | 52/200 | 52/164 |
| 0.5 | goal_first | 111/200 | 89 | 88.2650 | 78.8559 | 0.7812 | 66/200 | 66/111 |
| 0.5 | weakest_first | 133/200 | 67 | 83.0200 | 74.4662 | 0.8475 | 65/200 | 65/133 |
| 0.5 | prerequisite_aware | 176/200 | 24 | 74.5300 | 71.0568 | 0.9169 | 60/200 | 60/176 |
| 1.0 | goal_first | 190/200 | 10 | 69.9450 | 68.3632 | 0.9394 | 67/200 | 67/190 |
| 1.0 | weakest_first | 190/200 | 10 | 69.9450 | 68.3632 | 0.9413 | 67/200 | 67/190 |
| 1.0 | prerequisite_aware | 190/200 | 10 | 69.9450 | 68.3632 | 0.9375 | 67/200 | 67/190 |

Completed-only means use different policy-dependent groups of students. Interpret them alongside failure counts and all-session answers. A lower answer count can accompany premature completion.

| r | A | B | Metric | Difference | Lower 95% | Upper 95% | Valid replicates |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0.25 | goal_first | weakest_first | completion_rate | -0.1650 | -0.2150 | -0.1150 | 2000/2000 |
| 0.25 | goal_first | weakest_first | mean_answers | 4.9050 | 3.5247 | 6.4300 | 2000/2000 |
| 0.25 | goal_first | weakest_first | completed_mean_answers | 5.3629 | 0.9787 | 9.4041 | 2000/2000 |
| 0.25 | goal_first | weakest_first | true_mastery_fraction | -0.1575 | -0.1888 | -0.1269 | 2000/2000 |
| 0.25 | goal_first | weakest_first | premature_rate | -0.0450 | -0.0950 | 0.0050 | 2000/2000 |
| 0.25 | goal_first | weakest_first | premature_given_completion | 0.2664 | 0.1391 | 0.3985 | 2000/2000 |
| 0.25 | goal_first | prerequisite_aware | completion_rate | -0.6350 | -0.7000 | -0.5700 | 2000/2000 |
| 0.25 | goal_first | prerequisite_aware | mean_answers | 19.0350 | 17.1292 | 21.1252 | 2000/2000 |
| 0.25 | goal_first | prerequisite_aware | completed_mean_answers | 9.0023 | 3.8840 | 13.5725 | 2000/2000 |
| 0.25 | goal_first | prerequisite_aware | true_mastery_fraction | -0.3862 | -0.4225 | -0.3488 | 2000/2000 |
| 0.25 | goal_first | prerequisite_aware | premature_rate | -0.1050 | -0.1700 | -0.0449 | 2000/2000 |
| 0.25 | goal_first | prerequisite_aware | premature_given_completion | 0.5208 | 0.3950 | 0.6394 | 2000/2000 |
| 0.25 | weakest_first | prerequisite_aware | completion_rate | -0.4700 | -0.5400 | -0.4000 | 2000/2000 |
| 0.25 | weakest_first | prerequisite_aware | mean_answers | 14.1300 | 12.3548 | 16.0459 | 2000/2000 |
| 0.25 | weakest_first | prerequisite_aware | completed_mean_answers | 3.6394 | 0.1415 | 6.9392 | 2000/2000 |
| 0.25 | weakest_first | prerequisite_aware | true_mastery_fraction | -0.2288 | -0.2650 | -0.1950 | 2000/2000 |
| 0.25 | weakest_first | prerequisite_aware | premature_rate | -0.0600 | -0.1150 | -0.0050 | 2000/2000 |
| 0.25 | weakest_first | prerequisite_aware | premature_given_completion | 0.2544 | 0.1567 | 0.3502 | 2000/2000 |
| 0.5 | goal_first | weakest_first | completion_rate | -0.1100 | -0.1550 | -0.0700 | 2000/2000 |
| 0.5 | goal_first | weakest_first | mean_answers | 5.2450 | 3.9499 | 6.6200 | 2000/2000 |
| 0.5 | goal_first | weakest_first | completed_mean_answers | 4.3897 | 2.4633 | 6.2212 | 2000/2000 |
| 0.5 | goal_first | weakest_first | true_mastery_fraction | -0.0663 | -0.0844 | -0.0500 | 2000/2000 |
| 0.5 | goal_first | weakest_first | premature_rate | 0.0050 | -0.0400 | 0.0550 | 2000/2000 |
| 0.5 | goal_first | weakest_first | premature_given_completion | 0.1059 | 0.0443 | 0.1718 | 2000/2000 |
| 0.5 | goal_first | prerequisite_aware | completion_rate | -0.3250 | -0.3900 | -0.2600 | 2000/2000 |
| 0.5 | goal_first | prerequisite_aware | mean_answers | 13.7350 | 12.0299 | 15.5001 | 2000/2000 |
| 0.5 | goal_first | prerequisite_aware | completed_mean_answers | 7.7990 | 5.2854 | 10.3767 | 2000/2000 |
| 0.5 | goal_first | prerequisite_aware | true_mastery_fraction | -0.1356 | -0.1600 | -0.1125 | 2000/2000 |
| 0.5 | goal_first | prerequisite_aware | premature_rate | 0.0300 | -0.0300 | 0.0950 | 2000/2000 |
| 0.5 | goal_first | prerequisite_aware | premature_given_completion | 0.2537 | 0.1774 | 0.3349 | 2000/2000 |
| 0.5 | weakest_first | prerequisite_aware | completion_rate | -0.2150 | -0.2700 | -0.1600 | 2000/2000 |
| 0.5 | weakest_first | prerequisite_aware | mean_answers | 8.4900 | 7.0846 | 10.0001 | 2000/2000 |
| 0.5 | weakest_first | prerequisite_aware | completed_mean_answers | 3.4093 | 1.4849 | 5.3001 | 2000/2000 |
| 0.5 | weakest_first | prerequisite_aware | true_mastery_fraction | -0.0694 | -0.0900 | -0.0506 | 2000/2000 |
| 0.5 | weakest_first | prerequisite_aware | premature_rate | 0.0250 | -0.0200 | 0.0700 | 2000/2000 |
| 0.5 | weakest_first | prerequisite_aware | premature_given_completion | 0.1478 | 0.0924 | 0.2076 | 2000/2000 |
| 1.0 | goal_first | weakest_first | completion_rate | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 1.0 | goal_first | weakest_first | mean_answers | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 1.0 | goal_first | weakest_first | completed_mean_answers | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 1.0 | goal_first | weakest_first | true_mastery_fraction | -0.0019 | -0.0044 | 0.0000 | 2000/2000 |
| 1.0 | goal_first | weakest_first | premature_rate | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 1.0 | goal_first | weakest_first | premature_given_completion | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 1.0 | goal_first | prerequisite_aware | completion_rate | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 1.0 | goal_first | prerequisite_aware | mean_answers | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 1.0 | goal_first | prerequisite_aware | completed_mean_answers | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 1.0 | goal_first | prerequisite_aware | true_mastery_fraction | 0.0019 | -0.0012 | 0.0056 | 2000/2000 |
| 1.0 | goal_first | prerequisite_aware | premature_rate | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 1.0 | goal_first | prerequisite_aware | premature_given_completion | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 1.0 | weakest_first | prerequisite_aware | completion_rate | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 1.0 | weakest_first | prerequisite_aware | mean_answers | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 1.0 | weakest_first | prerequisite_aware | completed_mean_answers | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 1.0 | weakest_first | prerequisite_aware | true_mastery_fraction | 0.0038 | 0.0006 | 0.0075 | 2000/2000 |
| 1.0 | weakest_first | prerequisite_aware | premature_rate | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 1.0 | weakest_first | prerequisite_aware | premature_given_completion | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |

Undefined conditional estimates are JSON null and blank CSV cells. Intervals require a defined point estimate and at least 95% valid resamples. Intervals have no multiple-comparison adjustment.

Traces select the smallest seed within each outcome category for each policy and r. A null record means the category was absent. Trace hidden states are evaluator-only.

These outcomes describe the specified synthetic environment. Initialization remains prerequisite-structured even at r=1. Parameters and prerequisite relationships are assumptions. Human learning benefits require separate evidence.
