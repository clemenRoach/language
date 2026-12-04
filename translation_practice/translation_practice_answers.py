
from PyQt5.QtWidgets import (
    QLabel,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QLineEdit,
    QGroupBox,
    QMessageBox,
)

from PyQt5.QtCore import Qt


class TranslationPracticeAnswersMixin:

    # ======================================================
    # ANSWER DETAILS
    # ======================================================

    def get_practice_answer_details(self, translation, fallback=""):

        word = self.get_practice_word(translation)

        pronunciation = self.get_practice_pronunciation(
            translation
        )

        if not word:
            word = fallback

        if not pronunciation:
            pronunciation = "Not available"

        if not word:
            word = "Not available"

        return word, pronunciation

    def format_practice_answer_details(self, word, pronunciation):

        return (
            f"Word: {word}\n"
            f"Pronunciation: {pronunciation}"
        )

    # ======================================================
    # BUILD ANSWER FIELDS
    # ======================================================

    def build_practice_answer_fields(self, entry, answer_languages):

        self.clear_practice_layout(
            self.practice_answer_layout
        )

        self.practice_answer_widgets.clear()

        self.practice_question_answer_label = None

        question_translation = self.get_practice_translation(
            entry,
            self.practice_question_language_id
        )

        question_word, question_pronunciation = (
            self.get_practice_answer_details(
                question_translation
            )
        )

        question_group = QGroupBox("Question Language")
        question_group_layout = QVBoxLayout(question_group)

        self.practice_question_answer_label = QLabel(
            "Answer hidden. Click Show Question Answer."
        )

        self.practice_question_answer_label.setWordWrap(True)

        self.practice_question_answer_label.setTextInteractionFlags(
            Qt.TextSelectableByMouse
        )

        self.practice_question_answer_label.setStyleSheet(
            "color: #4338CA; font-weight: bold; padding: 5px;"
        )

        self.practice_question_answer_label.hide()

        question_show_button = QPushButton(
            "👁 Show Question Answer"
        )

        question_show_button.clicked.connect(
            self.show_practice_question_answer
        )

        question_group_layout.addWidget(question_show_button)
        question_group_layout.addWidget(
            self.practice_question_answer_label
        )

        self.practice_answer_layout.addWidget(question_group)

        # --------------------------------------------------
        # ANSWER LANGUAGE FIELDS
        # --------------------------------------------------

        for language in answer_languages:

            language_id = language.get("id")
            language_name = language.get("name", "Unknown")

            translation = self.get_practice_translation(
                entry,
                language_id
            )

            correct_answer = self.get_practice_value(translation)

            if not correct_answer:
                continue

            word, pronunciation = (
                self.get_practice_answer_details(
                    translation,
                    correct_answer
                )
            )

            group = QGroupBox(language_name)
            group_layout = QVBoxLayout(group)

            answer_input = QLineEdit()

            answer_input.setPlaceholderText(
                f"Enter your {language_name} answer..."
            )

            answer_input.setMinimumHeight(40)

            group_layout.addWidget(answer_input)

            controls = QHBoxLayout()

            show_button = QPushButton("👁 Show Answer")

            result_label = QLabel("")
            result_label.setWordWrap(True)

            result_label.setTextInteractionFlags(
                Qt.TextSelectableByMouse
            )

            show_button.clicked.connect(
                lambda checked=False, key=str(language_id):
                self.show_individual_practice_answer(key)
            )

            controls.addWidget(show_button)
            controls.addWidget(result_label, 1)

            group_layout.addLayout(controls)

            self.practice_answer_layout.addWidget(group)

            self.practice_answer_widgets[str(language_id)] = {
                "language_id": language_id,
                "language": language_name,
                "correct": correct_answer,
                "word": word,
                "pronunciation": pronunciation,
                "input": answer_input,
                "button": show_button,
                "result": result_label,
                "revealed": False,
                "checked": False,
                "is_correct": False,
            }

        self.practice_answer_layout.addStretch()

        self.practice_question_answer_data = {
            "word": question_word,
            "pronunciation": question_pronunciation,
        }

        self.practice_checked = False

        self.connect_practice_enter_navigation()

        if self.practice_answer_widgets:

            first_input = next(
                iter(self.practice_answer_widgets.values())
            )["input"]

            first_input.setFocus()

    # ======================================================
    # SHOW QUESTION LANGUAGE ANSWER
    # ======================================================

    def show_practice_question_answer(self):

        if not hasattr(self, "practice_question_answer_data"):
            return

        if self.practice_question_answer_label is None:
            return

        word = self.practice_question_answer_data["word"]

        pronunciation = self.practice_question_answer_data[
            "pronunciation"
        ]

        self.practice_question_answer_label.setText(
            self.format_practice_answer_details(
                word,
                pronunciation
            )
        )

        self.practice_question_answer_label.show()

    # ======================================================
    # ENTER KEY NAVIGATION
    # ======================================================

    def connect_practice_enter_navigation(self):

        inputs = [
            item["input"]
            for item in self.practice_answer_widgets.values()
        ]

        for index, answer_input in enumerate(inputs):

            answer_input.returnPressed.connect(
                lambda current=index:
                self.check_current_and_focus_next(current)
            )

    def check_current_and_focus_next(self, current_index):

        # If all answers have already been checked,
        # pressing Enter again loads the next question.

        if self.practice_checked:
            self.next_practice_question()
            return

        items = list(self.practice_answer_widgets.values())

        if current_index >= len(items):
            return

        current_item = items[current_index]

        # Avoid checking the same field twice.

        if current_item["checked"]:

            next_index = current_index + 1

            if next_index < len(items):

                items[next_index]["input"].setFocus()
                items[next_index]["input"].selectAll()

            else:

                self.check_practice_answers()

            return

        user_answer = self.normalize_practice_answer(
            current_item["input"].text()
        )

        correct_answer = self.normalize_practice_answer(
            current_item["correct"]
        )

        is_correct = (
            bool(user_answer)
            and user_answer == correct_answer
        )

        current_item["checked"] = True
        current_item["is_correct"] = is_correct
        current_item["revealed"] = True

        if is_correct:

            current_item["result"].setText("✓ Correct!")

            current_item["result"].setStyleSheet(
                "color: #15803D; font-weight: bold;"
            )

        else:

            current_item["result"].setText(
                "✗ " + self.format_practice_answer_details(
                    current_item["word"],
                    current_item["pronunciation"]
                )
            )

            current_item["result"].setStyleSheet(
                "color: #DC2626; font-weight: bold;"
            )

        next_index = current_index + 1

        if next_index < len(items):

            next_input = items[next_index]["input"]

            next_input.setFocus()
            next_input.selectAll()

        else:

            self.check_practice_answers()

    # ======================================================
    # SHOW INDIVIDUAL ANSWER
    # ======================================================

    def show_individual_practice_answer(self, language_key):

        item = self.practice_answer_widgets.get(language_key)

        if not item:
            return

        item["result"].setText(
            self.format_practice_answer_details(
                item["word"],
                item["pronunciation"]
            )
        )

        item["result"].setStyleSheet(
            "color: #4338CA; font-weight: bold;"
        )

        # Revealing an answer does not count as checking it.

        item["revealed"] = True

    # ======================================================
    # SHOW ALL ANSWERS
    # ======================================================

    def show_all_practice_answers(self):

        if not self.practice_answer_widgets:

            QMessageBox.information(
                self,
                "Practice",
                "Please generate a question first."
            )

            return

        self.show_practice_question_answer()

        for language_key in list(
            self.practice_answer_widgets.keys()
        ):

            self.show_individual_practice_answer(language_key)

    # ======================================================
    # RECORD COMPLETED QUESTION
    # ======================================================

    def record_practice_question_result(self):

        if not hasattr(self, "practice_results"):
            self.practice_results = []

        entry = getattr(
            self,
            "practice_current_entry",
            None
        )

        if not entry:
            return

        question_id = entry.get("id")

        # Prevent recording the same question twice.

        for result in self.practice_results:

            if result.get("question_id") == question_id:
                return

        question_translation = self.get_practice_translation(
            entry,
            self.practice_question_language_id
        )

        question_text = self.get_practice_question_display(
            question_translation
        )

        question_answers = []

        for item in self.practice_answer_widgets.values():

            user_answer = item["input"].text().strip()

            correct_answer = item["correct"]

            is_correct = item["is_correct"]

            question_answers.append({
                "language_id": item["language_id"],
                "language": item["language"],
                "user_answer": user_answer,
                "correct_answer": correct_answer,
                "word": item["word"],
                "pronunciation": item["pronunciation"],
                "is_correct": is_correct,
                "mark": 1 if is_correct else 0,
            })

        correct_count = sum(
            answer["mark"]
            for answer in question_answers
        )

        total_count = len(question_answers)

        self.practice_results.append({
            "question_id": question_id,
            "question_text": question_text,
            "question_language_id": self.practice_question_language_id,
            "answers": question_answers,
            "correct_count": correct_count,
            "total_count": total_count,
        })

    # ======================================================
    # CHECK ALL ANSWERS AND UPDATE SCORE
    # ======================================================

    def check_practice_answers(self):

        if not self.practice_answer_widgets:
            return

        if self.practice_checked:
            return

        correct_count = 0
        total_count = len(self.practice_answer_widgets)

        for item in self.practice_answer_widgets.values():

            user_answer = self.normalize_practice_answer(
                item["input"].text()
            )

            correct_answer = self.normalize_practice_answer(
                item["correct"]
            )

            is_correct = (
                bool(user_answer)
                and user_answer == correct_answer
            )

            item["checked"] = True
            item["is_correct"] = is_correct
            item["revealed"] = True

            if is_correct:

                correct_count += 1

                item["result"].setText("✓ Correct!")

                item["result"].setStyleSheet(
                    "color: #15803D; font-weight: bold;"
                )

            else:

                item["result"].setText(
                    "✗ " + self.format_practice_answer_details(
                        item["word"],
                        item["pronunciation"]
                    )
                )

                item["result"].setStyleSheet(
                    "color: #DC2626; font-weight: bold;"
                )

        # Update overall score.

        self.practice_correct_count += correct_count
        self.practice_checked_count += total_count

        self.practice_checked = True

        # Save the individual question and language results.

        self.record_practice_question_result()

        self.practice_score_label.setText(
            f"Score: {self.practice_correct_count} correct / "
            f"{self.practice_checked_count} checked"
        )

        self.practice_feedback_label.setText(
            f"Question complete: {correct_count} out of "
            f"{total_count} correct. Press Enter again to continue."
        )

        self.practice_check_button.setEnabled(False)

    # ======================================================
    # RESTART SCORE
    # ======================================================

    def reset_practice_score(self):

        self.practice_correct_count = 0
        self.practice_checked_count = 0

        self.practice_score_label.setText(
            "Score: 0 correct / 0 checked"
        )

        self.practice_feedback_label.setText(
            "Your score has been reset."
        )
