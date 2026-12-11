"""Read the one manually maintained lecture question bank; no generation."""

import json
from pathlib import Path

from scholara.graph import CONCEPT_IDS
from scholara.questions import Question, QuestionBank


LECTURE_FILENAME = "L9 - Bayesian Networks.pdf"

# Ensure content uniqeness
def _unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate content field: {key}")
        result[key] = value
    return result

# load the questions from lecture pdf
def load_question_bank(path: str | Path) -> QuestionBank:
    """Validate supplied content. A reviewed bank must contain four items per concept."""
    data = json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=_unique)
    fields = {"schema_version", "source_pdf", "review_status", "reviewed_by", "questions"}
    if type(data) is not dict or set(data) != fields:
        raise ValueError("question bank has missing or unexpected fields")
    if type(data["schema_version"]) is not int or data["schema_version"] != 1:
        raise ValueError("unsupported question-bank schema version")
    if data["source_pdf"] != LECTURE_FILENAME:
        raise ValueError("question bank must reference the prepared lecture")
    status, reviewer = data["review_status"], data["reviewed_by"]
    if status not in ("unreviewed", "reviewed", "synthetic") or type(reviewer) is not str:
        raise ValueError("invalid content review declaration")
    if (status == "reviewed") != bool(reviewer.strip()):
        raise ValueError("only reviewed content must name its human reviewer")
    if type(data["questions"]) is not list:
        raise ValueError("questions must be an array")
    questions = []
    for item in data["questions"]:
        if type(item) is not dict or set(item) != {
            "identifier", "concept", "prompt", "choices", "correct_index", "explanation",
        }:
            raise ValueError("question has missing or unexpected fields")
        if type(item["choices"]) is not list:
            raise ValueError("JSON choices must be an array")
        questions.append(Question(**item, review_status=status, reviewed_by=reviewer))
    bank = QuestionBank(tuple(questions))
    if status == "reviewed" and any(sum(q.concept == concept for q in questions) != 4 for concept in CONCEPT_IDS):
        raise ValueError("reviewed bank requires four questions for each of the eight concepts")
    return bank
