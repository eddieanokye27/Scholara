"""UI-independent answer grading and feedback progression."""

from scholara.session import PracticeSession, SessionStatus


class PracticeController:
    def __init__(self, session: PracticeSession, *, restored: bool = False):
        self.session = session
        self.advanced_to = None
        self.feedback = (
            session.answer_history[-1] if restored and session.answer_history and session.pending is None else None
        )

    @property
    def playable(self) -> bool:
        return bool(self.session.bank.questions) and all(
            q.review_status in ("reviewed", "synthetic") for q in self.session.bank.questions
        )

    def current(self):
        if self.feedback is not None or not self.playable:
            return None
        return self.session.next_question()

    def submit(self, question_id: str, choice_index: int):
        if self.feedback is not None:
            raise ValueError("continue after feedback before answering again")
        if not self.playable or self.session.status is not SessionStatus.ACTIVE:
            raise ValueError("session is not available for answering")
        pending = self.session.pending
        if pending is None or pending.question.identifier != question_id:
            raise ValueError("answer does not match the pending question")
        correct = pending.question.grade(choice_index)
        previous_target = self.session.target
        self.feedback = self.session.submit_answer(question_id, correct)
        self.advanced_to = self.session.target if self.session.target != previous_target else None
        return self.feedback

    def continue_practice(self):
        if self.session.status is SessionStatus.PAUSED:
            raise ValueError("resume before continuing")
        self.feedback = None
        self.advanced_to = None
        return self.current()
