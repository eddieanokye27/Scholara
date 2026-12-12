<div class="coverpage">
<div class="cover-meta">COMP 3106<br>Project Report · 11 December 2026</div>
<div class="cover-main"><div class="cover-eyebrow">Research project report</div><h1>Scholara: Explainable Adaptive Practice Through Bayesian Knowledge Tracing and Prerequisite-Aware Planning</h1><p>A controlled study of question selection, simulated learning, and false mastery declarations</p></div>
<div class="cover-bottom"><h2>Group members</h2><table class="roster"><tr><th>Member</th><th>Student number</th></tr><tr><td>Daniel Miller</td><td>101337610</td></tr><tr><td>Eddie Anokye</td><td>101220561</td></tr><tr><td>Mohamed Bouslama</td><td>101317196</td></tr></table><h2>Statement of contributions</h2><p>All three members made significant and approximately equal contributions to every aspect of the project: formulation, literature review, concept and question-bank design, BKT and policy implementation, interface and persistence, simulation, testing, evaluation, interpretation, and writing. We worked collaboratively in person, primarily at one computer in the library. A division by independently owned modules would misrepresent that shared work.</p></div>
</div>

<div class="frontpage"><h2>Abstract</h2><p>Scholara combines per-concept Bayesian knowledge tracing with a manually specified prerequisite graph to choose and explain practice questions. We compared prerequisite-aware selection with fixed-order and weakest-first policies in a frozen, paired simulation of 200 students at each of three prerequisite-learning settings. Under the strongest prerequisite penalty, prerequisite aware completed 167 of 200 sessions versus 74 for weakest first, with higher final hidden mastery; fixed order matched prerequisite aware on completion and answer count. Yet 64 of 167 prerequisite-aware completions were premature because at least one required hidden concept remained unmastered. The application demonstrates reviewed practice content and saved progress, while the experiment uses separate synthetic opportunities. These results characterize the stated simulator and graph, not learning gains in people.</p><h2>Table of contents</h2><div class="toc"><div><span>1. Introduction</span><span>3</span></div><div class="toc-sub"><span>Background and motivation · Related work · Objectives</span><span>3</span></div><div><span>2. Methods</span><span>3</span></div><div class="toc-sub"><span>Environment · BKT · Policies · Simulation and validation</span><span>3–5</span></div><div><span>3. Results</span><span>5</span></div><div class="toc-sub"><span>Quantitative results · Reliability · Qualitative traces</span><span>5–7</span></div><div><span>4. Discussion</span><span>7</span></div><div><span>5. Conclusion</span><span>8</span></div><div><span>6. References</span><span>8</span></div><div><span>7. Implementation link</span><span>8</span></div></div></div>

## 1. Introduction

### 1.1 Background and motivation

A fixed quiz presents the same sequence to students with different preparation. In a probability lecture, a student who struggles with Naïve Bayes may need practice with Bayes' theorem or conditional independence first. An adaptive tutor must infer what the student knows from uncertain answers, decide which concept to practise, and explain its choice. A correct answer can reflect a guess; an incorrect answer can reflect a slip. Thus raw accuracy is an inadequate state estimate.

### 1.2 Related prior work

Corbett and Anderson's knowledge tracing model estimates changing latent skill mastery from observed performance and uses those estimates for individualized practice [1]. Scholara adopts the interpretable binary-state BKT form, including guess, slip, and learning probabilities. Desmarais and Baker survey broader learner and skill models [2]; their account motivates stating exactly which observations and assumptions support a mastery estimate. Yudelson et al. show that student-specific BKT parameters can improve prediction [3], while Pardos and Heffernan model item difficulty explicitly [4]. Scholara has no human response logs from which to fit either refinement. Its shared, fixed parameters therefore define an experimental model, not calibrated student probabilities.

Prerequisite structure is also a modeling choice. Brunskill studies estimating prerequisite relations from noisy observations [5], and Käser et al. use dynamic Bayesian networks to represent relationships among skills jointly [6]. Scholara instead keeps eight independent BKT estimates and places its manually documented graph in the *selection policy* and simulator. This separates a small, inspectable planning rule from the learner model, but means a prerequisite response supplies no direct Bayesian evidence about another concept. Deep knowledge tracing offers a more flexible sequence model [7], but would require data and reduce the direct interpretability useful for this scoped comparison. Unlike studies that learn a graph or fit a predictive model, this project asks how three fixed policies behave under the same declared graph and simulator.

### 1.3 Objectives and contribution

Scholara studies whether a prerequisite-aware question-selection rule improves practice outcomes under a specified model of learning. It combines Bayesian knowledge tracing (BKT) for eight concept-wise mastery estimates with a directed prerequisite graph and a goal-based selection policy. Its objectives were to (1) implement a transparent probabilistic learner model, (2) select questions using estimated prerequisite mastery, (3) compare that rule fairly with fixed-order and weakest-first policies, and (4) demonstrate feedback and saved progress in a small local application. The central evaluation question is: **When does prerequisite-aware selection improve completion, answer use, and actual simulated mastery, and when can its mastery declarations be wrong?**

The contribution is the controlled comparison and its treatment of false completion, rather than a new tracing algorithm. One prepared lecture and a human-approved, AI-drafted question bank support a demonstrable interface. A separate synthetic learner simulator makes policy comparisons reproducible; it cannot establish an effect on human learning.

## 2. Methods

### 2.1 Task environment and content

The prepared input is a 41-page COMP 3106 lecture PDF on Bayesian networks and inference. The eight concepts are events, joint probability, conditional probability, independence, total probability, Bayes' theorem, conditional independence, and Naïve Bayes. The target in the experiment is Naïve Bayes, for which all eight concepts are required. The frozen directed acyclic graph has 11 edges; `A → B` means the tutor requires estimated mastery of `A` before *practice* on `B`. This is a graph of instructional concepts, distinct from the Bayesian network of random variables in the lecture. Its direct-parent sets are: joint probability `{events}`; conditional probability `{events, joint probability}`; independence and total probability each `{conditional probability}`; Bayes' theorem `{conditional probability, total probability}`; conditional independence `{conditional probability, independence}`; and Naïve Bayes `{Bayes' theorem, conditional independence}`. Backward breadth-first traversal finds a target's ancestors, and topological sorting determines a stable diagnostic and fixed-policy order. The graph was reviewed against the lecture and bank, then frozen before final evaluation. It is a content-informed teaching assumption, not an empirically validated prerequisite map.

The local demonstration bank contains 32 four-choice items, four per concept, with keyed answers and explanations. An AI assistant drafted them, and the project owner reported reviewing and approving the bank. Some prerequisite refreshers extend beyond topics explicitly taught in the lecture. The bank has no independent difficulty calibration. The Streamlit interface shows the selected question, the reason for its choice, feedback, and an estimated-mastery walkthrough; it saves tutor sessions as JSON. It does not expose simulator hidden mastery. Because four items per concept can run out, the finite-bank app can stop at question exhaustion. The experiment uses separate, repeatable *synthetic opportunities* with no question text; it never treats bank items as simulated student responses.

### 2.2 Bayesian learner model

For each concept, BKT holds `p = P(mastered)` before an answer. With guess probability `g`, slip probability `s`, and learning probability `T`, the observation posterior is

<div class="equation">q<sub>correct</sub> = p(1 − s) / [p(1 − s) + (1 − p)g], &nbsp;&nbsp; q<sub>incorrect</sub> = ps / [ps + (1 − p)(1 − g)].</div>

The next-question estimate applies the learning transition `p_next = q + (1 − q)T`; there is no forgetting. Every concept starts at `p = 0.30`, with `g = 0.25`, `s = 0.10`, and `T = 0.15`. These values are fixed assumptions from the project specification, not fitted parameters. For example, a correct first answer updates `0.30` to observation posterior `0.607`, then to `0.666` after the learning adjustment. An incorrect first answer yields `0.054` then `0.196`. The interface labels these values as estimates, not verified understanding.

### 2.3 Policies, goal, and stopping

Every policy first gives one diagnostic opportunity for each required concept in topological order. Diagnostics update BKT, can teach the simulated student, consume the answer budget, and bypass prerequisite eligibility. Thereafter each policy selects one below-threshold concept:

| Policy | Practice selection rule |
| --- | --- |
| Fixed order | First below-threshold concept in fixed topological order. |
| Weakest first | Lowest estimated mastery, regardless of prerequisites. |
| Prerequisite aware | Lowest estimated mastery whose *direct* prerequisite estimates are all at least 0.90. |

Ties follow the graph's fixed concept order. Declared success requires completed diagnostics and estimated mastery at least `0.90` for the target and **all** required ancestors. A 100-answer budget ends an unfinished synthetic session without declaring success; success on answer 100 takes precedence. The app can also pause or exhaust its finite question bank. All policies use the same BKT parameters, diagnostics, goal, threshold, and budget. The proposed policy's explanation connects the selected concept to its estimate and prerequisite status.

### 2.4 Synthetic student and experimental protocol

The evaluator maintains hidden binary mastery for each concept. Initial states are sampled in topological order: a concept starts mastered with probability `0.30` if all its direct parents are mastered, otherwise it starts unmastered. A mastered concept answers correctly with probability `0.90`; an unmastered one does so with probability `0.25`. After an opportunity, an unmastered concept becomes mastered with probability `0.15` when its direct parents are truly mastered and `0.15r` otherwise. The multiplier `r` is `0.25`, `0.50`, or `1.00`, representing strong, moderate, or absent *learning-rate* penalty. At `r = 1`, initial mastery still depends on prerequisites. Only the practiced concept can change, and mastery is never forgotten. The tutor receives only answer correctness; hidden states and transitions remain evaluator-only.

The version-1 protocol was fixed before final outcomes. A disjoint 20-student pilot preceded 200 final students per `r`, each run under all three policies: `200 × 3 × 3 = 1,800` final sessions. Each student's initial state and concept-indexed response and learning draws are reused across policies, so a change in concept interleaving cannot shift another concept's random stream. Policies can still induce different responses after their hidden states diverge. The same fixed graph and target are used throughout. Figure 1 shows the information boundary: the policy sees correctness and estimates, while the evaluator retains hidden mastery. Implementation checks cover BKT arithmetic, graph acyclicity, policy eligibility, stopping, persistence, and paired simulation behavior. The final run was made after the pilot and test checks; its manifest preserves source and artifact hashes.

The outcomes are (i) declared completion within 100 answers, (ii) mean answers over *all* sessions, (iii) mean answers among declared completions, (iv) mean fraction of truly mastered required concepts at termination, (v) premature completions divided by all students, and (vi) premature completions divided by declared completions. Premature means the tutor declared success while at least one required hidden concept was unmastered after the final learning transition. For each `r`, policy differences and marginal 95% percentile intervals use 2,000 paired student-level bootstrap resamples. Intervals have no multiple-comparison adjustment. Completed-only means compare different policy-dependent subsets and must be interpreted with failure counts.

<figure><div class="boundary"><div class="box hidden">Simulator<br>hidden mastery</div><div class="arrow">→</div><div class="box">Correct / incorrect answer</div><div class="arrow">→</div><div class="box">Tutor BKT estimates<br>and policy choice</div><div class="box hidden">Evaluator-only<br>outcome record</div><div class="arrow">←</div><div class="box hidden">Hidden learning transition</div><div class="arrow">←</div><div class="box">Selected concept<br>and feedback</div></div><figcaption><strong>Figure 1.</strong> Simulation and tutor information flow. The tutor's saved JSON contains practice state; hidden mastery and transitions stay in evaluator records.</figcaption></figure>

## 3. Results

### 3.1 Quantitative comparison

Table 1 gives the full planned comparison, and Figure 2 shows its sensitivity pattern. When missing prerequisites strongly reduced the simulator's learning rate (`r = 0.25`), prerequisite aware and fixed order each completed 167 of 200 sessions; weakest first completed 74. At `r = 0.50`, the counts were 185, 185, and 147. At `r = 1.00`, all three completed 194. The two prerequisite-respecting policies' completion flags and answer counts matched for *every paired student* at all three settings. Thus the planned experiment provides no completion or answer-efficiency advantage for prerequisite aware over fixed order.

| `r` | Policy | Completed / 200 | Mean answers, all | Mean answers, completed | Final hidden mastery |
| --- | --- | ---: | ---: | ---: | ---: |
| 0.25 | Fixed order | 167 | 77.16 | 72.65 | 88.06% |
| 0.25 | Weakest first | 74 | 90.80 | 75.14 | 67.94% |
| 0.25 | Prerequisite aware | 167 | 77.16 | 72.65 | 88.12% |
| 0.50 | Fixed order | 185 | 73.19 | 71.01 | 91.50% |
| 0.50 | Weakest first | 147 | 81.41 | 74.70 | 86.19% |
| 0.50 | Prerequisite aware | 185 | 73.19 | 71.01 | 91.50% |
| 1.00 | Fixed order | 194 | 68.48 | 67.51 | 93.06% |
| 1.00 | Weakest first | 194 | 68.48 | 67.51 | 93.31% |
| 1.00 | Prerequisite aware | 194 | 68.48 | 67.51 | 93.06% |

<div class="small"><strong>Table 1.</strong> Final v1 session outcomes. “Completed” includes premature declarations. All unfinished sessions reached the 100-answer budget; repeatable synthetic opportunities prevented question exhaustion.</div>

<figure><img src="figures/v1_outcomes.png" alt="Line charts of tutor completion and final hidden mastery across r values for all three policies."><figcaption><strong>Figure 2.</strong> Final version-1 synthetic evaluation. Each point is 200 sessions. The fixed-order and prerequisite-aware completion lines coincide; hidden-mastery means differ slightly at some settings. Completion is the tutor's declaration, while hidden mastery is evaluator-only.</figcaption></figure>

Relative to weakest first, prerequisite aware increased completion by **46.5 percentage points** at `r = 0.25` (paired 95% interval `[39.5, 53.0]`), used **13.64 fewer answers** on average over all students (`[−15.40, −11.76]`), and increased final hidden mastery by **20.19 points** (`[17.25, 23.06]`). At `r = 0.50`, the corresponding differences were **+19.0 points** in completion (`[13.5, 24.5]`), **−8.22 answers** (`[−9.62, −6.76]`), and **+5.31 points** in hidden mastery (`[3.56, 7.13]`). At `r = 1.00`, completion and answer use were identical across policies; weakest first had a small 0.25-point higher mean hidden mastery than prerequisite aware, arising only in budget-exhausted sessions. These intervals describe sampling variability in the stipulated synthetic population, not human-learning uncertainty.

### 3.2 Reliability of completion

| `r` | Policy | Premature / all 200 | Premature / completed |
| --- | --- | ---: | ---: |
| 0.25 | Fixed order | 64 (32.0%) | 64/167 (38.3%) |
| 0.25 | Weakest first | 45 (22.5%) | 45/74 (60.8%) |
| 0.25 | Prerequisite aware | 64 (32.0%) | 64/167 (38.3%) |
| 0.50 | Fixed order | 80 (40.0%) | 80/185 (43.2%) |
| 0.50 | Weakest first | 81 (40.5%) | 81/147 (55.1%) |
| 0.50 | Prerequisite aware | 80 (40.0%) | 80/185 (43.2%) |
| 1.00 | Fixed order | 85 (42.5%) | 85/194 (43.8%) |
| 1.00 | Weakest first | 85 (42.5%) | 85/194 (43.8%) |
| 1.00 | Prerequisite aware | 85 (42.5%) | 85/194 (43.8%) |

<div class="small"><strong>Table 2.</strong> False declarations have two useful denominators. A policy that declares success more often can have more premature cases per initial cohort while a *smaller share of its completions* is premature.</div>

At `r = 0.25`, prerequisite aware's 64 premature declarations exceed weakest first's 45 per 200 students, yet its conditional premature proportion is lower: `64/167 = 38.3%` versus `45/74 = 60.8%`. The paired difference in the conditional proportion is **−22.49 points** (`[−32.25, −12.70]`). Therefore completion alone overstates reliable attainment. Guessing, slips, assumed BKT parameters, and a finite threshold can let estimates reach 0.90 while hidden mastery remains incomplete.

### 3.3 Qualitative results

The trace-selection rule chose the lowest seed in each outcome category, rather than hand-picking a success. Table 3 follows three prerequisite-aware sessions at the strong-penalty setting. These cases show what the aggregate rates conceal: the same tutor stopping rule can correspond to verified simulator mastery, a false declaration, or budget exhaustion.

| Seed and outcome at `r = 0.25` | Observed sequence and evaluator state |
| --- | --- |
| `202612100001` · true completion, 64 answers | All eight concepts began unmastered. A correct first events diagnostic moved the estimate from `0.30` to `0.666`; later practice raised it above threshold. The final Naïve Bayes estimate reached `0.953`, and all eight hidden concepts were mastered. |
| `202612100002` · premature completion, 85 answers | The final three Naïve Bayes responses were correct, raising its estimate to `0.953`. Hidden Naïve Bayes mastery was still false: only `7/8` required concepts were truly mastered. |
| `202612100014` · budget exhausted, 100 answers | Repeated incorrect Naïve Bayes responses left its estimate at `0.175`; conditional independence and Naïve Bayes remained unmastered, yielding `6/8` hidden mastery. |

<div class="small"><strong>Table 3.</strong> Predeclared selected traces. Hidden states are evaluator-only; the tutor and interface see answers and estimated mastery.</div>

The first trace also provides a concrete check of the two-stage BKT calculation. The second shows that a run of correct answers can cross the decision threshold without a hidden learning transition; the tutor must therefore say “estimated mastery.” The third illustrates the distinct `budget_exhausted` stopping condition, which never counts as success. In the learner interface, the selection explanation and BKT walkthrough expose the policy's estimate and prerequisite reasoning; the hidden columns in Table 3 are unavailable to that interface.

## 4. Discussion

### 4.1 Interpretation and implications

The stated objectives were met at the level this project can test: Scholara implements BKT, an explainable prerequisite policy, two planned baselines, a local practice interface, JSON progress, and a reproducible paired simulation. Under the simulator's strong and moderate prerequisite penalties, prerequisite aware completed more sessions with fewer all-session answers and higher hidden mastery than weakest first. The result is conditional on the environment's built-in assumption that unmet prerequisites slow learning. It does not show that the policy causes better outcomes for real students.

The fixed-order tie is especially important. In this graph, reaching prerequisite thresholds in topological order was already sufficient to match prerequisite aware on completion and answer use. The two policies can choose different eligible branches, yet no paired student differed on completion or total answer count. They differed slightly in hidden mastery in a few budget failures. A plausible mechanism is that, with no forgetting and concept-specific random streams, completing each prerequisite before its dependents can preserve the opportunities needed per concept; the 100-answer cutoff can leave different branches partly practiced. This is an interpretation of the observed simulation, not a proven general property of prerequisite graphs. The practical implication is to test a simple prerequisite-respecting baseline before attributing an efficiency gain to a more selective policy.

### 4.2 Limitations

The graph is content-informed but not learned or independently validated from student data; the lecture assumes some prerequisite concepts, and the question bank was approved by its owner without difficulty calibration. BKT uses fixed probabilities, binary independent concept states, no forgetting, and a 0.90 decision threshold that often declares success before hidden mastery is complete. The simulator explicitly encodes prerequisite-dependent learning, permits one concept to change per opportunity, and has no real student responses. At `r = 1`, only the learning-rate penalty disappears; initial mastery remains graph-structured. There is one lecture, one target, 200 sampled students per setting, and a 100-answer cutoff. Synthetic repeatable opportunities do not test finite-bank exhaustion or the interface's pedagogical effect. The bootstrap intervals are marginal and do not adjust for multiple comparisons. Neither a model estimate nor a simulator's hidden state is evidence of durable understanding by a person.

### 4.3 Future work

The next evaluation should obtain consented human practice and post-test data, calibrate BKT and item difficulty on a development split, and measure retention and transfer rather than only immediate correctness. It should compare graph variants specified before examining their results and use a larger, independently reviewed bank. Human policy comparisons should preserve equal budgets and report completion, post-test learning, and false declarations where an independent assessment is available. These changes address the present model's parameter, graph, content, and external-validity limits.

## 5. Conclusion

Scholara demonstrates an explainable adaptive-practice system and a controlled way to evaluate its decisions. In 1,800 frozen synthetic v1 sessions, prerequisite-aware selection improved completion and hidden mastery over weakest-first selection when missing prerequisites slowed learning, but matched fixed order on completion and answer use. At `r = 1`, the completion and answer-count differences disappeared. Many tutor declarations were premature, including `64/167` prerequisite-aware completions under the strongest penalty. The project therefore supports a narrow conclusion about this graph, simulator, and stopping rule: prerequisite restrictions can matter, but this particular selection rule did not outperform a fixed prerequisite order, and estimated mastery requires independent validation before it is treated as learning.

## 6. References

<div class="refs">

[1] A. T. Corbett and J. R. Anderson, “Knowledge tracing: Modeling the acquisition of procedural knowledge,” *User Modeling and User-Adapted Interaction*, vol. 4, pp. 253–278, 1995. [Paper](https://perso.liris.cnrs.fr/pierre-antoine.champin/2014/m2iade-ia2/_static/893CorbettAnderson1995.pdf).

[2] M. C. Desmarais and R. S. Baker, “A review of recent advances in learner and skill modeling in intelligent learning environments,” *User Modeling and User-Adapted Interaction*, vol. 22, pp. 9–38, 2012. [Paper](https://link.springer.com/content/pdf/10.1007/s11257-011-9106-8.pdf).

[3] M. V. Yudelson, K. R. Koedinger, and G. J. Gordon, “Individualized Bayesian knowledge tracing models,” in *Artificial Intelligence in Education*, 2013. [Paper](https://www.cs.cmu.edu/~ggordon/yudelson-koedinger-gordon-individualized-bayesian-knowledge-tracing.pdf).

[4] Z. A. Pardos and N. T. Heffernan, “KT-IDEM: Introducing item difficulty to the knowledge tracing model,” in *User Modeling, Adaptation and Personalization*, pp. 243–254, 2011. [Paper](https://web.cs.wpi.edu/~nth/pubs_and_grants/papers/2011/UMAP/Pardos%20Introducing%20Item%20Difficulty.pdf).

[5] E. Brunskill, “Estimating prerequisite structure from noisy data,” in *Proceedings of the 4th International Conference on Educational Data Mining*, 2011. [Paper](https://educationaldatamining.org/EDM2011/wp-content/uploads/proc/edm2011_paper9_short_Brunskill.pdf).

[6] T. Käser, S. Klingler, A. G. Schwing, and M. Gross, “Dynamic Bayesian networks for student modeling,” *IEEE Transactions on Learning Technologies*, vol. 10, no. 4, pp. 450–462, 2017. [Paper](https://cgl.ethz.ch/Downloads/Publications/Papers/2017/Kae17a/Kae17a.pdf).

[7] C. Piech et al., “Deep knowledge tracing,” in *Advances in Neural Information Processing Systems*, 2015. [Paper](https://proceedings.neurips.cc/paper/2015/file/bac9162b47c56fc8a4d2a519803d51b3-Paper.pdf).

</div>

## 7. Implementation link

[Scholara repository](https://github.com/eddieanokye27/Scholara) · The linked repository contains the Streamlit application and core BKT, graph, policy, and simulator implementation. The frozen protocol and final v1 records, summaries, comparisons, selected traces, and manifest used here are in the local project workspace under `experiments/protocol-v1.json` and `results/final-v1/`.
