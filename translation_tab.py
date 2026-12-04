
from PyQt5.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QToolButton,
    QScrollArea,
    QGroupBox,
)

from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont

from translation_practice import (
    TranslationPracticeHelpersMixin,
    TranslationPracticeSettingsMixin,
    TranslationPracticeQuestionsMixin,
    TranslationPracticeAnswersMixin,
    TranslationPracticeResultsMixin,
)


class TranslationTabMixin(
    TranslationPracticeHelpersMixin,
    TranslationPracticeSettingsMixin,
    TranslationPracticeQuestionsMixin,
    TranslationPracticeAnswersMixin,
    TranslationPracticeResultsMixin,
):

    # ======================================================
    # PRACTICE THEME
    # ======================================================

    def practice_theme(self):

        return """
            QWidget {
                background-color: #FFFDF5;
                color: #292524;
                font-family: "Segoe UI";
                font-size: 10pt;
            }

            QLabel {
                color: #292524;
            }

            QGroupBox {
                background: white;
                border: 1px solid #E7DDAF;
                border-radius: 9px;
                margin-top: 10px;
                padding: 12px;
                font-weight: bold;
            }

            QGroupBox::title {
                subcontrol-origin: margin;
                left: 12px;
                padding: 0 5px;
            }

            QPushButton {
                background-color: #4F46E5;
                color: white;
                border: none;
                border-radius: 7px;
                padding: 9px 15px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #4338CA;
            }

            QPushButton:disabled {
                background-color: #A5B4FC;
                color: #E0E7FF;
            }

            QLineEdit, QComboBox {
                background: white;
                color: #292524;
                border: 1px solid #E7DDAF;
                border-radius: 7px;
                padding: 8px;
            }

            QLineEdit:focus, QComboBox:focus {
                border: 2px solid #EAB308;
            }

            QCheckBox {
                spacing: 7px;
                padding: 7px;
            }

            QScrollArea {
                border: none;
                background: transparent;
            }

            QListWidget {
                background: white;
                border: 1px solid #E7DDAF;
                border-radius: 7px;
                padding: 5px;
            }

            QListWidget::item {
                padding: 10px;
                border-bottom: 1px solid #F1F0E8;
            }

            QListWidget::item:selected {
                background: #EEF2FF;
                color: #4338CA;
            }
        """

    # ======================================================
    # BUILD TRANSLATION TAB
    # ======================================================

    def build_translation_tab(self):

        self.practice_tab.setStyleSheet(
            self.practice_theme()
        )

        layout = QVBoxLayout(self.practice_tab)
        layout.setContentsMargins(18, 15, 18, 15)
        layout.setSpacing(12)

        # ==================================================
        # STATE
        # ==================================================

        self.practice_current_entry = None
        self.practice_previous_entry_id = None

        self.practice_correct_count = 0
        self.practice_checked_count = 0

        self.practice_checked = False
        self.practice_answer_widgets = {}

        self.practice_question_language_id = None
        self.practice_answer_language_ids = []

        self.practice_settings_initialized = False

        # Question cycle state.
        self.practice_question_cycle = []
        self.practice_question_cycle_key = None
        self.practice_question_cycle_started = False

        # Results for the current round.
        self.practice_results = []

        # False = prefer word for answers.
        # True = prefer pronunciation for answers.
        self.practice_use_pronunciation = False

        # ==================================================
        # LOAD SAVED PRACTICE SETTINGS
        # ==================================================

        self.load_practice_settings()

        # ==================================================
        # SETTINGS DIALOG
        # ==================================================

        self.create_practice_settings_dialog()

        # ==================================================
        # HEADER
        # ==================================================

        header_layout = QHBoxLayout()

        heading = QLabel("🌐 Language Practice")
        heading.setFont(QFont("Segoe UI", 19, QFont.Bold))

        header_layout.addWidget(heading)
        header_layout.addStretch()

        # ==================================================
        # QUESTION LIST ICON
        # ==================================================

        self.practice_question_list_button = QToolButton()
        self.practice_question_list_button.setText("☷")

        self.practice_question_list_button.setToolTip(
            "View all available questions"
        )

        self.practice_question_list_button.setCursor(
            Qt.PointingHandCursor
        )

        self.practice_question_list_button.setFixedSize(42, 42)

        self.practice_question_list_button.setStyleSheet("""
            QToolButton {
                background: #0F766E;
                color: white;
                border: none;
                border-radius: 10px;
                font-size: 23px;
                font-weight: bold;
            }

            QToolButton:hover {
                background: #115E59;
            }
        """)

        self.practice_question_list_button.clicked.connect(
            self.open_practice_question_list
        )

        header_layout.addWidget(
            self.practice_question_list_button
        )

        # ==================================================
        # SETTINGS ICON
        # ==================================================

        self.practice_settings_button = QToolButton()
        self.practice_settings_button.setText("⚙")

        self.practice_settings_button.setToolTip(
            "Practice Language Settings"
        )

        self.practice_settings_button.setCursor(
            Qt.PointingHandCursor
        )

        self.practice_settings_button.setFixedSize(42, 42)

        self.practice_settings_button.setStyleSheet("""
            QToolButton {
                background: #4F46E5;
                color: white;
                border: none;
                border-radius: 10px;
                font-size: 21px;
                font-weight: bold;
            }

            QToolButton:hover {
                background: #3730A3;
            }
        """)

        self.practice_settings_button.clicked.connect(
            self.open_practice_settings
        )

        header_layout.addWidget(
            self.practice_settings_button
        )

        layout.addLayout(header_layout)

        # ==================================================
        # SETTINGS SUMMARY
        # ==================================================

        self.practice_settings_summary = QLabel(
            "Configure your practice languages using ⚙"
        )

        self.practice_settings_summary.setWordWrap(True)

        self.practice_settings_summary.setStyleSheet("""
            QLabel {
                background: #EEF2FF;
                color: #4338CA;
                border-radius: 7px;
                padding: 9px;
                font-weight: bold;
            }
        """)

        layout.addWidget(
            self.practice_settings_summary
        )

        # ==================================================
        # MAIN AREA
        # ==================================================

        main_area = QHBoxLayout()
        main_area.setSpacing(15)

        # ==================================================
        # QUESTION PANEL
        # ==================================================

        question_group = QGroupBox("Your Question")
        question_layout = QVBoxLayout(question_group)

        self.practice_question_label = QLabel(
            "Choose your languages and click Next Question."
        )

        self.practice_question_label.setAlignment(
            Qt.AlignCenter
        )

        self.practice_question_label.setWordWrap(True)

        self.practice_question_label.setTextFormat(
            Qt.PlainText
        )

        self.practice_question_label.setMinimumHeight(250)

        self.practice_question_label.setFont(
            QFont("Segoe UI", 45, QFont.Bold)
        )

        self.practice_question_label.setStyleSheet("""
            QLabel {
                color: #4338CA;
                background: #EEF2FF;
                border-radius: 10px;
                padding: 20px;
                font-size: 45pt;
                font-weight: bold;
            }
        """)

        question_layout.addWidget(
            self.practice_question_label
        )

        main_area.addWidget(question_group, 3)

        # ==================================================
        # ANSWER PANEL
        # ==================================================

        answer_panel = QWidget()

        answer_panel_layout = QVBoxLayout(answer_panel)

        answer_panel_layout.setContentsMargins(
            0, 0, 0, 0
        )

        answer_panel_layout.setSpacing(8)

        answer_title = QLabel("✍️ Your Answers")

        answer_title.setFont(
            QFont("Segoe UI", 14, QFont.Bold)
        )

        answer_panel_layout.addWidget(answer_title)

        answer_hint = QLabel(
            "Press Enter to check an answer and move to the next input."
        )

        answer_hint.setWordWrap(True)

        answer_hint.setStyleSheet(
            "color: #78716C; font-size: 11px;"
        )

        answer_panel_layout.addWidget(answer_hint)

        self.practice_scroll = QScrollArea()

        self.practice_scroll.setWidgetResizable(True)

        self.practice_scroll.setMinimumHeight(220)

        self.practice_answer_container = QWidget()

        self.practice_answer_layout = QVBoxLayout(
            self.practice_answer_container
        )

        self.practice_answer_layout.setContentsMargins(
            5, 5, 5, 5
        )

        self.practice_answer_layout.setSpacing(10)

        self.practice_scroll.setWidget(
            self.practice_answer_container
        )

        answer_panel_layout.addWidget(
            self.practice_scroll, 1
        )

        main_area.addWidget(answer_panel, 2)

        layout.addLayout(main_area, 1)

        # ==================================================
        # SCORE
        # ==================================================

        self.practice_score_label = QLabel(
            "Score: 0 correct / 0 checked"
        )

        self.practice_score_label.setFont(
            QFont("Segoe UI", 12, QFont.Bold)
        )

        self.practice_score_label.setStyleSheet(
            "color: #4338CA; padding: 5px;"
        )

        layout.addWidget(self.practice_score_label)

        # ==================================================
        # FEEDBACK
        # ==================================================

        self.practice_feedback_label = QLabel("")

        self.practice_feedback_label.setWordWrap(True)

        layout.addWidget(self.practice_feedback_label)

        # ==================================================
        # ACTION BUTTONS
        # ==================================================

        buttons_layout = QHBoxLayout()

        self.practice_next_button = QPushButton(
            "➡ Next Question"
        )

        self.practice_check_button = QPushButton(
            "✓ Check My Answers"
        )

        self.practice_show_all_button = QPushButton(
            "👁 Show All Answers"
        )

        self.practice_reset_button = QPushButton(
            "↻ Restart Score"
        )

        self.practice_next_button.clicked.connect(
            self.next_practice_question
        )

        self.practice_check_button.clicked.connect(
            self.check_practice_answers
        )

        self.practice_show_all_button.clicked.connect(
            self.show_all_practice_answers
        )

        self.practice_reset_button.clicked.connect(
            self.reset_practice_score
        )

        buttons_layout.addWidget(
            self.practice_next_button
        )

        buttons_layout.addWidget(
            self.practice_check_button
        )

        buttons_layout.addWidget(
            self.practice_show_all_button
        )

        buttons_layout.addWidget(
            self.practice_reset_button
        )

        layout.addLayout(buttons_layout)

        # ==================================================
        # INITIAL REFRESH
        # ==================================================

        self.refresh_practice_languages()
