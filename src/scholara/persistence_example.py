"""Synthetic tutor save/load demonstration; no reviewed question content."""

from pathlib import Path
from tempfile import TemporaryDirectory

from scholara.persistence import load_session, save_session
from scholara.questions import Question, QuestionBank
from scholara.session import start_session


def main() -> None:
    print("SYNTHETIC save/load demonstration — scripted answers, no reviewed questions")
    bank = QuestionBank(tuple(
        Question(f"synthetic-events-{index}", "events", "Synthetic persistence placeholder")
        for index in range(4)
    ))
    session = start_session("events", bank)
    first = session.next_question()
    session.submit_answer(first.question.identifier, True)
    pending = session.next_question()
    session.pause()
    with TemporaryDirectory(prefix="scholara-save-demo-") as directory:
        path = Path(directory) / "session.json"
        save_session(session, path)
        restored = load_session(path)
        print(f"Loaded: {restored.status.value}; answered={restored.question_count}")
        restored.resume()
        assert restored.next_question() == pending
        while (selection := restored.next_question()) is not None:
            restored.submit_answer(selection.question.identifier, True)
        print(f"After explicit resume: {restored.status.value}; answered={restored.question_count}")
        save_session(restored, path)
        print(f"Reloaded terminal status: {load_session(path).status.value}")
    print("Temporary demonstration save removed.")


if __name__ == "__main__":
    main()
