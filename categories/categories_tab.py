from PyQt5.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QTableWidget, QFrame, QStackedWidget,
    QSizePolicy, QWidget, QComboBox, QCheckBox,
    QHeaderView, QAbstractItemView
)
from PyQt5.QtCore import Qt

from .table_helpers import CategoriesTableHelpers
from .category_operations import CategoryOperations
from .subcategory_operations import SubcategoryOperations
from .type_operations import TypeOperations
from .language_operations import LanguageOperations


class CategoriesTabMixin(
    CategoriesTableHelpers,
    CategoryOperations,
    SubcategoryOperations,
    TypeOperations,
    LanguageOperations
):

    def build_categories(self):

        self._table_selectors = {}

        root = QVBoxLayout(self.categories_tab)
        root.setContentsMargins(26, 24, 26, 24)
        root.setSpacing(18)

        nav = QHBoxLayout()
        nav.setSpacing(10)

        self.category_nav_button = QPushButton("Categories")
        self.subcategory_nav_button = QPushButton("Subcategories")
        self.type_nav_button = QPushButton("Vocabulary types")
        self.language_nav_button = QPushButton("Languages")

        for button in (
            self.category_nav_button,
            self.subcategory_nav_button,
            self.type_nav_button,
            self.language_nav_button
        ):
            button.setObjectName("sectionNav")
            button.setCheckable(True)
            button.setMinimumHeight(42)
            nav.addWidget(button)

        nav.addStretch()
        root.addLayout(nav)

        self.category_pages = QStackedWidget()
        self.category_pages.setSizePolicy(
            QSizePolicy.Expanding,
            QSizePolicy.Expanding
        )
        root.addWidget(self.category_pages, 1)

        def make_page(title, edit_label, delete_label):

            page = QWidget()
            page_layout = QVBoxLayout(page)
            page_layout.setContentsMargins(0, 8, 0, 0)
            page_layout.setSpacing(14)

            section_title = QLabel(title)
            section_title.setObjectName("sectionHeading")
            page_layout.addWidget(section_title)

            editor_card = QFrame()
            editor_card.setObjectName("editorCard")
            editor_card.setAttribute(Qt.WA_StyledBackground, True)

            editor_layout = QHBoxLayout(editor_card)
            editor_layout.setContentsMargins(16, 14, 16, 14)
            editor_layout.setSpacing(10)

            page_layout.addWidget(editor_card)

            table = QTableWidget()
            table.setObjectName("managementTable")
            page_layout.addWidget(table, 1)

            footer = QHBoxLayout()
            footer.setSpacing(10)

            select_all = QCheckBox("Select all")
            select_all.setObjectName("selectAllCheckbox")
            select_all.setCursor(Qt.PointingHandCursor)
            select_all.setTristate(True)

            edit_button = QPushButton(edit_label)
            edit_button.setObjectName("secondaryButton")
            edit_button.setMinimumHeight(38)

            delete_button = QPushButton(delete_label)
            delete_button.setObjectName("dangerButton")
            delete_button.setMinimumHeight(38)

            footer.addWidget(select_all)
            footer.addStretch()
            footer.addWidget(edit_button)
            footer.addWidget(delete_button)

            page_layout.addLayout(footer)

            return (
                page, editor_layout, table,
                select_all, edit_button, delete_button
            )

        # =====================================================
        # CATEGORIES
        # =====================================================

        (
            page, editor, self.category_table,
            self.category_select_all,
            edit_button, delete_button
        ) = make_page(
            "Categories", "Edit selected", "Delete selected"
        )

        self.setup_management_table(
            self.category_table,
            ["ID", "Category name", "Vocabulary count", "Actions"]
        )

        self._table_selectors[self.category_table] = (
            self.category_select_all
        )

        self.category_select_all.clicked.connect(
            lambda checked: self.toggle_all_checkboxes(
                self.category_table, checked
            )
        )

        self.new_category_edit = QLineEdit()
        self.new_category_edit.setPlaceholderText(
            "Enter category name..."
        )
        self.new_category_edit.setMinimumHeight(42)

        add_button = QPushButton("＋ Add category")
        add_button.setObjectName("primaryButton")
        add_button.setMinimumHeight(42)

        editor.addWidget(self.new_category_edit, 1)
        editor.addWidget(add_button)

        add_button.clicked.connect(self.add_category)
        edit_button.clicked.connect(self.edit_category)
        delete_button.clicked.connect(
            self.delete_selected_categories
        )

        self.category_pages.addWidget(page)

        # =====================================================
        # SUBCATEGORIES
        # =====================================================

        (
            page, editor, self.subcategory_table,
            self.subcategory_select_all,
            edit_button, delete_button
        ) = make_page(
            "Subcategories", "Edit selected", "Delete selected"
        )

        self.setup_management_table(
            self.subcategory_table,
            [
                "ID", "Subcategory name",
                "Parent category", "Vocabulary count", "Actions"
            ]
        )

        self._table_selectors[self.subcategory_table] = (
            self.subcategory_select_all
        )

        self.subcategory_select_all.clicked.connect(
            lambda checked: self.toggle_all_checkboxes(
                self.subcategory_table, checked
            )
        )

        self.subcategory_parent_combo = QComboBox()
        self.subcategory_parent_combo.setMinimumHeight(42)
        self.subcategory_parent_combo.setMinimumWidth(190)

        self.new_subcategory_edit = QLineEdit()
        self.new_subcategory_edit.setPlaceholderText(
            "Enter subcategory name..."
        )
        self.new_subcategory_edit.setMinimumHeight(42)

        add_button = QPushButton("＋ Add subcategory")
        add_button.setObjectName("primaryButton")
        add_button.setMinimumHeight(42)

        editor.addWidget(self.subcategory_parent_combo)
        editor.addWidget(self.new_subcategory_edit, 1)
        editor.addWidget(add_button)

        add_button.clicked.connect(self.add_subcategory)
        edit_button.clicked.connect(self.edit_subcategory)
        delete_button.clicked.connect(
            self.delete_selected_subcategories
        )

        self.category_pages.addWidget(page)

        # =====================================================
        # TYPES
        # =====================================================

        (
            page, editor, self.type_table,
            self.type_select_all,
            edit_button, delete_button
        ) = make_page(
            "Vocabulary types", "Edit selected", "Delete selected"
        )

        self.setup_management_table(
            self.type_table,
            ["ID", "Type name", "Actions"]
        )

        self._table_selectors[self.type_table] = (
            self.type_select_all
        )

        self.type_select_all.clicked.connect(
            lambda checked: self.toggle_all_checkboxes(
                self.type_table, checked
            )
        )

        self.new_type_edit = QLineEdit()
        self.new_type_edit.setPlaceholderText(
            "Enter type name..."
        )
        self.new_type_edit.setMinimumHeight(42)

        add_button = QPushButton("＋ Add type")
        add_button.setObjectName("primaryButton")
        add_button.setMinimumHeight(42)

        editor.addWidget(self.new_type_edit, 1)
        editor.addWidget(add_button)

        add_button.clicked.connect(self.add_type)
        edit_button.clicked.connect(self.edit_type)
        delete_button.clicked.connect(
            self.delete_selected_types
        )

        self.category_pages.addWidget(page)

        # =====================================================
        # LANGUAGES
        # =====================================================

        (
            page, editor, self.language_table,
            self.language_select_all,
            edit_button, delete_button
        ) = make_page(
            "Languages", "Edit selected", "Delete selected"
        )

        self.setup_management_table(
            self.language_table,
            ["ID", "Language name", "Actions"]
        )

        self._table_selectors[self.language_table] = (
            self.language_select_all
        )

        self.language_select_all.clicked.connect(
            lambda checked: self.toggle_all_checkboxes(
                self.language_table, checked
            )
        )

        self.new_language_edit = QLineEdit()
        self.new_language_edit.setPlaceholderText(
            "Enter language name..."
        )
        self.new_language_edit.setMinimumHeight(42)

        add_button = QPushButton("＋ Add language")
        add_button.setObjectName("primaryButton")
        add_button.setMinimumHeight(42)

        editor.addWidget(self.new_language_edit, 1)
        editor.addWidget(add_button)

        add_button.clicked.connect(self.add_language)
        edit_button.clicked.connect(self.edit_language)
        delete_button.clicked.connect(
            self.delete_selected_languages
        )

        self.category_pages.addWidget(page)

        # =====================================================
        # NAVIGATION
        # =====================================================

        def show_section(index):

            self.category_pages.setCurrentIndex(index)

            buttons = (
                self.category_nav_button,
                self.subcategory_nav_button,
                self.type_nav_button,
                self.language_nav_button
            )

            for i, button in enumerate(buttons):
                button.setChecked(i == index)

        self.category_nav_button.clicked.connect(
            lambda: show_section(0)
        )
        self.subcategory_nav_button.clicked.connect(
            lambda: show_section(1)
        )
        self.type_nav_button.clicked.connect(
            lambda: show_section(2)
        )
        self.language_nav_button.clicked.connect(
            lambda: show_section(3)
        )

        show_section(0)

        self.apply_categories_style()

    # =====================================================
    # STYLING
    # =====================================================

    def apply_categories_style(self):

        self.categories_tab.setStyleSheet("""
            QWidget {
                font-family: "Segoe UI", Arial;
                font-size: 10pt;
                color: #202938;
            }

            QLabel#sectionHeading {
                font-size: 16pt;
                font-weight: 650;
                color: #202b3c;
            }

            QPushButton#sectionNav {
                background: #edf1f7;
                color: #536176;
                border: 2px solid #c5d1e0;
                border-radius: 9px;
                padding: 9px 16px;
                font-weight: 600;
            }

            QPushButton#sectionNav:checked {
                background: #2859c5;
                color: white;
                border: 2px solid #1e469e;
            }

            QFrame#editorCard {
                background: #f7f9fc;
                border: 2px solid #b8c7d9;
                border-radius: 12px;
            }

            QLineEdit, QComboBox {
                background: white;
                border: 2px solid #b8c7d9;
                border-radius: 8px;
                padding: 8px 11px;
                color: #202938;
            }

            QPushButton#primaryButton {
                background: #2859c5;
                color: white;
                border: 2px solid #1e469e;
                border-radius: 8px;
                padding: 8px 16px;
                font-weight: 600;
            }

            QPushButton#secondaryButton {
                background: #edf1f7;
                color: #202938;
                border: 2px solid #b8c7d9;
                border-radius: 8px;
                padding: 8px 14px;
                font-weight: 600;
            }

            QPushButton#dangerButton {
                background: #fff1f0;
                color: #bd3b36;
                border: 2px solid #e5a9a4;
                border-radius: 8px;
                padding: 8px 14px;
                font-weight: 600;
            }

            QPushButton#rowEditButton {
                background: #e8f0ff;
                color: #2859c5;
                border: 2px solid #9ebcf5;
                border-radius: 6px;
                padding: 4px 10px;
                font-weight: 600;
            }

            QPushButton#rowDeleteButton {
                background: #fff0ef;
                color: #c03935;
                border: 2px solid #e5a9a4;
                border-radius: 6px;
                padding: 4px 10px;
                font-weight: 600;
            }

            QCheckBox#selectAllCheckbox {
                color: #2859c5;
                font-weight: 600;
                spacing: 7px;
            }

            QTableWidget#managementTable {
                background: white;
                alternate-background-color: #f7f9fc;
                border: 2px solid #9fb3c8;
                border-radius: 10px;
                padding: 4px;
                gridline-color: #b8c7d9;
            }

            QTableWidget#managementTable::item {
                border-bottom: 2px solid #c8d4e3;
                border-right: 2px solid #d5dfec;
                padding: 6px 10px;
            }

            QTableWidget#managementTable::item:last-child {
                border-right: none;
            }

            QHeaderView::section {
                background: #e9eff7;
                color: #2c3a4f;
                border: none;
                border-bottom: 2px solid #9fb3c8;
                border-right: 2px solid #b8c7d9;
                padding: 11px 8px;
                font-weight: 650;
            }

            QHeaderView::section:last {
                border-right: none;
            }
        """)

    # =====================================================
    # REFRESH TABLES
    # =====================================================

    def refresh_categories(self):

        self.refresh_category_table()
        self.refresh_subcategory_table()
        self.refresh_type_table()
        self.refresh_language_table()

    # =====================================================
    # CATEGORY TABLE
    # =====================================================

    def refresh_category_table(self):

        selected_ids = set(self.selected_ids(self.category_table))
        categories = self.data.get("categories", [])

        self.category_table.setRowCount(len(categories))

        for row, category in enumerate(categories):

            count = sum(
                1 for item in self.data.get("vocabulary", [])
                if item.get("categoryId") == category["id"]
            )

            values = [
                (category["id"], "#8993a4", True),
                (category["name"], "#2859c5", True),
                (count, "#15936b", True)
            ]

            self.add_table_row(
                self.category_table, row, values,
                self.edit_category_row, self.delete_category_row,
                selected_ids
            )

        self.update_select_all_state(self.category_table)

        current_id = self.subcategory_parent_combo.currentData()

        self.subcategory_parent_combo.blockSignals(True)
        self.subcategory_parent_combo.clear()

        for category in categories:
            self.subcategory_parent_combo.addItem(
                category["name"], category["id"]
            )

        index = self.subcategory_parent_combo.findData(current_id)

        if index >= 0:
            self.subcategory_parent_combo.setCurrentIndex(index)

        self.subcategory_parent_combo.blockSignals(False)

    # =====================================================
    # SUBCATEGORY TABLE
    # =====================================================

    def refresh_subcategory_table(self):

        selected_ids = set(self.selected_ids(self.subcategory_table))
        subcategories = self.data.get("subcategories", [])

        category_names = {
            item["id"]: item["name"]
            for item in self.data.get("categories", [])
        }

        self.subcategory_table.setRowCount(len(subcategories))

        for row, subcategory in enumerate(subcategories):

            count = sum(
                1 for item in self.data.get("vocabulary", [])
                if item.get("subcategoryId") == subcategory["id"]
            )

            values = [
                (subcategory["id"], "#8993a4", True),
                (subcategory["name"], "#2859c5", True),
                (
                    category_names.get(
                        subcategory["categoryId"], "Unknown"
                    ),
                    "#8957b2", False
                ),
                (count, "#15936b", True)
            ]

            self.add_table_row(
                self.subcategory_table, row, values,
                self.edit_subcategory_row,
                self.delete_subcategory_row,
                selected_ids
            )

        self.update_select_all_state(self.subcategory_table)

    # =====================================================
    # TYPE TABLE
    # =====================================================

    def refresh_type_table(self):

        selected_ids = set(self.selected_ids(self.type_table))
        types = self.data.get("types", [])

        self.type_table.setRowCount(len(types))

        for row, vocabulary_type in enumerate(types):

            values = [
                (vocabulary_type["id"], "#8993a4", True),
                (vocabulary_type["name"], "#2859c5", True)
            ]

            self.add_table_row(
                self.type_table, row, values,
                self.edit_type_row, self.delete_type_row,
                selected_ids
            )

        self.update_select_all_state(self.type_table)

    # =====================================================
    # LANGUAGE TABLE
    # =====================================================

    def refresh_language_table(self):

        selected_ids = set(self.selected_ids(self.language_table))
        languages = self.data.get("languages", [])

        self.language_table.setRowCount(len(languages))

        for row, language in enumerate(languages):

            values = [
                (language["id"], "#8993a4", True),
                (language["name"], "#2859c5", True)
            ]

            self.add_table_row(
                self.language_table, row, values,
                self.edit_language_row,
                self.delete_language_row,
                selected_ids
            )

        self.update_select_all_state(self.language_table)