# Final synthetic simulation evaluation

All rates are proportions. Differences are policy A minus policy B. Intervals are marginal paired-student 95% percentile intervals.

| r | Policy | Completed / N | Failures | Mean answers, all | Mean answers, completed | True mastery fraction | Premature / all | Premature / completed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.25 | fixed_order | 167/200 | 33 | 77.1600 | 72.6467 | 0.8806 | 64/200 | 64/167 |
| 0.25 | weakest_first | 74/200 | 126 | 90.8000 | 75.1351 | 0.6794 | 45/200 | 45/74 |
| 0.25 | prerequisite_aware | 167/200 | 33 | 77.1600 | 72.6467 | 0.8812 | 64/200 | 64/167 |
| 0.5 | fixed_order | 185/200 | 15 | 73.1850 | 71.0108 | 0.9150 | 80/200 | 80/185 |
| 0.5 | weakest_first | 147/200 | 53 | 81.4050 | 74.7007 | 0.8619 | 81/200 | 81/147 |
| 0.5 | prerequisite_aware | 185/200 | 15 | 73.1850 | 71.0108 | 0.9150 | 80/200 | 80/185 |
| 1.0 | fixed_order | 194/200 | 6 | 68.4800 | 67.5052 | 0.9306 | 85/200 | 85/194 |
| 1.0 | weakest_first | 194/200 | 6 | 68.4800 | 67.5052 | 0.9331 | 85/200 | 85/194 |
| 1.0 | prerequisite_aware | 194/200 | 6 | 68.4800 | 67.5052 | 0.9306 | 85/200 | 85/194 |

Completed-only means use different policy-dependent groups of students. Interpret them alongside failure counts and all-session answers. A lower answer count can accompany premature completion.

| r | A | B | Metric | Difference | Lower 95% | Upper 95% | Valid replicates |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0.25 | fixed_order | weakest_first | completion_rate | 0.4650 | 0.3950 | 0.5300 | 2000/2000 |
| 0.25 | fixed_order | weakest_first | mean_answers | -13.6400 | -15.3951 | -11.7597 | 2000/2000 |
| 0.25 | fixed_order | weakest_first | completed_mean_answers | -2.4884 | -5.5363 | 0.7783 | 2000/2000 |
| 0.25 | fixed_order | weakest_first | true_mastery_fraction | 0.2013 | 0.1719 | 0.2313 | 2000/2000 |
| 0.25 | fixed_order | weakest_first | premature_rate | 0.0950 | 0.0300 | 0.1600 | 2000/2000 |
| 0.25 | fixed_order | weakest_first | premature_given_completion | -0.2249 | -0.3225 | -0.1270 | 2000/2000 |
| 0.25 | fixed_order | prerequisite_aware | completion_rate | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 0.25 | fixed_order | prerequisite_aware | mean_answers | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 0.25 | fixed_order | prerequisite_aware | completed_mean_answers | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 0.25 | fixed_order | prerequisite_aware | true_mastery_fraction | -0.0006 | -0.0038 | 0.0031 | 2000/2000 |
| 0.25 | fixed_order | prerequisite_aware | premature_rate | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 0.25 | fixed_order | prerequisite_aware | premature_given_completion | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 0.25 | weakest_first | prerequisite_aware | completion_rate | -0.4650 | -0.5300 | -0.3950 | 2000/2000 |
| 0.25 | weakest_first | prerequisite_aware | mean_answers | 13.6400 | 11.7597 | 15.3951 | 2000/2000 |
| 0.25 | weakest_first | prerequisite_aware | completed_mean_answers | 2.4884 | -0.7783 | 5.5363 | 2000/2000 |
| 0.25 | weakest_first | prerequisite_aware | true_mastery_fraction | -0.2019 | -0.2306 | -0.1725 | 2000/2000 |
| 0.25 | weakest_first | prerequisite_aware | premature_rate | -0.0950 | -0.1600 | -0.0300 | 2000/2000 |
| 0.25 | weakest_first | prerequisite_aware | premature_given_completion | 0.2249 | 0.1270 | 0.3225 | 2000/2000 |
| 0.5 | fixed_order | weakest_first | completion_rate | 0.1900 | 0.1350 | 0.2450 | 2000/2000 |
| 0.5 | fixed_order | weakest_first | mean_answers | -8.2200 | -9.6204 | -6.7649 | 2000/2000 |
| 0.5 | fixed_order | weakest_first | completed_mean_answers | -3.6899 | -5.4440 | -1.9920 | 2000/2000 |
| 0.5 | fixed_order | weakest_first | true_mastery_fraction | 0.0531 | 0.0356 | 0.0719 | 2000/2000 |
| 0.5 | fixed_order | weakest_first | premature_rate | -0.0050 | -0.0500 | 0.0350 | 2000/2000 |
| 0.5 | fixed_order | weakest_first | premature_given_completion | -0.1186 | -0.1699 | -0.0707 | 2000/2000 |
| 0.5 | fixed_order | prerequisite_aware | completion_rate | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 0.5 | fixed_order | prerequisite_aware | mean_answers | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 0.5 | fixed_order | prerequisite_aware | completed_mean_answers | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 0.5 | fixed_order | prerequisite_aware | true_mastery_fraction | 0.0000 | -0.0019 | 0.0019 | 2000/2000 |
| 0.5 | fixed_order | prerequisite_aware | premature_rate | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 0.5 | fixed_order | prerequisite_aware | premature_given_completion | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 0.5 | weakest_first | prerequisite_aware | completion_rate | -0.1900 | -0.2450 | -0.1350 | 2000/2000 |
| 0.5 | weakest_first | prerequisite_aware | mean_answers | 8.2200 | 6.7649 | 9.6204 | 2000/2000 |
| 0.5 | weakest_first | prerequisite_aware | completed_mean_answers | 3.6899 | 1.9920 | 5.4440 | 2000/2000 |
| 0.5 | weakest_first | prerequisite_aware | true_mastery_fraction | -0.0531 | -0.0713 | -0.0356 | 2000/2000 |
| 0.5 | weakest_first | prerequisite_aware | premature_rate | 0.0050 | -0.0350 | 0.0500 | 2000/2000 |
| 0.5 | weakest_first | prerequisite_aware | premature_given_completion | 0.1186 | 0.0707 | 0.1699 | 2000/2000 |
| 1.0 | fixed_order | weakest_first | completion_rate | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 1.0 | fixed_order | weakest_first | mean_answers | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 1.0 | fixed_order | weakest_first | completed_mean_answers | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 1.0 | fixed_order | weakest_first | true_mastery_fraction | -0.0025 | -0.0056 | 0.0000 | 2000/2000 |
| 1.0 | fixed_order | weakest_first | premature_rate | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 1.0 | fixed_order | weakest_first | premature_given_completion | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 1.0 | fixed_order | prerequisite_aware | completion_rate | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 1.0 | fixed_order | prerequisite_aware | mean_answers | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 1.0 | fixed_order | prerequisite_aware | completed_mean_answers | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 1.0 | fixed_order | prerequisite_aware | true_mastery_fraction | 0.0000 | -0.0019 | 0.0019 | 2000/2000 |
| 1.0 | fixed_order | prerequisite_aware | premature_rate | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 1.0 | fixed_order | prerequisite_aware | premature_given_completion | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 1.0 | weakest_first | prerequisite_aware | completion_rate | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 1.0 | weakest_first | prerequisite_aware | mean_answers | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 1.0 | weakest_first | prerequisite_aware | completed_mean_answers | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 1.0 | weakest_first | prerequisite_aware | true_mastery_fraction | 0.0025 | 0.0006 | 0.0050 | 2000/2000 |
| 1.0 | weakest_first | prerequisite_aware | premature_rate | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 1.0 | weakest_first | prerequisite_aware | premature_given_completion | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |

Undefined conditional estimates are JSON null and blank CSV cells. Intervals require a defined point estimate and at least 95% valid resamples. Intervals have no multiple-comparison adjustment.

Traces select the smallest seed within each outcome category for each policy and r. A null record means the category was absent. Trace hidden states are evaluator-only.

These outcomes describe the specified synthetic environment. Initialization remains prerequisite-structured even at r=1. Parameters and prerequisite relationships are assumptions. Human learning benefits require separate evidence.
