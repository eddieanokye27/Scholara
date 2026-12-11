# AI-drafted question bank: user review recorded

The user requested this one-off draft after the interface milestone. `data/question_bank.json` contains 32 AI-drafted multiple-choice questions, four per proposal concept. The user then stated: “i reviewed the bank and it looks good to me”. Based on that confirmation, its status is now **reviewed**, and `reviewed_by` identifies **Project owner (review confirmed in chat)**. No personal name was supplied, so none has been inferred. The AI-drafted origin remains documented. The app's reviewed-content gate is satisfied without changing its rules.

This records the project owner's approval of the question bank. It does not claim independent expert validation, calibrated difficulty, a review of the tutor prerequisite graph, or completion of a more detailed audit than the user described. The source notes and limitations below remain available for future refinement.

The source is the local `L9 - Bayesian Networks.pdf`, COMP 3106 lecture slides credited on PDF page 1 to Zinovi Rabinovich, based on the AIMA slide pack and prior presentations. References below use **one-based physical PDF pages**, not any inconsistent printed slide numbers. The file contains 41 PDF pages.

## Coverage and source mapping

| Question IDs | Coverage | PDF references and limitations |
| --- | --- | --- |
| `events-01`–`events-02` | Events as outcome sets; disjoint values of one variable | Page 10 supplies eatery categories. Event sets/mutual exclusivity are prerequisite refreshers rather than explicitly taught slide topics. |
| `events-03`–`events-04` | Complements within exhaustive domains and conditional tables | Page 10 supplies the two Travel values; page 34 explicitly gives Boolean complements. |
| `joint_probability-01`–`joint_probability-02` | Joint versus conditional probability; multiplication rule | Pages 12–13. |
| `joint_probability-03` | Marginalize a joint table | Page 9 and pages 19–24. |
| `joint_probability-04` | Three-variable chain rule without conditional-independence assumptions | Pages 6 and 13. |
| `conditional_probability-01`–`conditional_probability-03` | Evidence/query distinction, ratio, reverse conditioning | Pages 11, 19, and 4 respectively. |
| `conditional_probability-04` | Zero-probability evidence boundary | Prerequisite extension of the denominator on pages 4 and 19; not explicitly taught in these slides. |
| `independence-01`–`independence-04` | Product criterion, numerical test, distinction from exclusivity, effect of conditioning | Supplementary prerequisite refreshers. Pages 6 and 12 motivate factorization; pages 36–39 discuss dependent variables. Ordinary independence is not a standalone topic in this lecture. |
| `total_probability-01`–`total_probability-03` | Weighted evidence sums under a partition | Page 4. Item 03 uses the actual lunch-example values on pages 3–4. |
| `total_probability-04` | Total probability while retaining evidence | Page 9. |
| `bayes_theorem-01`–`bayes_theorem-04` | Bayes formula, full evidence denominator, base rates, normalization | Pages 4 and 6. |
| `conditional_independence-01`–`conditional_independence-03` | Conditional invariance, factorization, failure of the assumption | Pages 6, 9, and 14. |
| `conditional_independence-04` | Conditional independence in a three-node common-cause network | Pages 10–14. |
| `naive_bayes-01`–`naive_bayes-04` | Full conditional feature factorization, class scores, posterior normalization, argmax | Pages 6–8. |

Prompts and explanations are drafted for this bank, not copied as lecture exercises. Most numerical exercises use original illustrative probabilities. The two-category and three-category scenarios are self-contained, with positive evidence wherever a posterior is requested. The conditional-zero question explicitly asks about the ordinary discrete ratio definition. Item `joint_probability-03` uses the same joint slice implied by the lecture values used in `total_probability-03`; the reviewer should consider whether this overlap is desirable.

## Scientific assumptions requiring attention

- This lecture concentrates on Bayesian networks and inference and assumes some of the proposal's eight prerequisite concepts. The project owner approved the current bank, including its prerequisite refreshers. Assumed background is still not explicitly taught slide content; supplementary notes may help a future demonstration.
- The Bayesian-network edges in the questions concern dependence among random variables. They are not the tutor's prerequisite edges between concepts. A subsequent Codex modeling review froze the tutor graph as prerequisites-v1 with the same 11 edges; see [the rationale](prerequisite-model.md). This is content-based justification rather than empirical validation.
- The first item for each concept is conceptual and will be its diagnostic under current bank ordering. Later items include computations and applications. The user approved the bank, but difficulty has not been calibrated or independently evaluated.
- Naïve Bayes questions assume full conditional factorization of the observed features given each class. No smoothing or parameter estimation is assessed. Numerical questions state their needed assumptions locally.
- Each item has four choices, with eight keyed answers in each position across the bank. Choices stay fixed; the app does not shuffle them. Four items per concept may still exhaust before the mastery estimate reaches 0.90. The existing exhaustion rule is unchanged.
- Automated checks confirm structure, coverage, grading consistency, and exact arithmetic for numerical keys. They do not establish that every distractor is pedagogically suitable or constitute manual review or experimental evidence.

## Review record and remaining checks

- [x] Project owner reported reviewing the bank and approved it in chat.
- [x] Recorded reviewer identity as the project owner and changed status to reviewed; no question text or answer key changed in this step.
- [ ] Calibrate difficulty and assess finite-bank exhaustion in demonstrations; user approval is not a measured calibration result.
- [x] Codex completed a separate source-based modeling review and froze prerequisites-v1 on 2026-12-09 at the project owner's request. This is not empirical validation or an additional human review.

## Answer key for reviewer convenience

Within each row, letters correspond to items 01, 02, 03, and 04. A/B/C/D correspond to indices 0/1/2/3 in JSON.

| Concept | 01 | 02 | 03 | 04 |
| --- | --- | --- | --- | --- |
| events | B | D | A | C |
| joint_probability | C | A | D | B |
| conditional_probability | D | B | C | A |
| independence | A | C | B | D |
| total_probability | B | A | D | C |
| bayes_theorem | C | D | A | B |
| conditional_independence | A | B | D | C |
| naive_bayes | D | C | B | A |
