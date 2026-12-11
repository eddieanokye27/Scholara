# Pilot synthetic simulation evaluation

All rates are proportions. Differences are policy A minus policy B. Intervals are marginal paired-student 95% percentile intervals.

| r | Policy | Completed / N | Failures | Mean answers, all | Mean answers, completed | True mastery fraction | Premature / all | Premature / completed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.25 | fixed_order | 12/20 | 8 | 81.9000 | 69.8333 | 0.8562 | 3/20 | 3/12 |
| 0.25 | weakest_first | 5/20 | 15 | 93.3500 | 73.4000 | 0.6188 | 3/20 | 3/5 |
| 0.25 | prerequisite_aware | 12/20 | 8 | 81.9000 | 69.8333 | 0.8562 | 3/20 | 3/12 |
| 0.5 | fixed_order | 17/20 | 3 | 78.3500 | 74.5294 | 0.9187 | 8/20 | 8/17 |
| 0.5 | weakest_first | 12/20 | 8 | 87.7000 | 79.5000 | 0.7688 | 6/20 | 6/12 |
| 0.5 | prerequisite_aware | 17/20 | 3 | 78.3500 | 74.5294 | 0.9187 | 8/20 | 8/17 |
| 1.0 | fixed_order | 18/20 | 2 | 70.5500 | 67.2778 | 0.9375 | 6/20 | 6/18 |
| 1.0 | weakest_first | 18/20 | 2 | 70.5500 | 67.2778 | 0.9437 | 6/20 | 6/18 |
| 1.0 | prerequisite_aware | 18/20 | 2 | 70.5500 | 67.2778 | 0.9375 | 6/20 | 6/18 |

Completed-only means use different policy-dependent groups of students. Interpret them alongside failure counts and all-session answers. A lower answer count can accompany premature completion.

| r | A | B | Metric | Difference | Lower 95% | Upper 95% | Valid replicates |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0.25 | fixed_order | weakest_first | completion_rate | 0.3500 | 0.1500 | 0.5500 | 2000/2000 |
| 0.25 | fixed_order | weakest_first | mean_answers | -11.4500 | -18.2013 | -5.3987 | 2000/2000 |
| 0.25 | fixed_order | weakest_first | completed_mean_answers | -3.5667 | -12.9250 | 7.7545 | 1997/2000 |
| 0.25 | fixed_order | weakest_first | true_mastery_fraction | 0.2375 | 0.1312 | 0.3500 | 2000/2000 |
| 0.25 | fixed_order | weakest_first | premature_rate | 0.0000 | -0.1500 | 0.1500 | 2000/2000 |
| 0.25 | fixed_order | weakest_first | premature_given_completion | -0.3500 | -0.8000 | 0.0586 | 1997/2000 |
| 0.25 | fixed_order | prerequisite_aware | completion_rate | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 0.25 | fixed_order | prerequisite_aware | mean_answers | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 0.25 | fixed_order | prerequisite_aware | completed_mean_answers | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 0.25 | fixed_order | prerequisite_aware | true_mastery_fraction | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 0.25 | fixed_order | prerequisite_aware | premature_rate | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 0.25 | fixed_order | prerequisite_aware | premature_given_completion | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 0.25 | weakest_first | prerequisite_aware | completion_rate | -0.3500 | -0.5500 | -0.1500 | 2000/2000 |
| 0.25 | weakest_first | prerequisite_aware | mean_answers | 11.4500 | 5.3987 | 18.2012 | 2000/2000 |
| 0.25 | weakest_first | prerequisite_aware | completed_mean_answers | 3.5667 | -7.7545 | 12.9250 | 1997/2000 |
| 0.25 | weakest_first | prerequisite_aware | true_mastery_fraction | -0.2375 | -0.3500 | -0.1312 | 2000/2000 |
| 0.25 | weakest_first | prerequisite_aware | premature_rate | 0.0000 | -0.1500 | 0.1500 | 2000/2000 |
| 0.25 | weakest_first | prerequisite_aware | premature_given_completion | 0.3500 | -0.0586 | 0.8000 | 1997/2000 |
| 0.5 | fixed_order | weakest_first | completion_rate | 0.2500 | 0.1000 | 0.4500 | 2000/2000 |
| 0.5 | fixed_order | weakest_first | mean_answers | -9.3500 | -15.2000 | -4.2000 | 2000/2000 |
| 0.5 | fixed_order | weakest_first | completed_mean_answers | -4.9706 | -12.0733 | 2.4932 | 2000/2000 |
| 0.5 | fixed_order | weakest_first | true_mastery_fraction | 0.1500 | 0.0563 | 0.2562 | 2000/2000 |
| 0.5 | fixed_order | weakest_first | premature_rate | 0.1000 | -0.1012 | 0.3500 | 2000/2000 |
| 0.5 | fixed_order | weakest_first | premature_given_completion | -0.0294 | -0.2932 | 0.2375 | 2000/2000 |
| 0.5 | fixed_order | prerequisite_aware | completion_rate | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 0.5 | fixed_order | prerequisite_aware | mean_answers | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 0.5 | fixed_order | prerequisite_aware | completed_mean_answers | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 0.5 | fixed_order | prerequisite_aware | true_mastery_fraction | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 0.5 | fixed_order | prerequisite_aware | premature_rate | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 0.5 | fixed_order | prerequisite_aware | premature_given_completion | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 0.5 | weakest_first | prerequisite_aware | completion_rate | -0.2500 | -0.4500 | -0.1000 | 2000/2000 |
| 0.5 | weakest_first | prerequisite_aware | mean_answers | 9.3500 | 4.2000 | 15.2000 | 2000/2000 |
| 0.5 | weakest_first | prerequisite_aware | completed_mean_answers | 4.9706 | -2.4932 | 12.0733 | 2000/2000 |
| 0.5 | weakest_first | prerequisite_aware | true_mastery_fraction | -0.1500 | -0.2562 | -0.0563 | 2000/2000 |
| 0.5 | weakest_first | prerequisite_aware | premature_rate | -0.1000 | -0.3500 | 0.1012 | 2000/2000 |
| 0.5 | weakest_first | prerequisite_aware | premature_given_completion | 0.0294 | -0.2375 | 0.2932 | 2000/2000 |
| 1.0 | fixed_order | weakest_first | completion_rate | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 1.0 | fixed_order | weakest_first | mean_answers | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 1.0 | fixed_order | weakest_first | completed_mean_answers | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 1.0 | fixed_order | weakest_first | true_mastery_fraction | -0.0062 | -0.0188 | 0.0000 | 2000/2000 |
| 1.0 | fixed_order | weakest_first | premature_rate | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 1.0 | fixed_order | weakest_first | premature_given_completion | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 1.0 | fixed_order | prerequisite_aware | completion_rate | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 1.0 | fixed_order | prerequisite_aware | mean_answers | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 1.0 | fixed_order | prerequisite_aware | completed_mean_answers | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 1.0 | fixed_order | prerequisite_aware | true_mastery_fraction | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 1.0 | fixed_order | prerequisite_aware | premature_rate | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 1.0 | fixed_order | prerequisite_aware | premature_given_completion | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 1.0 | weakest_first | prerequisite_aware | completion_rate | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 1.0 | weakest_first | prerequisite_aware | mean_answers | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 1.0 | weakest_first | prerequisite_aware | completed_mean_answers | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 1.0 | weakest_first | prerequisite_aware | true_mastery_fraction | 0.0062 | 0.0000 | 0.0188 | 2000/2000 |
| 1.0 | weakest_first | prerequisite_aware | premature_rate | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |
| 1.0 | weakest_first | prerequisite_aware | premature_given_completion | 0.0000 | 0.0000 | 0.0000 | 2000/2000 |

Undefined conditional estimates are JSON null and blank CSV cells. Intervals require a defined point estimate and at least 95% valid resamples. Intervals have no multiple-comparison adjustment.

Traces select the smallest seed within each outcome category for each policy and r. A null record means the category was absent. Trace hidden states are evaluator-only.

These outcomes describe the specified synthetic environment. Initialization remains prerequisite-structured even at r=1. Parameters and prerequisite relationships are assumptions. Human learning benefits require separate evidence.
