# Prepared question bank

`data/question_bank.json` contains 32 **AI-drafted questions reviewed and approved by the project owner**, four per concept, based on the prepared lecture and its assumed probability prerequisites for this project's use. Every question has four choices, a keyed answer, and an explanation. Review is recorded from the user's explicit chat confirmation as `Project owner (review confirmed in chat)`; no personal name has been inferred. See [the source mapping, answer key, and review record](question-bank-review.md). The app can now start practice with this bank. The tutor graph is now frozen as prerequisites-v1 after a separate Codex modeling review; see [the rationale](prerequisite-model.md).

The app reads only this local bank and the fixed `L9 - Bayesian Networks.pdf`. It provides no PDF processing or question generation. The bank is UTF-8 JSON with exactly these fields:

| Field | Value |
| --- | --- |
| `schema_version` | Integer `1` (independent of session-save versions). |
| `source_pdf` | `L9 - Bayesian Networks.pdf` |
| `review_status` | `unreviewed`, `reviewed`, or `synthetic` |
| `reviewed_by` | Empty unless reviewed; otherwise the human reviewer's name or documented identity. |
| `questions` | Ordered array of supplied question objects. |

Each question has exactly `identifier`, `concept`, `prompt`, `choices`, `correct_index`, and `explanation`. Identifiers must be unique nonempty strings. `concept` must be one of the eight stable identifiers in `graph.py`. `choices` is an ordered JSON array of at least two distinct nonempty strings. `correct_index` is a zero-based integer into those choices. The prompt and explanation must be nonempty. Bank order determines question order within each concept.

A reviewed bank must contain exactly four questions per concept (32 total) and an identified human reviewer. Keep status `unreviewed` while authoring and checking keys, explanations, lecture coverage, and distractors. Mark it reviewed only after actual human review. The validator checks declarations and structure; the review record documents the user's confirmation. Document lecture references and graph review before final experiments. Review status does not certify graph edges.

New sessions require a complete reviewed bank. Empty or unreviewed banks produce an explanatory empty state. Synthetic fixtures exist only in tests and always display a synthetic warning if loaded as sessions. They are structural placeholders, not study questions. No synthetic mode or generated content is offered as a substitute for reviewed content.

The core `Question` retains `metadata` mode for simulator slots and legacy examples. These records have no choices or key and cannot be graded in the app. Multiple-choice records also store `review_status` and `reviewed_by`, inherited from the bank declaration, and provide `grade(choice_index)`.
