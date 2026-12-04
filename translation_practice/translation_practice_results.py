
from PyQt5.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QWidget,
    QFrame,
    QSizePolicy,
)
from PyQt5.QtCore import Qt


class TranslationPracticeResultsMixin:

    # ======================================================
    # SHOW PRACTICE RESULTS
    # ======================================================


    def show_practice_results(self):

        results = getattr(self, "practice_results", [])

        dialog = QDialog(self)
        dialog.setWindowTitle("Translation Practice Results")
        dialog.setMinimumSize(800, 600)

        # Full-screen display
        dialog.setWindowState(Qt.WindowMaximized)

        dialog.setStyleSheet("""
            QDialog {
                background-color: #F4F6FB;
                color: #1E293B;
            }
            QLabel {
                color: #1E293B;
                background: transparent;
            }
            QScrollArea {
                background: transparent;
                border: none;
            }
            QScrollBar:vertical {
                background: #E9EDF5;
                width: 9px;
                border-radius: 4px;
            }
            QScrollBar::handle:vertical {
                background: #A5B4FC;
                min-height: 35px;
                border-radius: 4px;
            }
            QPushButton {
                border: none;
                border-radius: 9px;
                padding: 12px 22px;
                font-size: 11pt;
                font-weight: bold;
            }
        """)

        main_layout = QVBoxLayout(dialog)
        main_layout.setContentsMargins(25, 18, 25, 18)
        main_layout.setSpacing(12)

        # ==============================
        # HEADER
        # ==============================

        title = QLabel("🏆  Practice Completed!")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("""
            font-size: 25px;
            font-weight: bold;
            color: #312E81;
            padding: 5px;
        """)

        subtitle = QLabel("Review your answers and final results")
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setStyleSheet("""
            font-size: 11pt;
            color: #64748B;
        """)

        main_layout.addWidget(title)
        main_layout.addWidget(subtitle)

        # ==============================
        # CALCULATE SCORE
        # ==============================

        total_marks = 0
        possible_marks = 0
        total_questions = len(results)

        for result in results:
            for answer in result.get("answers", []):
                possible_marks += 1
                total_marks += int(answer.get("mark", 0))

        percentage = (
            round((total_marks / possible_marks) * 100)
            if possible_marks else 0
        )

        # ==============================
        # SCORE AND COMPLETION SIDE BY SIDE
        # ==============================

        summary_panel = QFrame()
        summary_panel.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #E2E8F0;
                border-radius: 14px;
            }
        """)

        summary_layout = QHBoxLayout(summary_panel)
        summary_layout.setContentsMargins(20, 15, 20, 15)
        summary_layout.setSpacing(15)

        score_box = QVBoxLayout()

        score_heading = QLabel("YOUR FINAL SCORE")
        score_heading.setAlignment(Qt.AlignCenter)
        score_heading.setStyleSheet("""
            color: #6366F1;
            font-size: 11pt;
            font-weight: bold;
        """)

        score_value = QLabel(
            f"{total_marks} / {possible_marks}"
        )
        score_value.setAlignment(Qt.AlignCenter)
        score_value.setStyleSheet("""
            color: #3730A3;
            font-size: 34px;
            font-weight: bold;
        """)

        percentage_label = QLabel(f"{percentage}%")
        percentage_label.setAlignment(Qt.AlignCenter)
        percentage_label.setStyleSheet("""
            color: #4F46E5;
            font-size: 12pt;
            font-weight: bold;
        """)

        score_box.addWidget(score_heading)
        score_box.addWidget(score_value)
        score_box.addWidget(percentage_label)

        completed_box = QVBoxLayout()

        completed_heading = QLabel("QUESTIONS COMPLETED")
        completed_heading.setAlignment(Qt.AlignCenter)
        completed_heading.setStyleSheet("""
            color: #0F766E;
            font-size: 11pt;
            font-weight: bold;
        """)

        completed_value = QLabel(str(total_questions))
        completed_value.setAlignment(Qt.AlignCenter)
        completed_value.setStyleSheet("""
            color: #0F766E;
            font-size: 34px;
            font-weight: bold;
        """)

        completed_subtitle = QLabel("Questions")
        completed_subtitle.setAlignment(Qt.AlignCenter)
        completed_subtitle.setStyleSheet("""
            color: #0F766E;
            font-size: 12pt;
        """)

        completed_box.addWidget(completed_heading)
        completed_box.addWidget(completed_value)
        completed_box.addWidget(completed_subtitle)

        summary_layout.addLayout(score_box, 1)

        divider = QFrame()
        divider.setFrameShape(QFrame.VLine)
        divider.setStyleSheet("color: #E2E8F0;")
        summary_layout.addWidget(divider)

        summary_layout.addLayout(completed_box, 1)

        main_layout.addWidget(summary_panel)

        # ==============================
        # RESULTS HEADING
        # ==============================

        results_header = QHBoxLayout()

        results_title = QLabel("Answer Breakdown")
        results_title.setStyleSheet("""
            font-size: 17pt;
            font-weight: bold;
            color: #1E293B;
        """)

        results_count = QLabel(f"{total_questions} Questions")
        results_count.setStyleSheet("""
            font-size: 10pt;
            color: #64748B;
        """)

        results_header.addWidget(results_title)
        results_header.addStretch()
        results_header.addWidget(results_count)

        main_layout.addLayout(results_header)

        # ==============================
        # SCROLLABLE RESULTS
        # ==============================

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)

        container = QWidget()

        results_layout = QVBoxLayout(container)
        results_layout.setContentsMargins(3, 3, 8, 3)
        results_layout.setSpacing(12)

        if not results:

            empty_label = QLabel(
                "No completed questions were recorded."
            )
            empty_label.setAlignment(Qt.AlignCenter)
            empty_label.setStyleSheet("""
                background: white;
                border-radius: 12px;
                padding: 30px;
                color: #64748B;
                font-size: 13pt;
            """)

            results_layout.addWidget(empty_label)

        # ==============================
        # EACH QUESTION
        # ==============================

        for index, result in enumerate(results, start=1):

            card = QFrame()
            card.setStyleSheet("""
                QFrame {
                    background-color: white;
                    border: 1px solid #E2E8F0;
                    border-radius: 12px;
                }
            """)

            card_layout = QVBoxLayout(card)
            card_layout.setContentsMargins(17, 14, 17, 14)
            card_layout.setSpacing(10)

            # Question header

            question_header = QHBoxLayout()

            question_number = QLabel(f"QUESTION {index}")
            question_number.setStyleSheet("""
                color: #4F46E5;
                background-color: #EEF2FF;
                border-radius: 6px;
                padding: 6px 10px;
                font-size: 9pt;
                font-weight: bold;
            """)

            question_text = result.get(
                "question_text",
                "(Question unavailable)"
            )

            question_label = QLabel(str(question_text))
            question_label.setWordWrap(True)
            question_label.setStyleSheet("""
                font-size: 13pt;
                font-weight: bold;
                color: #1E293B;
                border: none;
            """)

            question_header.addWidget(question_number)
            question_header.addWidget(question_label, 1)

            card_layout.addLayout(question_header)

            # ==============================
            # ANSWERS
            # ==============================

            for answer in result.get("answers", []):

                language = answer.get("language", "Unknown")

                user_answer = str(
                    answer.get("user_answer") or ""
                ).strip()

                correct_answer = str(
                    answer.get("correct_answer") or ""
                ).strip()

                word = answer.get(
                    "word",
                    result.get("word", "—")
                )

                pronunciation = answer.get(
                    "pronunciation",
                    answer.get(
                        "pronounciation",
                        result.get(
                            "pronunciation",
                            result.get("pronounciation", "—")
                        )
                    )
                )

                mark = int(answer.get("mark", 0))

                answer_card = QFrame()

                if mark == 1:

                    answer_card.setStyleSheet("""
                        QFrame {
                            background-color: #F0FDF4;
                            border: 1px solid #BBF7D0;
                            border-radius: 9px;
                        }
                    """)

                    status_text = "✓ CORRECT"
                    status_color = "#15803D"
                    mark_text = "+1 mark"

                else:

                    answer_card.setStyleSheet("""
                        QFrame {
                            background-color: #FFF1F2;
                            border: 1px solid #FECDD3;
                            border-radius: 9px;
                        }
                    """)

                    status_text = "✗ INCORRECT"
                    status_color = "#DC2626"
                    mark_text = "0 marks"

                answer_layout = QVBoxLayout(answer_card)
                answer_layout.setContentsMargins(12, 10, 12, 10)
                answer_layout.setSpacing(8)

                # Language and status

                answer_header = QHBoxLayout()

                language_label = QLabel(str(language))
                language_label.setStyleSheet("""
                    font-size: 11pt;
                    font-weight: bold;
                    color: #334155;
                    border: none;
                """)

                status_label = QLabel(status_text)
                status_label.setAlignment(Qt.AlignRight)
                status_label.setStyleSheet(f"""
                    color: {status_color};
                    font-size: 10pt;
                    font-weight: bold;
                    border: none;
                """)

                answer_header.addWidget(language_label)
                answer_header.addStretch()
                answer_header.addWidget(status_label)

                answer_layout.addLayout(answer_header)

                # ==============================
                # QUESTION, WORD AND PRONUNCIATION
                # ONE HORIZONTAL ROW
                # ==============================

                info_row = QHBoxLayout()
                info_row.setSpacing(15)

                info_items = [
                    ("Question", question_text),
                    ("Word", word),
                    ("Pronunciation", pronunciation)
                ]

                for caption, value in info_items:

                    info_column = QVBoxLayout()
                    info_column.setSpacing(3)

                    caption_label = QLabel(caption)
                    caption_label.setStyleSheet("""
                        color: #64748B;
                        font-size: 9pt;
                        font-weight: bold;
                        border: none;
                    """)

                    value_label = QLabel(str(value))
                    value_label.setWordWrap(True)
                    value_label.setStyleSheet("""
                        color: #1E293B;
                        font-size: 10pt;
                        font-weight: bold;
                        border: none;
                    """)

                    info_column.addWidget(caption_label)
                    info_column.addWidget(value_label)

                    info_row.addLayout(info_column, 1)

                answer_layout.addLayout(info_row)

                # ==============================
                # CORRECT ANSWER
                # ==============================

                if mark == 1:

                    # Correct answer: show ONLY correct answer

                    correct_row = QHBoxLayout()

                    correct_caption = QLabel("Correct Answer")
                    correct_caption.setFixedWidth(120)
                    correct_caption.setStyleSheet("""
                        color: #64748B;
                        font-size: 9pt;
                        border: none;
                    """)

                    correct_value = QLabel(
                        correct_answer if correct_answer
                        else "(Unavailable)"
                    )
                    correct_value.setWordWrap(True)
                    correct_value.setStyleSheet("""
                        color: #15803D;
                        font-size: 11pt;
                        font-weight: bold;
                        border: none;
                    """)

                    correct_row.addWidget(correct_caption)
                    correct_row.addWidget(correct_value, 1)

                    answer_layout.addLayout(correct_row)

                else:

                    # Wrong answer: show BOTH answers

                    user_row = QHBoxLayout()

                    user_caption = QLabel("Your Answer")
                    user_caption.setFixedWidth(120)
                    user_caption.setStyleSheet("""
                        color: #64748B;
                        font-size: 9pt;
                        border: none;
                    """)

                    user_value = QLabel(
                        user_answer if user_answer
                        else "(Empty)"
                    )
                    user_value.setWordWrap(True)
                    user_value.setStyleSheet("""
                        color: #DC2626;
                        font-size: 11pt;
                        font-weight: bold;
                        border: none;
                    """)

                    user_row.addWidget(user_caption)
                    user_row.addWidget(user_value, 1)

                    answer_layout.addLayout(user_row)

                    correct_row = QHBoxLayout()

                    correct_caption = QLabel("Correct Answer")
                    correct_caption.setFixedWidth(120)
                    correct_caption.setStyleSheet("""
                        color: #64748B;
                        font-size: 9pt;
                        border: none;
                    """)

                    correct_value = QLabel(
                        correct_answer if correct_answer
                        else "(Unavailable)"
                    )
                    correct_value.setWordWrap(True)
                    correct_value.setStyleSheet("""
                        color: #15803D;
                        font-size: 11pt;
                        font-weight: bold;
                        border: none;
                    """)

                    correct_row.addWidget(correct_caption)
                    correct_row.addWidget(correct_value, 1)

                    answer_layout.addLayout(correct_row)

                # Marks

                mark_label = QLabel(mark_text)
                mark_label.setAlignment(Qt.AlignRight)
                mark_label.setStyleSheet(f"""
                    color: {status_color};
                    font-size: 9pt;
                    font-weight: bold;
                    border: none;
                """)

                answer_layout.addWidget(mark_label)

                card_layout.addWidget(answer_card)

            # Question score

            correct_count = result.get("correct_count", 0)
            total_count = result.get("total_count", 0)

            question_score = QLabel(
                f"Question Score: {correct_count} / {total_count}"
            )

            question_score.setAlignment(Qt.AlignRight)
            question_score.setStyleSheet("""
                color: #4338CA;
                font-size: 10pt;
                font-weight: bold;
                border: none;
            """)

            card_layout.addWidget(question_score)

            results_layout.addWidget(card)

        results_layout.addStretch()

        scroll.setWidget(container)
        main_layout.addWidget(scroll, 1)

        # ==============================
        # BOTTOM BUTTONS
        # ==============================

        button_layout = QHBoxLayout()

        close_button = QPushButton("Close")
        close_button.setCursor(Qt.PointingHandCursor)
        close_button.setStyleSheet("""
            QPushButton {
                background-color: #E2E8F0;
                color: #334155;
            }
            QPushButton:hover {
                background-color: #CBD5E1;
            }
        """)

        close_button.clicked.connect(dialog.reject)

        new_round_button = QPushButton("↻  Start New Round")
        new_round_button.setCursor(Qt.PointingHandCursor)
        new_round_button.setStyleSheet("""
            QPushButton {
                background-color: #4F46E5;
                color: white;
            }
            QPushButton:hover {
                background-color: #3730A3;
            }
        """)

        new_round_button.clicked.connect(
            lambda: self.start_new_practice_round(dialog)
        )

        button_layout.addStretch()
        button_layout.addWidget(close_button)
        button_layout.addWidget(new_round_button)

        main_layout.addLayout(button_layout)

        self.practice_results_dialog = dialog

        # Show maximized
        dialog.showMaximized()
        dialog.exec_()

    # ======================================================
    # START A NEW ROUND
    # ======================================================

    def start_new_practice_round(self, dialog=None):

        self.practice_results = []

        self.practice_correct_count = 0
        self.practice_checked_count = 0

        self.practice_checked = False

        self.practice_current_entry = None
        self.practice_previous_entry_id = None

        self.practice_answer_widgets = {}

        if dialog is not None:
            dialog.accept()

        self.reset_practice_question_cycle()

        self.practice_score_label.setText(
            "Score: 0 correct / 0 checked"
        )

        self.practice_feedback_label.setText("")

        self.practice_check_button.setEnabled(True)

        self.next_practice_question()
