
import random

from PyQt5.QtWidgets import (
    QLabel,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QMessageBox,
    QDialog,
    QListWidget,
    QListWidgetItem,
    QComboBox,
)

from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont


class TranslationPracticeQuestionsMixin:

    # ======================================================
    # QUESTION CYCLE
    # ======================================================

    def reset_practice_question_cycle(self):

        self.practice_question_cycle = []
        self.practice_question_cycle_key = None
        self.practice_question_cycle_started = False

    def get_practice_question_cycle_key(self):

        candidates = self.get_practice_candidates()

        return (
            self.practice_question_language_id,
            tuple(
                language.get("id")
                for language in self.get_selected_practice_languages()
            ),
            tuple(
                entry.get("id")
                for entry in candidates
            )
        )

    def sync_practice_question_cycle(self):

        current_key = self.get_practice_question_cycle_key()

        if not hasattr(self, "practice_question_cycle"):
            self.practice_question_cycle = []

        if not hasattr(self, "practice_question_cycle_started"):
            self.practice_question_cycle_started = False

        if (
            not hasattr(self, "practice_question_cycle_key")
            or self.practice_question_cycle_key != current_key
        ):

            self.practice_question_cycle = []
            self.practice_question_cycle_key = current_key
            self.practice_question_cycle_started = False

        # Remove IDs that are no longer available.

        valid_ids = {
            entry.get("id")
            for entry in self.get_practice_candidates()
        }

        self.practice_question_cycle = [
            entry_id
            for entry_id in self.practice_question_cycle
            if entry_id in valid_ids
        ]

    def mark_practice_question_as_used(self, entry_id):

        if entry_id is None:
            return

        if not hasattr(self, "practice_question_cycle"):
            return

        self.practice_question_cycle = [
            question_id
            for question_id in self.practice_question_cycle
            if question_id != entry_id
        ]

    # ======================================================
    # GET USABLE PRACTICE QUESTIONS
    # ======================================================

    def get_practice_candidates(self):

        question_language_id = self.practice_question_language_id
        answer_languages = self.get_selected_practice_languages()

        candidates = []

        if question_language_id is None:
            return candidates

        if not answer_languages:
            return candidates

        seen_ids = set()

        for entry in self.data.get("vocabulary", []):

            if not isinstance(entry, dict):
                continue

            entry_id = entry.get("id")

            if entry_id is None or entry_id in seen_ids:
                continue

            question_translation = self.get_practice_translation(
                entry,
                question_language_id
            )

            question_text = self.get_practice_question_display(
                question_translation
            )

            if not question_text:
                continue

            has_answer = False

            for language in answer_languages:

                translation = self.get_practice_translation(
                    entry,
                    language.get("id")
                )

                answer_text = self.get_practice_value(translation)

                if answer_text:
                    has_answer = True
                    break

            if has_answer:

                candidates.append(entry)
                seen_ids.add(entry_id)

        return candidates

    # ======================================================
    # FORMAT QUESTION LIST DISPLAY
    # ======================================================

    def get_practice_list_display(self, translation, mode="both"):

        word = self.get_practice_word(translation)
        pronunciation = self.get_practice_pronunciation(translation)

        if mode == "word":
            return word or pronunciation or ""

        if mode == "pronunciation":
            return pronunciation or word or ""

        if word and pronunciation and word != pronunciation:
            return f"{word}    —    {pronunciation}"

        return word or pronunciation or ""

    # ======================================================
    # OPEN ALL PRACTICE QUESTIONS
    # ======================================================

    def open_practice_question_list(self):

        answer_languages = self.get_selected_practice_languages()

        if self.practice_question_language_id is None:

            QMessageBox.information(
                self,
                "Question List",
                "Please configure your practice languages first."
            )

            return

        if not answer_languages:

            QMessageBox.information(
                self,
                "Question List",
                "Please select at least one answer language "
                "in the settings."
            )

            return

        candidates = self.get_practice_candidates()

        if not candidates:

            QMessageBox.information(
                self,
                "Question List",
                "There are no usable questions for the selected languages."
            )

            return

        # --------------------------------------------------
        # DIALOG
        # --------------------------------------------------

        dialog = QDialog(self.practice_tab)

        dialog.setWindowFlags(Qt.Widget)
        dialog.setWindowTitle("All Practice Questions")
        dialog.setStyleSheet(self.practice_theme())

        main_layout = QVBoxLayout(dialog)
        main_layout.setContentsMargins(15, 12, 15, 12)
        main_layout.setSpacing(12)

        # --------------------------------------------------
        # HEADER
        # --------------------------------------------------

        header_layout = QHBoxLayout()
        header_layout.setSpacing(8)

        title = QLabel("☷  All Available Questions")
        title.setFont(QFont("Segoe UI", 19, QFont.Bold))

        header_layout.addWidget(title)
        header_layout.addStretch()

        close_button = QPushButton("×")
        close_button.setFixedSize(44, 40)
        close_button.setFont(
            QFont("Segoe UI Symbol", 25, QFont.Bold)
        )
        close_button.setCursor(Qt.PointingHandCursor)
        close_button.setToolTip("Close question list")

        close_button.setStyleSheet("""
            QPushButton {
                background-color: #D9534F;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 2px;
            }

            QPushButton:hover {
                background-color: #B52B27;
            }
        """)

        header_layout.addWidget(close_button)

        main_layout.addLayout(header_layout)

        # --------------------------------------------------
        # DESCRIPTION
        # --------------------------------------------------

        description = QLabel(
            "Select a question to load it into your practice session."
        )

        description.setWordWrap(True)
        description.setFont(QFont("Segoe UI", 11))

        main_layout.addWidget(description)

        # --------------------------------------------------
        # DISPLAY AND ANSWER CONTROLS
        # --------------------------------------------------

        controls_layout = QHBoxLayout()
        controls_layout.setSpacing(10)

        display_label = QLabel("Display:")
        display_label.setFont(
            QFont("Segoe UI", 12, QFont.Bold)
        )

        display_mode = QComboBox()

        display_mode.addItem("Word only", "word")
        display_mode.addItem("Pronunciation only", "pronunciation")
        display_mode.addItem("Word + Pronunciation", "both")

        display_mode.setCurrentIndex(2)
        display_mode.setMinimumHeight(44)
        display_mode.setMinimumWidth(200)
        display_mode.setFont(QFont("Segoe UI", 12))

        show_all_button = QPushButton("👁  Show All Answers")
        show_all_button.setMinimumHeight(44)
        show_all_button.setMinimumWidth(210)
        show_all_button.setCursor(Qt.PointingHandCursor)

        show_all_button.setFont(
            QFont("Segoe UI", 12, QFont.Bold)
        )

        show_all_button.setStyleSheet("""
            QPushButton {
                background-color: #4F46E5;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 8px 14px;
            }

            QPushButton:hover {
                background-color: #3730A3;
            }
        """)

        controls_layout.addWidget(display_label)
        controls_layout.addWidget(display_mode)
        controls_layout.addStretch()
        controls_layout.addWidget(show_all_button)

        main_layout.addLayout(controls_layout)

        # --------------------------------------------------
        # QUESTION LIST
        # --------------------------------------------------

        question_list = QListWidget()

        question_list.setSelectionMode(
            QListWidget.SingleSelection
        )

        question_list.setFont(QFont("Segoe UI", 14))

        question_list.setStyleSheet("""
            QListWidget {
                font-size: 14pt;
                padding: 6px;
            }

            QListWidget::item {
                padding: 12px 10px;
                min-height: 32px;
            }

            QListWidget::item:selected {
                background-color: #4F46E5;
                color: white;
                border-radius: 5px;
            }
        """)

        main_layout.addWidget(question_list, 1)

        show_answers = {"enabled": False}

        # --------------------------------------------------
        # FORMAT WORD AND PRONUNCIATION
        # --------------------------------------------------

        def get_translation_display(translation, mode):

            word = self.get_practice_word(translation)

            pronunciation = self.get_practice_pronunciation(
                translation
            )

            if mode == "word":
                return word or pronunciation or "Not available"

            if mode == "pronunciation":
                return pronunciation or word or "Not available"

            if word and pronunciation and word != pronunciation:
                return f"{word} — {pronunciation}"

            return word or pronunciation or "Not available"

        # --------------------------------------------------
        # REFRESH QUESTION LIST
        # --------------------------------------------------

        def refresh_question_list():

            current_entry = None

            current_item = question_list.currentItem()

            if current_item:
                current_entry = current_item.data(Qt.UserRole)

            question_list.clear()

            mode = display_mode.currentData()

            for entry in candidates:

                question_translation = self.get_practice_translation(
                    entry,
                    self.practice_question_language_id
                )

                question_display = get_translation_display(
                    question_translation,
                    mode
                )

                if show_answers["enabled"]:

                    lines = [
                        f"QUESTION: {question_display}"
                    ]

                    for language in answer_languages:

                        translation = self.get_practice_translation(
                            entry,
                            language.get("id")
                        )

                        answer_display = get_translation_display(
                            translation,
                            mode
                        )

                        language_name = language.get(
                            "name",
                            "Unknown"
                        )

                        lines.append(
                            f"{language_name}: {answer_display}"
                        )

                    display_text = "\n".join(lines)

                else:

                    display_text = question_display

                item = QListWidgetItem(display_text)

                item.setData(Qt.UserRole, entry)
                item.setFont(QFont("Segoe UI", 14))

                question_list.addItem(item)

                if (
                    current_entry is not None
                    and entry.get("id") == current_entry.get("id")
                ):

                    question_list.setCurrentItem(item)

            if question_list.count() > 0:

                if question_list.currentRow() < 0:
                    question_list.setCurrentRow(0)

        # --------------------------------------------------
        # SHOW / HIDE ALL ANSWERS
        # --------------------------------------------------

        def toggle_all_answers():

            show_answers["enabled"] = not show_answers["enabled"]

            if show_answers["enabled"]:

                show_all_button.setText(
                    "🙈  Hide All Answers"
                )

            else:

                show_all_button.setText(
                    "👁  Show All Answers"
                )

            refresh_question_list()

        show_all_button.clicked.connect(
            toggle_all_answers
        )

        display_mode.currentIndexChanged.connect(
            refresh_question_list
        )

        refresh_question_list()

        # --------------------------------------------------
        # BOTTOM BUTTONS
        # --------------------------------------------------

        button_layout = QHBoxLayout()

        select_button = QPushButton("Load Question")
        bottom_close_button = QPushButton("Close")

        select_button.setMinimumHeight(44)
        bottom_close_button.setMinimumHeight(44)

        select_button.setFont(
            QFont("Segoe UI", 12, QFont.Bold)
        )

        bottom_close_button.setFont(
            QFont("Segoe UI", 12)
        )

        button_layout.addStretch()
        button_layout.addWidget(select_button)
        button_layout.addWidget(bottom_close_button)

        main_layout.addLayout(button_layout)

        # --------------------------------------------------
        # LOAD SELECTED QUESTION
        # --------------------------------------------------

        def load_selected_question():

            selected_item = question_list.currentItem()

            if selected_item is None:

                QMessageBox.information(
                    dialog,
                    "Question List",
                    "Please select a question."
                )

                return

            selected_entry = selected_item.data(Qt.UserRole)

            if not selected_entry:
                return

            self.load_practice_question(selected_entry)

            dialog.close()

        select_button.clicked.connect(
            load_selected_question
        )

        bottom_close_button.clicked.connect(
            dialog.close
        )

        close_button.clicked.connect(
            dialog.close
        )

        question_list.itemDoubleClicked.connect(
            lambda item: load_selected_question()
        )

        # --------------------------------------------------
        # OPEN TO PRACTICE TAB SIZE
        # --------------------------------------------------

        dialog.setGeometry(
            self.practice_tab.rect()
        )

        dialog.show()
        dialog.raise_()

    # ======================================================
    # NEXT RANDOM QUESTION - ONE SHUFFLED CYCLE ONLY
    # ======================================================

    def next_practice_question(self):

        answer_languages = self.get_selected_practice_languages()

        if self.practice_question_language_id is None:

            QMessageBox.information(
                self,
                "Practice",
                "Please configure your practice languages."
            )

            return

        if not answer_languages:

            QMessageBox.information(
                self,
                "Practice",
                "Please select at least one answer language "
                "using the settings icon."
            )

            return

        # Do not allow the current question to be skipped.

        current_entry = getattr(
            self,
            "practice_current_entry",
            None
        )

        if (
            current_entry is not None
            and not getattr(self, "practice_checked", False)
        ):

            QMessageBox.information(
                self,
                "Complete This Question",
                "Please check your answers before moving "
                "to the next question."
            )

            return

        candidates = self.get_practice_candidates()

        if not candidates:

            self.reset_practice_question_cycle()

            QMessageBox.information(
                self,
                "No Questions",
                "No vocabulary entries have usable words or "
                "pronunciations for the selected languages."
            )

            return

        # Synchronize cycle with the current vocabulary and settings.

        self.sync_practice_question_cycle()

        # Start the shuffled cycle only once.

        if not self.practice_question_cycle_started:

            self.practice_question_cycle = [
                entry.get("id")
                for entry in candidates
            ]

            random.shuffle(self.practice_question_cycle)

            # Avoid repeating the previous question immediately.

            previous_id = getattr(
                self,
                "practice_previous_entry_id",
                None
            )

            if (
                len(self.practice_question_cycle) > 1
                and previous_id is not None
                and self.practice_question_cycle[0] == previous_id
            ):

                self.practice_question_cycle[0], \
                    self.practice_question_cycle[1] = \
                    self.practice_question_cycle[1], \
                    self.practice_question_cycle[0]

            self.practice_question_cycle_started = True

        # Stop when every question has been used.

        if not self.practice_question_cycle:

            self.practice_current_entry = None

            if hasattr(self, "show_practice_results"):
                self.show_practice_results()
            else:
                QMessageBox.information(
                    self,
                    "Practice Completed",
                    "You have completed all available questions!"
                )

            return

        # Get the next unused question.

        next_id = self.practice_question_cycle.pop(0)

        entry = next(
            (
                item for item in candidates
                if item.get("id") == next_id
            ),
            None
        )

        if entry is None:
            return

        self.load_practice_question(entry)

    # ======================================================
    # LOAD QUESTION
    # ======================================================

    def load_practice_question(self, entry):

        if not entry:
            return

        answer_languages = self.get_selected_practice_languages()

        question_translation = self.get_practice_translation(
            entry,
            self.practice_question_language_id
        )

        question_text = self.get_practice_question_display(
            question_translation
        )

        if not question_text:

            QMessageBox.information(
                self,
                "Practice",
                "This entry does not have a word or pronunciation "
                "in the selected question language."
            )

            return

        # Update current question.

        self.practice_current_entry = entry
        self.practice_previous_entry_id = entry.get("id")
        self.practice_checked = False

        # Synchronize cycle with current settings and vocabulary.

        self.sync_practice_question_cycle()

        # If manually loaded, initialize the cycle first.

        if not self.practice_question_cycle_started:

            candidates = self.get_practice_candidates()

            self.practice_question_cycle = [
                item.get("id")
                for item in candidates
            ]

            random.shuffle(self.practice_question_cycle)

            self.practice_question_cycle_started = True

        # Mark this question as used.

        self.mark_practice_question_as_used(
            entry.get("id")
        )

        self.practice_question_label.setText(question_text)

        self.practice_feedback_label.clear()
        self.practice_check_button.setEnabled(True)

        self.build_practice_answer_fields(
            entry,
            answer_languages
        )
