
from PyQt5.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QComboBox, QTableWidget, QHeaderView,
    QAbstractItemView, QWidget, QLineEdit,
    QStackedWidget, QToolButton
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont


class VocabularyWorkspaceUIMixin:

    # ==================================================
    # MODERN INPUT STYLING
    # ==================================================

    def modern_input_style(self):

        return """
            QLineEdit {
                background-color: #F1F5F9;
                color: #1E293B;
                border: 1px solid #CBD5E1;
                border-radius: 8px;
                padding: 9px 12px;
                font-size: 14px;
                selection-background-color: #3B82F6;
            }

            QLineEdit:hover {
                background-color: #FFFFFF;
                border: 1px solid #94A3B8;
            }

            QLineEdit:focus {
                background-color: #FFFFFF;
                border: 2px solid #3B82F6;
            }

            QLineEdit:disabled {
                background-color: #E2E8F0;
                color: #94A3B8;
            }
        """

    # ==================================================
    # BUTTON STYLING
    # ==================================================

    def modern_button_style(
        self,
        color="#2563EB",
        hover="#1D4ED8"
    ):

        return f"""
            QPushButton {{
                background-color: {color};
                color: white;
                border: none;
                border-radius: 8px;
                padding: 9px 16px;
                font-size: 13px;
                font-weight: bold;
            }}

            QPushButton:hover {{
                background-color: {hover};
            }}

            QPushButton:pressed {{
                background-color: #1E40AF;
            }}

            QPushButton:disabled {{
                background-color: #CBD5E1;
                color: #64748B;
            }}
        """

    # ==================================================
    # MAIN UI
    # ==================================================

    def build_ui(self):

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(18, 18, 18, 18)
        main_layout.setSpacing(14)

        heading_layout = QHBoxLayout()

        heading = QLabel("📚 Vocabulary Workspace")
        heading.setFont(QFont("Arial", 20, QFont.Bold))
        heading.setStyleSheet("color: #1E293B;")

        heading_layout.addWidget(heading)
        heading_layout.addStretch()

        self.mode_label = QLabel("Choose an operation")

        self.mode_label.setStyleSheet("""
            color: #2563EB;
            font-weight: bold;
            font-size: 13px;
        """)

        heading_layout.addWidget(self.mode_label)

        main_layout.addLayout(heading_layout)

        self.stack = QStackedWidget()
        main_layout.addWidget(self.stack)

        self.build_home_page()
        self.build_editor_page()

        self.stack.setCurrentWidget(self.home_page)

    # ==================================================
    # HOME PAGE
    # ==================================================

    def build_home_page(self):

        self.home_page = QWidget()
        layout = QVBoxLayout(self.home_page)

        layout.addStretch()

        title = QLabel("Manage Vocabulary")
        title.setAlignment(Qt.AlignCenter)
        title.setFont(QFont("Arial", 24, QFont.Bold))
        title.setStyleSheet("color: #1E293B;")

        description = QLabel(
            "Create new vocabulary or edit your complete "
            "vocabulary library using filters and a "
            "spreadsheet-style editor."
        )

        description.setAlignment(Qt.AlignCenter)

        description.setStyleSheet("""
            color: #64748B;
            font-size: 14px;
        """)

        layout.addWidget(title)
        layout.addWidget(description)

        layout.addSpacing(35)

        buttons = QHBoxLayout()

        create_button = QPushButton(
            "＋ Create New Vocabulary"
        )

        edit_button = QPushButton(
            "✏ Edit Existing Vocabulary"
        )

        for button in (create_button, edit_button):

            button.setMinimumHeight(75)
            button.setMinimumWidth(280)

            button.setStyleSheet(
                self.modern_button_style()
            )

        create_button.clicked.connect(self.create_new)
        edit_button.clicked.connect(self.show_existing)

        buttons.addStretch()
        buttons.addWidget(create_button)
        buttons.addWidget(edit_button)
        buttons.addStretch()

        layout.addLayout(buttons)

        layout.addStretch()

        self.stack.addWidget(self.home_page)

    # ==================================================
    # EDITOR PAGE
    # ==================================================

    def build_editor_page(self):

        self.editor_page = QWidget()
        layout = QVBoxLayout(self.editor_page)
        layout.setSpacing(12)

        # ==============================================
        # TITLE AND TOOLBAR
        # ==============================================

        toolbar = QHBoxLayout()

        self.editor_title = QLabel()

        self.editor_title.setFont(
            QFont("Arial", 16, QFont.Bold)
        )

        self.editor_title.setStyleSheet(
            "color: #1E293B;"
        )

        self.search_edit = QLineEdit()

        self.search_edit.setPlaceholderText(
            "Search words or pronunciations..."
        )

        self.search_edit.setMinimumWidth(260)
        self.search_edit.setMinimumHeight(38)

        self.search_edit.setStyleSheet(
            self.modern_input_style()
        )

        self.search_edit.textChanged.connect(
            self.apply_filters
        )

        self.add_row_button = QPushButton("＋ Add Row")
        self.save_button = QPushButton("💾 Save")
        self.back_button = QPushButton("← Back")

        self.add_row_button.setStyleSheet(
            self.modern_button_style(
                "#0D9488", "#0F766E"
            )
        )

        self.save_button.setStyleSheet(
            self.modern_button_style(
                "#2563EB", "#1D4ED8"
            )
        )

        self.back_button.setStyleSheet(
            self.modern_button_style(
                "#64748B", "#475569"
            )
        )

        # ==============================================
        # FILTER ICON BUTTON
        # ==============================================

        self.filter_toggle_button = QToolButton()

        self.filter_toggle_button.setText("☰")

        self.filter_toggle_button.setToolTip(
            "Show or hide vocabulary filters"
        )

        self.filter_toggle_button.setCheckable(True)

        self.filter_toggle_button.setFixedSize(40, 38)

        self.filter_toggle_button.setStyleSheet("""
            QToolButton {
                background-color: #EFF6FF;
                color: #2563EB;
                border: 1px solid #BFDBFE;
                border-radius: 8px;
                font-size: 19px;
                font-weight: bold;
            }

            QToolButton:hover {
                background-color: #DBEAFE;
                border: 1px solid #60A5FA;
            }

            QToolButton:checked {
                background-color: #2563EB;
                color: white;
                border: 1px solid #2563EB;
            }

            QToolButton:pressed {
                background-color: #1D4ED8;
                color: white;
            }
        """)

        # ==============================================
        # BUTTON CONNECTIONS
        # ==============================================

        self.add_row_button.clicked.connect(
            self.add_vocabulary_row
        )

        self.save_button.clicked.connect(
            self.save_all
        )

        self.back_button.clicked.connect(
            self.go_home
        )

        # ==============================================
        # TOOLBAR LAYOUT
        # ==============================================

        toolbar.addWidget(self.editor_title)
        toolbar.addStretch()
        toolbar.addWidget(self.search_edit)
        toolbar.addWidget(self.add_row_button)
        toolbar.addWidget(self.save_button)

        # Filter icon immediately after Save
        toolbar.addWidget(self.filter_toggle_button)

        toolbar.addWidget(self.back_button)

        layout.addLayout(toolbar)

        # ==============================================
        # FILTER CONTAINER
        # ==============================================

        self.filter_container = QWidget()

        filter_container_layout = QVBoxLayout(
            self.filter_container
        )

        filter_container_layout.setContentsMargins(
            0, 5, 0, 5
        )

        filter_container_layout.setSpacing(8)

        filter_heading = QLabel("Filter Vocabulary")

        filter_heading.setFont(
            QFont("Arial", 11, QFont.Bold)
        )

        filter_heading.setStyleSheet(
            "color: #334155;"
        )

        filter_container_layout.addWidget(
            filter_heading
        )

        filter_layout = QHBoxLayout()
        filter_layout.setSpacing(10)

        self.category_filter = QComboBox()
        self.subcategory_filter = QComboBox()
        self.type_filter = QComboBox()

        self.category_filter.addItem(
            "All Categories", None
        )

        self.subcategory_filter.addItem(
            "All Subcategories", None
        )

        self.type_filter.addItem(
            "All Types", None
        )

        # Populate categories

        for category in self.data.get("categories", []):

            self.category_filter.addItem(
                category["name"],
                category["id"]
            )

        # Populate types

        for vocabulary_type in self.data.get("types", []):

            self.type_filter.addItem(
                vocabulary_type["name"],
                vocabulary_type["name"]
            )

        # Filter signals

        self.category_filter.currentIndexChanged.connect(
            self.category_filter_changed
        )

        self.subcategory_filter.currentIndexChanged.connect(
            self.apply_filters
        )

        self.type_filter.currentIndexChanged.connect(
            self.apply_filters
        )

        # Combo styling

        self.style_combo(self.category_filter)
        self.style_combo(self.subcategory_filter)
        self.style_combo(self.type_filter)

        # Filter layout

        filter_layout.addWidget(QLabel("Category:"))
        filter_layout.addWidget(
            self.category_filter, 2
        )

        filter_layout.addWidget(QLabel("Subcategory:"))
        filter_layout.addWidget(
            self.subcategory_filter, 2
        )

        filter_layout.addWidget(QLabel("Type:"))
        filter_layout.addWidget(
            self.type_filter, 2
        )

        filter_container_layout.addLayout(
            filter_layout
        )

        # Hidden by default

        self.filter_container.hide()

        layout.addWidget(self.filter_container)

        # Toggle filter visibility

        self.filter_toggle_button.toggled.connect(
            self.filter_container.setVisible
        )

        # ==============================================
        # INSTRUCTIONS
        # ==============================================

        help_label = QLabel(
            "Edit vocabulary directly in the spreadsheet. "
            "Enter the word in the upper box and pronunciation "
            "in the lower box. Changes are saved automatically."
        )

        help_label.setStyleSheet("""
            color: #64748B;
            padding: 5px;
            font-size: 12px;
        """)

        layout.addWidget(help_label)

        # ==============================================
        # TABLE
        # ==============================================

        self.table = QTableWidget()

        column_count = len(self.languages) + 3

        self.table.setColumnCount(column_count)

        headers = [
            language["name"]
            for language in self.languages
        ]

        headers.extend([
            "Category",
            "Subcategory",
            "Type"
        ])

        self.table.setHorizontalHeaderLabels(headers)

        self.table.setAlternatingRowColors(True)

        self.table.setSelectionBehavior(
            QAbstractItemView.SelectItems
        )

        self.table.setSelectionMode(
            QAbstractItemView.SingleSelection
        )

        self.table.setEditTriggers(
            QAbstractItemView.NoEditTriggers
        )

        self.table.setSortingEnabled(False)

        self.table.horizontalHeader().setSectionsMovable(
            False
        )

        self.table.horizontalHeader().setStretchLastSection(
            False
        )

        # ==============================================
        # LANGUAGE COLUMNS: 300 PIXELS
        # ==============================================

        for column in range(len(self.languages)):

            self.table.setColumnWidth(column, 300)

            self.table.horizontalHeader().setSectionResizeMode(
                column,
                QHeaderView.Interactive
            )

        # ==============================================
        # INFORMATION COLUMNS
        # ==============================================

        for column in range(
            len(self.languages), column_count
        ):

            self.table.setColumnWidth(column, 160)

            self.table.horizontalHeader().setSectionResizeMode(
                column,
                QHeaderView.Interactive
            )

        self.table.verticalHeader().setDefaultSectionSize(95)

        self.table.setHorizontalScrollMode(
            QAbstractItemView.ScrollPerPixel
        )

        self.table.setVerticalScrollMode(
            QAbstractItemView.ScrollPerPixel
        )

        self.table.setStyleSheet("""
            QTableWidget {
                background-color: #FFFFFF;
                alternate-background-color: #F8FAFC;
                gridline-color: #E2E8F0;
                color: #1E293B;
                font-size: 13px;
                selection-background-color: #DBEAFE;
                selection-color: #1E293B;
                border: 1px solid #E2E8F0;
                border-radius: 8px;
            }

            QHeaderView::section {
                background-color: #EFF6FF;
                color: #1E3A8A;
                font-weight: bold;
                padding: 12px;
                border: 1px solid #DBEAFE;
            }

            QTableCornerButton::section {
                background-color: #EFF6FF;
                border: 1px solid #DBEAFE;
            }

            QTableWidget QScrollBar:vertical {
                background: #F1F5F9;
                width: 10px;
                margin: 0px;
            }

            QTableWidget QScrollBar::handle:vertical {
                background: #94A3B8;
                border-radius: 5px;
                min-height: 25px;
            }

            QTableWidget QScrollBar::handle:vertical:hover {
                background: #64748B;
            }

            QTableWidget QScrollBar:horizontal {
                background: #F1F5F9;
                height: 10px;
                margin: 0px;
            }

            QTableWidget QScrollBar::handle:horizontal {
                background: #94A3B8;
                border-radius: 5px;
                min-width: 25px;
            }

            QTableWidget QScrollBar::handle:horizontal:hover {
                background: #64748B;
            }
        """)

        layout.addWidget(self.table)

        # ==============================================
        # FOOTER
        # ==============================================

        self.count_label = QLabel()

        self.count_label.setStyleSheet("""
            color: #475569;
            font-size: 12px;
            font-weight: bold;
            padding: 5px;
        """)

        layout.addWidget(self.count_label)

        self.stack.addWidget(self.editor_page)

    # ==================================================
    # COMBO BOX STYLING
    # ==================================================

    def style_combo(self, combo):

        combo.setMinimumHeight(38)

        combo.setStyleSheet("""
            QComboBox {
                padding: 7px 10px;
                border: 1px solid #CBD5E1;
                border-radius: 8px;
                background-color: #F1F5F9;
                color: #1E293B;
                font-size: 13px;
            }

            QComboBox:hover {
                background-color: #FFFFFF;
                border: 1px solid #94A3B8;
            }

            QComboBox:focus {
                background-color: #FFFFFF;
                border: 2px solid #3B82F6;
            }

            QComboBox QAbstractItemView {
                background-color: #FFFFFF;
                color: #1E293B;
                border: 1px solid #CBD5E1;
                selection-background-color: #DBEAFE;
                selection-color: #1E40AF;
                padding: 5px;
            }
        """)
