import json

import pytest

from scholara.content import LECTURE_FILENAME, load_question_bank
from scholara.questions import Question


def synthetic_question(**changes):
    fields = dict(identifier="synthetic-ui-1", concept="events", prompt="Synthetic UI fixture",
                  choices=("Placeholder A", "Placeholder B"), correct_index=0,
                  explanation="Synthetic test explanation; not study material.", review_status="synthetic")
    fields.update(changes)
    return Question(**fields)


def test_grading_and_metadata_separation():
    question = synthetic_question()
    assert question.grade(0) is True
    assert question.grade(1) is False
    for invalid in (None, True, -1, 2, "0"):
        with pytest.raises(ValueError):
            question.grade(invalid)
    with pytest.raises(ValueError, match="no answer key"):
        Question("metadata", "events", "Metadata placeholder").grade(0)


@pytest.mark.parametrize("changes", [
    {"choices": ()}, {"choices": ("A", "A")}, {"choices": ("", "B")},
    {"correct_index": True}, {"correct_index": 2}, {"explanation": ""},
    {"review_status": "reviewed"}, {"reviewed_by": "unexpected claim"},
    {"review_status": "metadata"}, {"review_status": "unknown"},
])
def test_invalid_question_content(changes):
    with pytest.raises((TypeError, ValueError)):
        synthetic_question(**changes)


def content_document():
    return dict(schema_version=1, source_pdf=LECTURE_FILENAME, review_status="synthetic", reviewed_by="",
                questions=[dict(identifier="synthetic-1", concept="events", prompt="Synthetic fixture",
                                choices=["Placeholder A", "Placeholder B"], correct_index=0,
                                explanation="Synthetic test explanation.")])


def test_load_synthetic_bank_retains_label(tmp_path):
    path = tmp_path / "bank.json"
    path.write_text(json.dumps(content_document()))
    bank = load_question_bank(path)
    assert bank.questions[0].review_status == "synthetic"
    assert bank.questions[0].grade(0)


@pytest.mark.parametrize("kind", ["duplicate", "source", "reviewer", "incomplete_reviewed", "missing", "choices", "version"])
def test_bank_validation(tmp_path, kind):
    document = content_document()
    if kind == "duplicate":
        document["questions"] *= 2
    elif kind == "source":
        document["source_pdf"] = "other.pdf"
    elif kind == "reviewer":
        document["review_status"] = "reviewed"
    elif kind == "incomplete_reviewed":
        document.update(review_status="reviewed", reviewed_by="Synthetic review-declaration validator fixture")
    elif kind == "missing":
        del document["questions"][0]["correct_index"]
    elif kind == "choices":
        document["questions"][0]["choices"] = "AB"
    else:
        document["schema_version"] = True
    path = tmp_path / "bank.json"
    path.write_text(json.dumps(document))
    with pytest.raises((TypeError, ValueError)):
        load_question_bank(path)
