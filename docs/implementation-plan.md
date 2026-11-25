# Implementation plan

## Components and responsibilities

- `bkt.py`: validate probabilities; update one estimated concept mastery from an answer; expose the prior, observation posterior, and estimate after learning. Fixed default parameters are initial mastery 0.30, guess 0.25, slip 0.10, learning 0.15, with no forgetting.
- `graph.py`: own the eight stable concept identifiers, editable prerequisite edges, graph validation, backward BFS, required sets, topological order, and direct-prerequisite eligibility at 0.90.
- `questions.py`, `session.py`, and `policies.py` (implemented): hold a finite ordered bank, estimated mastery, target, answer history, question availability, and pending selection; perform shared diagnostics; select concepts by fixed-order, weakest-first, or weakest-eligible rules. Explain choices using estimates, not claims of verified understanding.
- Later `simulator`: own hidden binary mastery and response/learning randomness. Tutor policies receive only observable answers and estimated state.
- Later `persistence`: save and resume sessions as versioned JSON.
- Later Streamlit interface: present the one prepared PDF, manually reviewed questions, answer feedback, explanations, and saved progress. The core modules remain independent of Streamlit.
- Later evaluation: run paired simulations, metrics, uncertainty intervals, and reproducible traces under frozen settings.

## Data flow in the finished application

The prepared lecture PDF and reviewed question bank provide fixed content. A user chooses a target; the graph returns its required concepts and order. The session records a diagnostic answer for each required concept, updating that concept's BKT estimate. A policy reads only estimated mastery and graph relationships to choose a concept. The session takes the next unused question for that concept. The answer updates BKT and the session's goal assessment; the interface displays feedback and the reason for selection. JSON stores resumable session state. In evaluation, the simulator supplies answers through the same session boundary while keeping its hidden mastery private; repeated runs produce metrics and paired policy comparisons.

## Runnable milestones and acceptance criteria

1. **Foundation (this milestone):** install the package; run focused BKT and graph tests; run a clearly synthetic terminal example. Zero-likelihood observations, invalid inputs, and cyclic graphs fail explicitly.
2. **Session engine and three policies (implemented):** use finite ordered question metadata and synthetic fixtures until a reviewed bank exists; complete diagnostics for every required concept; select according to fixed-order, weakest-first, or weakest-eligible rules; honor fixed tie order, 0.90 threshold, question exhaustion, pause, and 100-question limit. Tests cover policy decisions and stopping conditions; success requires all required estimated masteries at least 0.90. Run `python -m scholara.session_example` for functional demonstrations.
3. **Simulator:** sample hidden initial mastery in topological order: 0.30 only when all prerequisites are mastered, otherwise unmastered. Generate responses with 0.90/0.25 probabilities and learning with 0.15 or 0.15r for r in {0.25, 0.50, 1.00}. Tests confirm response and learning rules, repeatability, and that policy code cannot access hidden state. Simulated opportunities remain separate from the finite question bank.
4. **JSON persistence:** save, validate, and resume versioned sessions; tests verify round trips and rejected corrupt or incompatible data.
5. **Streamlit interface:** show the prepared lecture, reviewed questions, feedback, estimate-based explanations, and saved progress. Manual smoke checks cover a complete and a suspended session.
6. **Evaluation:** with separate development and final seeds, run 200 paired students per r under all three policies, sharing each student's initial state and concept-specific random streams. Use identical BKT parameters, diagnostics, required concepts, thresholds, and question budgets. Report completion within 100 questions, questions used, true mastery fraction at termination, premature completion, completed-session question counts beside non-completion counts, and paired student-level bootstrap intervals. Publish a reproduction command and example traces; limit conclusions to simulated conditions.

## Provisional graph and assumptions

The proposal names eight concepts but does not prescribe edges. The following **provisional** graph is a teaching-order hypothesis, not a reviewed map of the prepared PDF. Each arrow means the left concept is a direct prerequisite of the right concept:

```text
events → joint_probability
events → conditional_probability
joint_probability → conditional_probability
conditional_probability → independence
conditional_probability → total_probability
conditional_probability → bayes_theorem
total_probability → bayes_theorem
conditional_probability → conditional_independence
independence → conditional_independence
bayes_theorem → naive_bayes
conditional_independence → naive_bayes
```

Events and joint probability underpin conditional probability. Independence and total probability use conditional probability. Bayes' theorem uses conditional and total probability. Conditional independence extends both conditional probability and independence. Naïve Bayes uses Bayes' theorem and conditional independence. These edges are concentrated in `PROVISIONAL_EDGES` so they can be revised after reviewing the lecture and question bank.

Graph ties use the `CONCEPT_IDS` order in `graph.py`. Missing prerequisite estimates raise an error; concepts without prerequisites are eligible without estimates. The current BKT model applies the same fixed parameters to every concept and rejects an observation with zero probability under those parameters. Those are proposal-aligned modelling assumptions, not fitted or validated student behaviour.

## Session operational choices

`start_session` uses the graph's required set and deterministic topological order. One diagnostic is answered for each required concept before practice starts, even when a direct prerequisite is below 0.90. The same order and BKT update apply under all three policies; diagnostics count toward the maximum 100 answered questions. Diagnostics interrupted by missing questions or a smaller budget remain incomplete. A session does not declare success until diagnostics are complete and all required estimates meet the threshold. After an answer, success is checked before budget exhaustion, so success on the final permitted answer counts.

The bank's order chooses the first unused question for the selected concept. A pending question is returned unchanged by repeated calls and survives an in-memory pause. If the selected concept has no unused question, the session stops with `question_exhausted` and records that concept; it does not substitute a different concept. `no_eligible_concept` is an explicit stop if a policy ever has below-threshold concepts but no eligible choice. The selected policy sees only the required order, graph, threshold, and estimated mastery. It has no simulator state. Fixed-order uses topological order; equal estimates under the other policies use `CONCEPT_IDS` order. Structured explanations include phase, selected concept, estimate, rule, and direct-prerequisite estimates. Each answer record stores phase, correctness, and all three BKT values.

Question records currently contain stable IDs, concept labels, and prompts. `submit_answer` receives correctness from a caller; this milestone does not contain a reviewed answer key or learner-facing question content. The examples and tests use explicitly synthetic prompts and scripted correctness. Bank exhaustion behavior may affect later demonstrations with four reviewed questions per concept and needs review before finalizing the bank.

## Decisions requiring review before later milestones

- Confirm graph edges and stable identifier-to-lecture mappings against the permitted PDF and manually reviewed bank. Edge choices change required sets, diagnostics, and policy comparisons.
- Decide how the four reviewed questions per concept support a diagnostic plus practice. The current engine ends with `question_exhausted` if the selected concept runs out, so finite-bank sessions may stop before reaching mastery.
- Freeze policy tie handling, random stream design, and the exact point at which simulator learning is applied before final experiments. These details affect fairness and reproducibility.
