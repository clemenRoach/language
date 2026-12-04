
from PyQt5.QtWidgets import (
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QToolButton,
    QLineEdit,
    QComboBox,
    QWidget,
    QDialog
)

from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont

from vocabulary_table import VocabularyTableMixin
from vocabulary_actions import VocabularyActionsMixin
from vocabulary_workspace_dialog import VocabularyWorkspaceDialog


class VocabularyTabMixin(
    VocabularyTableMixin,
    VocabularyActionsMixin
):

    # ==================================================
    # MODERN THEME
    # ==================================================

    def vocabulary_theme(self):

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

            QPushButton {
                background-color: #4F46E5;
                color: #FFFFFF;
                border: 1px solid #4338CA;
                border-radius: 8px;
                padding: 9px 15px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #4338CA;
                border: 1px solid #3730A3;
            }

            QPushButton:pressed {
                background-color: #3730A3;
            }

            QPushButton:disabled {
                background-color: #A5B4FC;
                color: #E0E7FF;
                border: 1px solid #A5B4FC;
            }

            QLineEdit {
                background-color: #FFFFFF;
                color: #292524;
                border: 1px solid #E7DDAF;
                border-radius: 8px;
                padding: 8px 10px;
                selection-background-color: #FACC15;
                selection-color: #292524;
            }

            QLineEdit:hover {
                border: 1px solid #EAB308;
            }

            QLineEdit:focus {
                border: 2px solid #EAB308;
            }

            QTableWidget {
                background-color: #FFFFFF;
                color: #292524;
                alternate-background-color: #FFFDF5;
                gridline-color: #F1E8C8;
                border: 1px solid #E7DDAF;
                border-radius: 9px;
                selection-background-color: #FEF08A;
                selection-color: #292524;
            }

            QHeaderView::section {
                background-color: #FACC15;
                color: #292524;
                padding: 11px;
                border: none;
                border-right: 1px solid #EAB308;
                font-weight: bold;
            }

            QScrollBar:horizontal {
                background: #FFF7D6;
                height: 12px;
                border-radius: 6px;
                margin: 2px;
            }

            QScrollBar::handle:horizontal {
                background: #EAB308;
                border-radius: 6px;
                min-width: 35px;
            }

            QScrollBar::handle:horizontal:hover {
                background: #CA8A04;
            }

            QScrollBar:vertical {
                background: #FFF7D6;
                width: 12px;
                border-radius: 6px;
                margin: 2px;
            }

            QScrollBar::handle:vertical {
                background: #EAB308;
                border-radius: 6px;
                min-height: 35px;
            }

            QScrollBar::handle:vertical:hover {
                background: #CA8A04;
            }
        """

    # ==================================================
    # TOOL BUTTON STYLE
    # ==================================================

    def style_vocabulary_tool_button(self, button):

        button.setFixedSize(40, 40)
        button.setCursor(Qt.PointingHandCursor)

        button.setStyleSheet("""
            QToolButton {
                background-color: #4F46E5;
                color: white;
                border-radius: 8px;
                border: 1px solid #4338CA;
                font-size: 18px;
                font-weight: bold;
            }

            QToolButton:hover {
                background-color: #4338CA;
                border: 1px solid #3730A3;
            }

            QToolButton:pressed {
                background-color: #3730A3;
            }

            QToolButton:checked {
                background-color: #3730A3;
                border: 2px solid #EAB308;
            }
        """)

        button.setCheckable(True)

    # ==================================================
    # BUILD VOCABULARY TAB
    # ==================================================

    def build_vocabulary(self):

        layout = QVBoxLayout(self.vocabulary_tab)

        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(12)

        self.vocabulary_tab.setStyleSheet(
            self.vocabulary_theme()
        )

        # MAIN TOOLBAR

        toolbar = QHBoxLayout()
        toolbar.setSpacing(8)

        heading = QLabel("📚 Vocabulary Library")

        heading.setFont(
            QFont("Segoe UI", 18, QFont.Bold)
        )

        heading.setStyleSheet("""
            QLabel {
                color: #292524;
                font-size: 20px;
                font-weight: bold;
                padding: 4px;
            }
        """)

        toolbar.addWidget(heading)
        toolbar.addStretch()

        # SEARCH BUTTON

        self.search_toggle = QToolButton()
        self.search_toggle.setText("🔍")
        self.search_toggle.setToolTip("Show / Hide Search")

        self.style_vocabulary_tool_button(
            self.search_toggle
        )

        toolbar.addWidget(self.search_toggle)

        # FILTER BUTTON

        self.filter_toggle = QToolButton()
        self.filter_toggle.setText("☰")
        self.filter_toggle.setToolTip("Show / Hide Filters")

        self.style_vocabulary_tool_button(
            self.filter_toggle
        )

        toolbar.addWidget(self.filter_toggle)

        # ACTION BUTTON

        self.actions_toggle = QToolButton()
        self.actions_toggle.setText("⚙")
        self.actions_toggle.setToolTip(
            "Show / Hide Vocabulary Actions"
        )

        self.style_vocabulary_tool_button(
            self.actions_toggle
        )

        toolbar.addWidget(self.actions_toggle)

        layout.addLayout(toolbar)

        # SEARCH CONTAINER

        self.vocabulary_search_container = QWidget()

        search_layout = QHBoxLayout(
            self.vocabulary_search_container
        )

        search_layout.setContentsMargins(0, 0, 0, 0)

        self.search_edit = QLineEdit()

        self.search_edit.setPlaceholderText(
            "Search words, pronunciations, categories..."
        )

        self.search_edit.setMinimumHeight(40)

        self.search_edit.textChanged.connect(
            self.refresh_vocabulary
        )

        search_layout.addWidget(self.search_edit)

        self.vocabulary_search_container.setVisible(False)

        layout.addWidget(
            self.vocabulary_search_container
        )

        # FILTER CONTAINER

        self.vocabulary_filter_container = QWidget()

        filter_layout = QHBoxLayout(
            self.vocabulary_filter_container
        )

        filter_layout.setContentsMargins(0, 0, 0, 0)
        filter_layout.setSpacing(8)

        self.category_filter = QComboBox()
        self.category_filter.setMinimumWidth(150)

        self.style_vocabulary_combo(
            self.category_filter
        )

        self.subcategory_filter = QComboBox()
        self.subcategory_filter.setMinimumWidth(150)

        self.style_vocabulary_combo(
            self.subcategory_filter
        )

        self.type_filter = QComboBox()
        self.type_filter.setMinimumWidth(130)

        self.style_vocabulary_combo(
            self.type_filter
        )

        filter_layout.addWidget(self.category_filter, 1)
        filter_layout.addWidget(self.subcategory_filter, 1)
        filter_layout.addWidget(self.type_filter, 1)

        self.vocabulary_filter_container.setVisible(False)

        layout.addWidget(
            self.vocabulary_filter_container
        )

        self.category_filter.currentIndexChanged.connect(
            self.on_vocabulary_category_filter_changed
        )

        self.subcategory_filter.currentIndexChanged.connect(
            self.refresh_vocabulary
        )

        self.type_filter.currentIndexChanged.connect(
            self.refresh_vocabulary
        )

        # ACTION CONTAINER

        self.vocabulary_actions_container = QWidget()

        actions_layout = QHBoxLayout(
            self.vocabulary_actions_container
        )

        actions_layout.setContentsMargins(0, 0, 0, 0)
        actions_layout.setSpacing(8)

        self.add_vocab_button = QPushButton(
            "＋ Add Vocabulary"
        )

        self.edit_vocab_button = QPushButton(
            "✏ Edit Selected"
        )

        self.delete_vocab_button = QPushButton(
            "🗑 Delete Selected"
        )

        self.workspace_vocab_button = QPushButton(
            "📚 Open Vocabulary Workspace"
        )

        self.add_vocab_button.clicked.connect(
            self.add_vocabulary
        )

        self.edit_vocab_button.clicked.connect(
            self.edit_vocabulary
        )

        self.delete_vocab_button.clicked.connect(
            self.delete_vocabulary
        )

        self.workspace_vocab_button.clicked.connect(
            self.open_vocabulary_workspace
        )

        actions_layout.addWidget(self.add_vocab_button)
        actions_layout.addWidget(self.edit_vocab_button)
        actions_layout.addWidget(self.delete_vocab_button)
        actions_layout.addWidget(self.workspace_vocab_button)
        actions_layout.addStretch()

        self.vocabulary_actions_container.setVisible(False)

        layout.addWidget(
            self.vocabulary_actions_container
        )

        # TOOLBAR CONNECTIONS

        self.search_toggle.clicked.connect(
            self.toggle_vocabulary_search
        )

        self.filter_toggle.clicked.connect(
            self.toggle_vocabulary_filters
        )

        self.actions_toggle.clicked.connect(
            self.toggle_vocabulary_actions
        )

        # VOCABULARY COUNT

        self.vocab_count_label = QLabel()

        self.vocab_count_label.setStyleSheet("""
            QLabel {
                color: #78716C;
                font-size: 12px;
                font-weight: bold;
                padding: 3px;
            }
        """)

        layout.addWidget(self.vocab_count_label)

        # TABLE

        self.create_vocabulary_table()

        layout.addWidget(self.vocab_table)

        # HELP LABEL

        help_label = QLabel(
            "Tip: Edit words and pronunciations directly. "
            "Change Category, Subcategory and Type using the dropdowns. "
            "Changes are saved automatically."
        )

        help_label.setStyleSheet("""
            QLabel {
                color: #78716C;
                font-size: 12px;
                padding: 4px;
            }
        """)

        layout.addWidget(help_label)

        # INITIALIZE

        self.refresh_vocabulary_filters()
        self.refresh_vocabulary()

    # ==================================================
    # TOGGLE SEARCH
    # ==================================================

    def toggle_vocabulary_search(self):

        visible = not self.vocabulary_search_container.isVisible()

        self.vocabulary_search_container.setVisible(visible)
        self.search_toggle.setChecked(visible)

        if visible:
            self.search_edit.setFocus()
        else:
            self.search_edit.clear()

    # ==================================================
    # TOGGLE FILTERS
    # ==================================================

    def toggle_vocabulary_filters(self):

        visible = not self.vocabulary_filter_container.isVisible()

        self.vocabulary_filter_container.setVisible(visible)
        self.filter_toggle.setChecked(visible)

    # ==================================================
    # TOGGLE ACTIONS
    # ==================================================

    def toggle_vocabulary_actions(self):

        visible = not self.vocabulary_actions_container.isVisible()

        self.vocabulary_actions_container.setVisible(visible)
        self.actions_toggle.setChecked(visible)

    # ==================================================
    # OPEN VOCABULARY WORKSPACE
    # ==================================================

    def open_vocabulary_workspace(self):

        dialog = VocabularyWorkspaceDialog(
            self.data,
            self
        )

        dialog.setWindowState(
            dialog.windowState() | Qt.WindowMaximized
        )

        result = dialog.exec_()

        if result == QDialog.Accepted:

            self.save_data()
            self.refresh_all()
