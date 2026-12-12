"""Finite question metadata and manually supplied multiple-choice content."""

from dataclasses import dataclass

from scholara.graph import CONCEPT_IDS


@dataclass(frozen=True)
class Question:
    identifier: str
    concept: str
    prompt: str
    choices: tuple[str, ...] = ()
    correct_index: int | None = None
    explanation: str = ""
    review_status: str = "metadata"
    reviewed_by: str = ""

    # Unpack question object with detailed feedback logs
    def __post_init__(self) -> None:
        if not isinstance(self.identifier, str) or not self.identifier.strip():
            raise ValueError("question identifier must be a nonempty string")
        if self.concept not in CONCEPT_IDS:
            raise ValueError("question has an unknown concept identifier")
        if not isinstance(self.prompt, str) or not self.prompt.strip():
            raise ValueError("question prompt must be a nonempty string")
        if not isinstance(self.choices, (list, tuple)):
            raise TypeError("choices must be a list or tuple")
        object.__setattr__(self, "choices", tuple(self.choices))
        if self.review_status not in ("metadata", "unreviewed", "synthetic", "reviewed"):
            raise ValueError("unknown review status")
        if not isinstance(self.explanation, str) or not isinstance(self.reviewed_by, str):
            raise TypeError("explanation and reviewed_by must be strings")
        if self.review_status == "metadata":
            if self.choices or self.correct_index is not None or self.explanation or self.reviewed_by:
                raise ValueError("metadata questions cannot contain an answer key or review claim")
        else:
            if len(self.choices) < 2 or any(not isinstance(choice, str) or not choice.strip() for choice in self.choices):
                raise ValueError("multiple-choice questions need at least two nonempty choices")
            if len(set(choice.strip() for choice in self.choices)) != len(self.choices):
                raise ValueError("choices must be unique")
            if type(self.correct_index) is not int or not 0 <= self.correct_index < len(self.choices):
                raise ValueError("correct_index must identify a choice")
            if not self.explanation.strip():
                raise ValueError("multiple-choice questions need an explanation")
            if self.review_status == "reviewed" and not self.reviewed_by.strip():
                raise ValueError("reviewed content needs a named human reviewer")
            if self.review_status != "reviewed" and self.reviewed_by:
                raise ValueError("unreviewed content cannot claim a reviewer")

    def grade(self, choice_index: int) -> bool:
        if self.review_status == "metadata":
            raise ValueError("metadata question has no answer key")
        if type(choice_index) is not int or not 0 <= choice_index < len(self.choices):
            raise ValueError("select a valid answer choice")
        return choice_index == self.correct_index


@dataclass(frozen=True)
class QuestionBank:
    questions: tuple[Question, ...]

    def __post_init__(self) -> None:
        questions = tuple(self.questions)
        if any(not isinstance(question, Question) for question in questions):
            raise TypeError("question bank must contain Question instances")
        identifiers = [question.identifier for question in questions]
        if len(identifiers) != len(set(identifiers)):
            raise ValueError("question identifiers must be unique")
        object.__setattr__(self, "questions", questions)

    def first_unused(self, concept: str, presented_ids: set[str]) -> Question | None:
        for question in self.questions:
            if question.concept == concept and question.identifier not in presented_ids:
                return question
        return None
