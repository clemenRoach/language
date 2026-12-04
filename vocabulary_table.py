
from PyQt5.QtWidgets import (
    QComboBox, QLineEdit, QTableWidget,
    QTableWidgetItem, QWidget, QMessageBox,
    QHeaderView, QAbstractItemView,
    QVBoxLayout, QSizePolicy
)

from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QColor, QFont, QFontMetrics

from helpers import translation_for


class VocabularyTableMixin:

    # ==================================================
    # CREATE TABLE
    # ==================================================

    def create_vocabulary_table(self):

        self.vocab_table = QTableWidget()

        self.vocab_table.setSelectionBehavior(
            QAbstractItemView.SelectRows
        )

        self.vocab_table.setSelectionMode(
            QAbstractItemView.SingleSelection
        )

        self.vocab_table.setEditTriggers(
            QAbstractItemView.NoEditTriggers
        )

        self.vocab_table.setAlternatingRowColors(False)
        self.vocab_table.setWordWrap(True)

        self.vocab_table.verticalHeader().setVisible(False)

        self.vocab_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.Interactive
        )

        self.vocab_table.setHorizontalScrollMode(
            QAbstractItemView.ScrollPerPixel
        )

        self.vocab_table.setVerticalScrollMode(
            QAbstractItemView.ScrollPerPixel
        )

        self.vocab_table.setShowGrid(True)

        self.vocab_table.setStyleSheet("""
            QTableWidget {
                background-color: #FFFFFF;
                color: #292524;
                gridline-color: #F1E8C8;
                border: 1px solid #E7DDAF;
                border-radius: 9px;
                selection-background-color: #FEF08A;
                selection-color: #292524;
            }

            QHeaderView::section {
                background-color: #FACC15;
                color: #292524;
                padding: 11px 8px;
                border: none;
                border-right: 1px solid #EAB308;
                border-bottom: 2px solid #EAB308;
                font-weight: bold;
                font-size: 10pt;
            }

            QTableCornerButton::section {
                background-color: #FACC15;
                border: none;
            }
        """)

    # ==================================================
    # LANGUAGE CELL
    # ==================================================

    def create_language_cell(
        self, item, language, translation
    ):

        container = QWidget()
        container.setObjectName("LanguageCell")

        container.setStyleSheet("""
            QWidget#LanguageCell {
                background-color: #FFFDF5;
                border: 1px solid #F1E8C8;
                border-radius: 9px;
            }
        """)

        cell_layout = QVBoxLayout(container)
        cell_layout.setContentsMargins(7, 7, 7, 7)
        cell_layout.setSpacing(6)

        # WORD

        word_edit = QLineEdit(
            translation.get("content", "")
        )

        word_edit.setPlaceholderText("Enter word...")
        word_edit.setMinimumHeight(42)

        word_edit.setSizePolicy(
            QSizePolicy.Expanding,
            QSizePolicy.Fixed
        )

        word_edit.setStyleSheet("""
            QLineEdit {
                font-size: 15px;
                font-weight: bold;
                color: #292524;
                background-color: #FFFFFF;
                border: 1px solid #E7DDAF;
                border-radius: 7px;
                padding: 8px 10px;
                selection-background-color: #FACC15;
                selection-color: #292524;
            }

            QLineEdit:hover {
                border: 1px solid #EAB308;
                background-color: #FFFDF5;
            }

            QLineEdit:focus {
                border: 2px solid #EAB308;
                background-color: #FFFFFF;
            }
        """)

        # PRONUNCIATION

        pronunciation_edit = QLineEdit(
            translation.get("pronunciation") or ""
        )

        pronunciation_edit.setPlaceholderText(
            "Enter pronunciation..."
        )

        pronunciation_edit.setMinimumHeight(38)

        pronunciation_edit.setSizePolicy(
            QSizePolicy.Expanding,
            QSizePolicy.Fixed
        )

        pronunciation_edit.setStyleSheet("""
            QLineEdit {
                font-size: 13px;
                color: #92400E;
                background-color: #FFF7D6;
                border: 1px solid #F3D77A;
                border-radius: 7px;
                padding: 7px 10px;
                selection-background-color: #EAB308;
                selection-color: #292524;
            }

            QLineEdit:hover {
                border: 1px solid #EAB308;
                background-color: #FEF3C7;
            }

            QLineEdit:focus {
                border: 2px solid #D97706;
                background-color: #FFFFFF;
            }
        """)

        vocabulary_id = item["id"]
        language_id = language["id"]

        word_edit.editingFinished.connect(
            lambda edit=word_edit,
                   vid=vocabulary_id,
                   lid=language_id:
            self.save_translation_field(
                vid, lid, "content", edit
            )
        )

        pronunciation_edit.editingFinished.connect(
            lambda edit=pronunciation_edit,
                   vid=vocabulary_id,
                   lid=language_id:
            self.save_translation_field(
                vid, lid, "pronunciation", edit
            )
        )

        cell_layout.addWidget(word_edit)
        cell_layout.addWidget(pronunciation_edit)

        return container

    # ==================================================
    # SAVE WORD / PRONUNCIATION
    # ==================================================

    def save_translation_field(
        self, vocabulary_id, language_id, field, edit
    ):

        new_value = edit.text().strip()

        for item in self.data["vocabulary"]:

            if item["id"] != vocabulary_id:
                continue

            for translation in item.get("translations", []):

                if translation["languageId"] != language_id:
                    continue

                if field == "content" and not new_value:

                    QMessageBox.warning(
                        self,
                        "Empty Translation",
                        "Translation cannot be empty."
                    )

                    edit.setText(
                        translation.get("content", "")
                    )

                    return

                old_value = translation.get(field) or ""

                if old_value == new_value:
                    return

                translation[field] = (
                    new_value if new_value else None
                )

                self.save_data()
                self.refresh_json_editor()
                self.refresh_dashboard()

                QTimer.singleShot(
                    0,
                    self.adjust_vocabulary_columns
                )

                return

    # ==================================================
    # CATEGORY FILTER
    # ==================================================

    def refresh_vocabulary_filters(self):

        if not hasattr(self, "category_filter"):
            return

        current_id = self.category_filter.currentData()

        self.category_filter.blockSignals(True)
        self.category_filter.clear()

        self.category_filter.addItem(
            "All Categories", None
        )

        for category in self.data.get("categories", []):

            self.category_filter.addItem(
                category["name"],
                category["id"]
            )

        index = self.category_filter.findData(current_id)

        if index >= 0:
            self.category_filter.setCurrentIndex(index)

        self.category_filter.blockSignals(False)

        self.refresh_vocabulary_extra_filters()

    # ==================================================
    # SUBCATEGORY AND TYPE FILTERS
    # ==================================================

    def refresh_vocabulary_extra_filters(self):

        if not hasattr(self, "subcategory_filter"):
            return

        # SUBCATEGORY

        current_subcategory = (
            self.subcategory_filter.currentData()
        )

        self.subcategory_filter.blockSignals(True)
        self.subcategory_filter.clear()

        self.subcategory_filter.addItem(
            "All Subcategories", None
        )

        selected_category = self.category_filter.currentData()

        for subcategory in self.data.get("subcategories", []):

            if (
                selected_category is None
                or subcategory.get("categoryId") == selected_category
            ):

                self.subcategory_filter.addItem(
                    subcategory["name"],
                    subcategory["id"]
                )

        index = self.subcategory_filter.findData(
            current_subcategory
        )

        if index >= 0:
            self.subcategory_filter.setCurrentIndex(index)

        self.subcategory_filter.blockSignals(False)

        # TYPE

        current_type = self.type_filter.currentData()

        self.type_filter.blockSignals(True)
        self.type_filter.clear()

        self.type_filter.addItem("All Types", None)

        for vocabulary_type in self.data.get("types", []):

            self.type_filter.addItem(
                vocabulary_type["name"],
                vocabulary_type["name"]
            )

        index = self.type_filter.findData(current_type)

        if index >= 0:
            self.type_filter.setCurrentIndex(index)

        self.type_filter.blockSignals(False)

    # ==================================================
    # CATEGORY FILTER CHANGE
    # ==================================================

    def on_vocabulary_category_filter_changed(self):

        self.refresh_vocabulary_extra_filters()
        self.refresh_vocabulary()

    # ==================================================
    # COMBOBOX STYLE
    # ==================================================

    def style_vocabulary_combo(self, combo):

        combo.setMinimumHeight(40)
        combo.setMaximumHeight(44)

        combo.setCursor(Qt.PointingHandCursor)
        combo.setMaxVisibleItems(12)

        combo.setFont(QFont("Segoe UI", 10))

        combo.setStyleSheet("""
            QComboBox {
                background-color: #FFFFFF;
                color: #292524;
                border: 1px solid #E7DDAF;
                border-radius: 8px;
                padding: 8px 34px 8px 12px;
                font-size: 13px;
                font-weight: 600;
            }

            QComboBox:hover {
                background-color: #FFFBE6;
                border: 1px solid #EAB308;
            }

            QComboBox:focus {
                background-color: #FFFDF5;
                border: 2px solid #EAB308;
            }

            QComboBox::drop-down {
                subcontrol-origin: padding;
                subcontrol-position: top right;
                width: 30px;
                border-left: 1px solid #E7DDAF;
                border-top-right-radius: 8px;
                border-bottom-right-radius: 8px;
                background-color: #FEF3C7;
            }

            QComboBox::drop-down:hover {
                background-color: #FACC15;
            }

            QComboBox QAbstractItemView {
                background-color: #FFFFFF;
                color: #292524;
                border: 2px solid #EAB308;
                padding: 6px;
                outline: none;
                selection-background-color: #FACC15;
                selection-color: #292524;
                font-size: 13px;
            }

            QComboBox QAbstractItemView::item {
                background-color: #FFFFFF;
                color: #292524;
                min-height: 34px;
                padding: 8px 12px;
                margin: 2px;
                border: 1px solid #F1E8C8;
                border-radius: 6px;
            }

            QComboBox QAbstractItemView::item:hover {
                background-color: #FEF3C7;
                color: #292524;
                border: 1px solid #EAB308;
            }

            QComboBox QAbstractItemView::item:selected {
                background-color: #FACC15;
                color: #292524;
                border: 1px solid #CA8A04;
                font-weight: bold;
            }
        """)

        view = combo.view()

        view.setMouseTracking(True)

        view.setSelectionBehavior(
            QAbstractItemView.SelectRows
        )

        view.setEditTriggers(
            QAbstractItemView.NoEditTriggers
        )

        view.setUniformItemSizes(True)

        view.setMinimumWidth(
            max(combo.width(), 210)
        )

        view.setStyleSheet("""
            QListView {
                background-color: #FFFFFF;
                color: #292524;
                border: 2px solid #EAB308;
                padding: 6px;
                outline: none;
            }

            QListView::item {
                background-color: #FFFFFF;
                color: #292524;
                padding: 9px 12px;
                min-height: 28px;
                border: 1px solid #F1E8C8;
                border-radius: 6px;
                margin: 2px;
            }

            QListView::item:hover {
                background-color: #FEF3C7;
                color: #292524;
            }

            QListView::item:selected {
                background-color: #FACC15;
                color: #292524;
                font-weight: bold;
            }
        """)

    # ==================================================
    # CATEGORY DROPDOWN
    # ==================================================

    def create_category_dropdown(self, item):

        combo = QComboBox()

        for category in self.data.get("categories", []):

            combo.addItem(
                category["name"],
                category["id"]
            )

        index = combo.findData(item.get("categoryId"))

        if index >= 0:
            combo.setCurrentIndex(index)

        self.style_vocabulary_combo(combo)

        vocabulary_id = item["id"]

        combo.currentIndexChanged.connect(
            lambda index,
                   vid=vocabulary_id,
                   widget=combo:
            self.save_vocabulary_dropdown(
                vid,
                "categoryId",
                widget.currentData()
            )
        )

        return combo

    # ==================================================
    # SUBCATEGORY DROPDOWN
    # ==================================================

    def create_subcategory_dropdown(self, item):

        combo = QComboBox()

        category_id = item.get("categoryId")

        combo.addItem("No Subcategory", None)

        for subcategory in self.data.get("subcategories", []):

            if subcategory.get("categoryId") == category_id:

                combo.addItem(
                    subcategory["name"],
                    subcategory["id"]
                )

        index = combo.findData(item.get("subcategoryId"))

        if index >= 0:
            combo.setCurrentIndex(index)

        self.style_vocabulary_combo(combo)

        vocabulary_id = item["id"]

        combo.currentIndexChanged.connect(
            lambda index,
                   vid=vocabulary_id,
                   widget=combo:
            self.save_vocabulary_dropdown(
                vid,
                "subcategoryId",
                widget.currentData()
            )
        )

        return combo

    # ==================================================
    # TYPE DROPDOWN
    # ==================================================

    def create_type_dropdown(self, item):

        combo = QComboBox()

        for vocabulary_type in self.data.get("types", []):

            combo.addItem(
                vocabulary_type["name"],
                vocabulary_type["id"]
            )

        current_type = item.get("type", "")

        index = combo.findText(current_type)

        if index >= 0:
            combo.setCurrentIndex(index)

        self.style_vocabulary_combo(combo)

        vocabulary_id = item["id"]

        combo.currentIndexChanged.connect(
            lambda index,
                   vid=vocabulary_id,
                   widget=combo:
            self.save_vocabulary_dropdown(
                vid,
                "type",
                widget.currentText()
            )
        )

        return combo

    # ==================================================
    # SAVE CATEGORY / SUBCATEGORY / TYPE
    # ==================================================

    def save_vocabulary_dropdown(
        self, vocabulary_id, field, value
    ):

        if field not in (
            "categoryId",
            "subcategoryId",
            "type"
        ):
            return

        for item in self.data["vocabulary"]:

            if item["id"] != vocabulary_id:
                continue

            if field == "categoryId":

                if value is None:
                    return

                if item.get("categoryId") == value:
                    return

                item["categoryId"] = value

                current_subcategory_id = item.get(
                    "subcategoryId"
                )

                valid_subcategory = any(
                    subcategory["id"] == current_subcategory_id
                    and subcategory["categoryId"] == value
                    for subcategory in self.data.get(
                        "subcategories", []
                    )
                )

                if not valid_subcategory:
                    item["subcategoryId"] = None

            elif field == "subcategoryId":

                if value is not None:

                    valid_subcategory = any(
                        subcategory["id"] == value
                        and subcategory["categoryId"]
                        == item.get("categoryId")
                        for subcategory in self.data.get(
                            "subcategories", []
                        )
                    )

                    if not valid_subcategory:
                        return

                if item.get("subcategoryId") == value:
                    return

                item["subcategoryId"] = value

            elif field == "type":

                if not value:
                    return

                valid_type = any(
                    vocabulary_type["name"] == value
                    for vocabulary_type in self.data.get(
                        "types", []
                    )
                )

                if not valid_type:
                    return

                if item.get("type") == value:
                    return

                item["type"] = value

            self.save_data()
            self.refresh_json_editor()
            self.refresh_dashboard()
            self.refresh_categories()

            QTimer.singleShot(
                0,
                self.refresh_vocabulary
            )

            return

    # ==================================================
    # AUTOMATIC LANGUAGE COLUMN WIDTH
    # ==================================================

    def adjust_vocabulary_columns(self):

        if not hasattr(self, "vocab_table"):
            return

        table = self.vocab_table
        languages = self.data.get("languages", [])

        table.setColumnWidth(0, 75)
        table.setColumnWidth(1, 190)
        table.setColumnWidth(2, 190)
        table.setColumnWidth(3, 150)

        font_metrics = QFontMetrics(table.font())

        for index, language in enumerate(languages):

            max_word_width = 0
            max_pronunciation_width = 0

            for item in self.data.get("vocabulary", []):

                translation = translation_for(
                    item,
                    language["id"]
                )

                word = str(
                    translation.get("content", "") or ""
                )

                pronunciation = str(
                    translation.get("pronunciation") or ""
                )

                max_word_width = max(
                    max_word_width,
                    font_metrics.horizontalAdvance(word)
                )

                max_pronunciation_width = max(
                    max_pronunciation_width,
                    font_metrics.horizontalAdvance(pronunciation)
                )

            word_width = max(
                250,
                min(500, max_word_width + 90)
            )

            pronunciation_width = max(
                250,
                min(500, max_pronunciation_width + 90)
            )

            column_width = max(
                word_width,
                pronunciation_width
            )

            table.setColumnWidth(
                index + 4,
                column_width
            )

        table.setHorizontalScrollMode(
            QAbstractItemView.ScrollPerPixel
        )

        table.resizeRowsToContents()

        for row in range(table.rowCount()):

            table.setRowHeight(
                row,
                max(110, table.rowHeight(row))
            )

    # ==================================================
    # REFRESH VOCABULARY TABLE
    # ==================================================

    def refresh_vocabulary(self):

        if not hasattr(self, "vocab_table"):
            return

        search = self.search_edit.text().strip().casefold()

        selected_category_id = self.category_filter.currentData()
        selected_subcategory_id = self.subcategory_filter.currentData()
        selected_type = self.type_filter.currentData()

        filtered = []

        categories = self.data.get("categories", [])
        subcategories = self.data.get("subcategories", [])

        category_names = {
            category["id"]: category["name"]
            for category in categories
        }

        subcategory_names = {
            subcategory["id"]: subcategory["name"]
            for subcategory in subcategories
        }

        for item in self.data.get("vocabulary", []):

            category_id = item.get("categoryId")
            subcategory_id = item.get("subcategoryId")

            category_text = category_names.get(category_id, "")
            subcategory_text = subcategory_names.get(subcategory_id, "")

            searchable_parts = [
                category_text,
                subcategory_text,
                item.get("type", "")
            ]

            for translation in item.get("translations", []):

                searchable_parts.extend([
                    translation.get("content", ""),
                    translation.get("pronunciation") or ""
                ])

            searchable_text = " ".join(
                str(value)
                for value in searchable_parts
            ).casefold()

            search_match = search in searchable_text

            category_match = (
                selected_category_id is None
                or category_id == selected_category_id
            )

            subcategory_match = (
                selected_subcategory_id is None
                or subcategory_id == selected_subcategory_id
            )

            type_match = (
                selected_type is None
                or item.get("type") == selected_type
            )

            if (
                search_match
                and category_match
                and subcategory_match
                and type_match
            ):
                filtered.append(item)

        self.vocab_count_label.setText(
            f"{len(filtered)} vocabulary entries found"
        )

        headers = [
            "ID",
            "Category",
            "Subcategory",
            "Type"
        ] + [
            language["name"]
            for language in self.data.get("languages", [])
        ]

        table = self.vocab_table

        table.setUpdatesEnabled(False)

        try:

            table.clearContents()

            table.setColumnCount(len(headers))
            table.setHorizontalHeaderLabels(headers)
            table.setRowCount(len(filtered))

            for row, item in enumerate(filtered):

                # ID

                id_cell = QTableWidgetItem(str(item["id"]))

                id_cell.setFlags(
                    id_cell.flags() & ~Qt.ItemIsEditable
                )

                id_cell.setTextAlignment(Qt.AlignCenter)
                id_cell.setForeground(QColor("#92400E"))
                id_cell.setBackground(QColor("#FFF7D6"))

                table.setItem(row, 0, id_cell)

                # CATEGORY

                category_combo = self.create_category_dropdown(item)

                table.setCellWidget(
                    row, 1, category_combo
                )

                # SUBCATEGORY

                subcategory_combo = (
                    self.create_subcategory_dropdown(item)
                )

                table.setCellWidget(
                    row, 2, subcategory_combo
                )

                # TYPE

                type_combo = self.create_type_dropdown(item)

                table.setCellWidget(
                    row, 3, type_combo
                )

                # LANGUAGE COLUMNS

                for index, language in enumerate(
                    self.data.get("languages", [])
                ):

                    translation = translation_for(
                        item,
                        language["id"]
                    )

                    cell_widget = self.create_language_cell(
                        item,
                        language,
                        translation
                    )

                    table.setCellWidget(
                        row,
                        index + 4,
                        cell_widget
                    )

            self.adjust_vocabulary_columns()

        finally:
            table.setUpdatesEnabled(True)

    # ==================================================
    # GET SELECTED VOCABULARY
    # ==================================================

    def selected_vocabulary(self):

        row = self.vocab_table.currentRow()

        if row < 0:
            return None

        item_cell = self.vocab_table.item(row, 0)

        if not item_cell:
            return None

        try:
            item_id = int(item_cell.text())

        except (ValueError, TypeError):
            return None

        for item in self.data.get("vocabulary", []):

            if item["id"] == item_id:
                return item

        return None
