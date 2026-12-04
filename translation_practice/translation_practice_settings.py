
import json
from pathlib import Path

from PyQt5.QtWidgets import (
    QLabel,
    QVBoxLayout,
    QHBoxLayout,
    QComboBox,
    QCheckBox,
    QGroupBox,
    QMessageBox,
    QDialog,
    QDialogButtonBox,
)

from PyQt5.QtGui import QFont


class TranslationPracticeSettingsMixin:

    # ======================================================
    # SETTINGS FILE
    # ======================================================

    def get_practice_settings_file(self):

        return (
            Path(__file__).resolve().parent
            / "translation_practice_settings.json"
        )

    def load_practice_settings(self):

        settings_file = self.get_practice_settings_file()

        if not settings_file.exists():
            return

        try:

            with settings_file.open("r", encoding="utf-8") as file:
                settings = json.load(file)

            self.practice_question_language_id = (
                settings.get("question_language_id")
            )

            self.practice_answer_language_ids = (
                settings.get("answer_language_ids", [])
            )

            self.practice_use_pronunciation = bool(
                settings.get("prefer_pronunciation", False)
            )

            self.practice_settings_initialized = True

        except (OSError, json.JSONDecodeError, TypeError, AttributeError):

            # If the settings file is damaged, the app can
            # still start using its default settings.
            self.practice_settings_initialized = False

    def save_practice_settings(self):

        settings = {
            "question_language_id":
                self.practice_question_language_id,

            "answer_language_ids":
                self.practice_answer_language_ids,

            "prefer_pronunciation":
                self.practice_use_pronunciation,
        }

        settings_file = self.get_practice_settings_file()

        try:

            with settings_file.open("w", encoding="utf-8") as file:

                json.dump(
                    settings,
                    file,
                    indent=4,
                    ensure_ascii=False
                )

            return True

        except OSError as error:

            QMessageBox.warning(
                self,
                "Practice Settings",
                f"Could not save practice settings:\n{error}"
            )

            return False

    # ======================================================
    # CREATE SETTINGS DIALOG
    # ======================================================

    def create_practice_settings_dialog(self):

        self.practice_settings_dialog = QDialog(
            self.practice_tab
        )

        dialog = self.practice_settings_dialog
        dialog.setWindowTitle("Practice Settings")
        dialog.setFixedWidth(430)

        dialog.setStyleSheet("""
            QDialog {
                background: #F8FAFC;
                color: #292524;
                font-family: "Segoe UI";
            }

            QLabel {
                color: #292524;
            }

            QGroupBox {
                background: white;
                border: 1px solid #E2E8F0;
                border-radius: 10px;
                margin-top: 12px;
                padding: 15px;
                font-weight: bold;
            }

            QGroupBox::title {
                subcontrol-origin: margin;
                left: 12px;
                padding: 0 5px;
            }

            QComboBox {
                background: white;
                border: 1px solid #CBD5E1;
                border-radius: 7px;
                padding: 9px;
                min-height: 25px;
            }

            QCheckBox {
                spacing: 8px;
                padding: 7px;
                font-size: 10pt;
            }

            QPushButton {
                background: #4F46E5;
                color: white;
                border: none;
                border-radius: 7px;
                padding: 9px 18px;
                font-weight: bold;
                min-width: 85px;
            }

            QPushButton:hover {
                background: #3730A3;
            }
        """)

        main_layout = QVBoxLayout(dialog)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(14)

        title = QLabel("⚙ Practice Language Settings")
        title.setFont(QFont("Segoe UI", 16, QFont.Bold))
        main_layout.addWidget(title)

        description = QLabel(
            "Choose the language for your questions "
            "and the languages you want to practice."
        )

        description.setWordWrap(True)
        main_layout.addWidget(description)

        # ==================================================
        # QUESTION LANGUAGE
        # ==================================================

        question_group = QGroupBox("Question Language")
        question_layout = QVBoxLayout(question_group)

        self.practice_question_language = QComboBox()
        self.practice_question_language.setMinimumHeight(40)

        question_layout.addWidget(
            self.practice_question_language
        )

        main_layout.addWidget(question_group)

        # ==================================================
        # ANSWER LANGUAGES
        # ==================================================

        answer_group = QGroupBox("Answer Languages")
        answer_layout = QVBoxLayout(answer_group)

        answer_description = QLabel(
            "Select one or more languages:"
        )

        answer_layout.addWidget(answer_description)

        self.practice_answer_languages_layout = QVBoxLayout()
        self.practice_language_checks = {}

        answer_layout.addLayout(
            self.practice_answer_languages_layout
        )

        main_layout.addWidget(answer_group)

        # ==================================================
        # ANSWER MODE
        # ==================================================

        mode_group = QGroupBox("Expected Answer Type")
        mode_layout = QVBoxLayout(mode_group)

        self.practice_pronunciation_checkbox = QCheckBox(
            "Prefer pronunciation for answers"
        )

        mode_layout.addWidget(
            self.practice_pronunciation_checkbox
        )

        mode_description = QLabel(
            "OFF: Prefer the word; use pronunciation if the word is empty.\n"
            "ON: Prefer pronunciation; use the word if pronunciation is empty.\n\n"
            "Questions always display both word and pronunciation."
        )

        mode_description.setWordWrap(True)
        mode_layout.addWidget(mode_description)

        main_layout.addWidget(mode_group)

        # ==================================================
        # DIALOG BUTTONS
        # ==================================================

        button_layout = QHBoxLayout()
        button_layout.addStretch()

        self.practice_settings_buttons = QDialogButtonBox()

        apply_button = self.practice_settings_buttons.addButton(
            "Apply Settings",
            QDialogButtonBox.AcceptRole
        )

        cancel_button = self.practice_settings_buttons.addButton(
            "Cancel",
            QDialogButtonBox.RejectRole
        )

        apply_button.clicked.connect(
            self.apply_practice_settings
        )

        cancel_button.clicked.connect(dialog.reject)

        button_layout.addWidget(
            self.practice_settings_buttons
        )

        main_layout.addLayout(button_layout)

        self.practice_question_language.currentIndexChanged.connect(
            self.on_practice_question_language_changed
        )

    # ======================================================
    # OPEN SETTINGS
    # ======================================================

    def open_practice_settings(self):

        self.sync_practice_settings_dialog()
        self.practice_settings_dialog.exec_()

    # ======================================================
    # REFRESH AVAILABLE LANGUAGES
    # ======================================================

    def refresh_practice_languages(self):

        languages = self.data.get("languages", [])

        if not languages:

            self.practice_question_language.clear()

            self.clear_practice_layout(
                self.practice_answer_languages_layout
            )

            self.practice_language_checks.clear()

            self.practice_settings_summary.setText(
                "No languages available. Add languages first."
            )

            self.reset_practice_question_cycle()

            return

        language_ids = {
            str(language.get("id"))
            for language in languages
        }

        old_question_id = self.practice_question_language_id
        old_answer_ids = list(self.practice_answer_language_ids)

        if not self.practice_settings_initialized:

            self.practice_question_language_id = (
                languages[0].get("id")
            )

            self.practice_answer_language_ids = [
                language.get("id")
                for language in languages[1:]
            ]

            self.practice_settings_initialized = True

        else:

            # Match saved IDs to the actual IDs in the language data.
            # This also handles IDs loaded from JSON.

            question_language = next(
                (
                    language
                    for language in languages
                    if str(language.get("id"))
                    == str(self.practice_question_language_id)
                ),
                None
            )

            if question_language is None:

                self.practice_question_language_id = (
                    languages[0].get("id")
                )

            else:

                self.practice_question_language_id = (
                    question_language.get("id")
                )

            valid_answer_ids = []

            for language in languages:

                language_id = language.get("id")

                if (
                    str(language_id)
                    in [str(item) for item in old_answer_ids]
                    and str(language_id)
                    != str(self.practice_question_language_id)
                ):

                    valid_answer_ids.append(language_id)

            self.practice_answer_language_ids = valid_answer_ids

            if not self.practice_answer_language_ids:

                self.practice_answer_language_ids = [
                    language.get("id")
                    for language in languages
                    if str(language.get("id"))
                    != str(self.practice_question_language_id)
                ]

        if (
            str(old_question_id)
            != str(self.practice_question_language_id)
            or set(map(str, old_answer_ids))
            != set(map(str, self.practice_answer_language_ids))
        ):

            self.reset_practice_question_cycle()

        self.practice_question_language.blockSignals(True)

        self.practice_question_language.clear()

        for language in languages:

            self.practice_question_language.addItem(
                language.get("name", "Unknown"),
                language.get("id")
            )

        index = self.practice_question_language.findData(
            self.practice_question_language_id
        )

        if index >= 0:
            self.practice_question_language.setCurrentIndex(index)

        self.practice_question_language.blockSignals(False)

        self.rebuild_practice_language_checks()
        self.update_practice_settings_summary()

    # ======================================================
    # CLEAR LAYOUT
    # ======================================================

    def clear_practice_layout(self, layout):

        while layout.count():

            item = layout.takeAt(0)

            widget = item.widget()

            if widget is not None:
                widget.deleteLater()

            child_layout = item.layout()

            if child_layout is not None:
                self.clear_practice_layout(child_layout)

    # ======================================================
    # REBUILD ANSWER LANGUAGE CHECKBOXES
    # ======================================================

    def rebuild_practice_language_checks(self):

        self.clear_practice_layout(
            self.practice_answer_languages_layout
        )

        self.practice_language_checks.clear()

        question_id = self.practice_question_language.currentData()

        for language in self.data.get("languages", []):

            language_id = language.get("id")
            key = str(language_id)

            checkbox = QCheckBox(
                language.get("name", "Unknown")
            )

            checkbox.setChecked(
                key in [
                    str(item)
                    for item in self.practice_answer_language_ids
                ]
            )

            if key == str(question_id):

                checkbox.setChecked(False)
                checkbox.setEnabled(False)

            self.practice_answer_languages_layout.addWidget(
                checkbox
            )

            self.practice_language_checks[key] = checkbox

    # ======================================================
    # SYNC SETTINGS DIALOG
    # ======================================================

    def sync_practice_settings_dialog(self):

        question_id = self.practice_question_language_id

        index = self.practice_question_language.findData(
            question_id
        )

        self.practice_question_language.blockSignals(True)

        if index >= 0:
            self.practice_question_language.setCurrentIndex(index)

        self.practice_question_language.blockSignals(False)

        for language_key, checkbox in (
            self.practice_language_checks.items()
        ):

            is_question = language_key == str(question_id)

            checkbox.setEnabled(not is_question)

            checkbox.setChecked(
                not is_question
                and language_key in [
                    str(item)
                    for item in self.practice_answer_language_ids
                ]
            )

        self.practice_pronunciation_checkbox.setChecked(
            self.practice_use_pronunciation
        )

    # ======================================================
    # APPLY SETTINGS
    # ======================================================

    def apply_practice_settings(self):

        question_id = self.practice_question_language.currentData()

        if question_id is None:

            QMessageBox.information(
                self.practice_settings_dialog,
                "Practice Settings",
                "Please select a question language."
            )

            return

        selected_languages = [
            language
            for language in self.data.get("languages", [])
            if (
                self.practice_language_checks.get(
                    str(language.get("id"))
                )
                and self.practice_language_checks[
                    str(language.get("id"))
                ].isChecked()
            )
            and str(language.get("id")) != str(question_id)
        ]

        if not selected_languages:

            QMessageBox.information(
                self.practice_settings_dialog,
                "Practice Settings",
                "Please select at least one answer language."
            )

            return

        new_question_id = question_id

        new_answer_ids = [
            language.get("id")
            for language in selected_languages
        ]

        new_pronunciation_mode = (
            self.practice_pronunciation_checkbox.isChecked()
        )

        settings_changed = (
            str(self.practice_question_language_id)
            != str(new_question_id)
            or set(map(str, self.practice_answer_language_ids))
            != set(map(str, new_answer_ids))
            or self.practice_use_pronunciation
            != new_pronunciation_mode
        )

        self.practice_question_language_id = new_question_id

        self.practice_answer_language_ids = new_answer_ids

        self.practice_use_pronunciation = (
            new_pronunciation_mode
        )

        self.practice_settings_initialized = True

        # Save every time Apply Settings is clicked.

        if not self.save_practice_settings():
            return

        if settings_changed:

            self.reset_practice_question_cycle()

            self.practice_current_entry = None
            self.practice_previous_entry_id = None
            self.practice_checked = False

            self.clear_practice_layout(
                self.practice_answer_layout
            )

            self.practice_answer_widgets.clear()

            self.practice_question_label.setText(
                "Click Next Question to begin."
            )

            self.practice_feedback_label.clear()

            self.practice_check_button.setEnabled(True)

        self.update_practice_settings_summary()

        self.practice_settings_dialog.accept()

    # ======================================================
    # UPDATE SETTINGS SUMMARY
    # ======================================================

    def update_practice_settings_summary(self):

        question_language = next(
            (
                language.get("name", "")
                for language in self.data.get("languages", [])
                if str(language.get("id"))
                == str(self.practice_question_language_id)
            ),
            "Not selected"
        )

        answer_names = [
            language.get("name", "")
            for language in self.data.get("languages", [])
            if str(language.get("id")) in [
                str(item)
                for item in self.practice_answer_language_ids
            ]
        ]

        mode_name = (
            "Pronunciation"
            if self.practice_use_pronunciation
            else "Word"
        )

        self.practice_settings_summary.setText(
            f"Question: {question_language}    |    "
            f"Answers: {', '.join(answer_names)}    |    "
            f"Answer mode: {mode_name}    |    "
            f"Question display: Word + Pronunciation"
        )

    # ======================================================
    # QUESTION LANGUAGE CHANGED
    # ======================================================

    def on_practice_question_language_changed(self, *_):

        question_id = self.practice_question_language.currentData()

        for language_key, checkbox in (
            self.practice_language_checks.items()
        ):

            is_question = language_key == str(question_id)

            checkbox.setEnabled(not is_question)

            if is_question:
                checkbox.setChecked(False)

    # ======================================================
    # GET SELECTED ANSWER LANGUAGES
    # ======================================================

    def get_selected_practice_languages(self):

        selected_ids = {
            str(item)
            for item in self.practice_answer_language_ids
        }

        question_id = str(self.practice_question_language_id)

        return [
            language
            for language in self.data.get("languages", [])
            if (
                str(language.get("id")) in selected_ids
                and str(language.get("id")) != question_id
            )
        ]
