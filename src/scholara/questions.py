"""Finite question metadata; no lecture content or answer keys yet."""

from dataclasses import dataclass

from scholara.graph import CONCEPT_IDS


@dataclass(frozen=True)
class Question:
    identifier: str
    concept: str
    prompt: str

    def __post_init__(self) -> None:
        if not isinstance(self.identifier, str) or not self.identifier.strip():
            raise ValueError("question identifier must be a nonempty string")
        if self.concept not in CONCEPT_IDS:
            raise ValueError("question has an unknown concept identifier")
        if not isinstance(self.prompt, str) or not self.prompt.strip():
            raise ValueError("question prompt must be a nonempty string")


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
