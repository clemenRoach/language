
from PyQt5.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLineEdit,
    QTableWidgetItem,
    QMessageBox
)
from PyQt5.QtCore import Qt, QTimer


class VocabularyWorkspaceTableMixin:

    # ==================================================
    # MODERN WORD INPUT STYLE
    # ==================================================

    def word_input_style(self):

        return """
            QLineEdit {
                font-size: 14px;
                font-weight: bold;
                color: #1E293B;
                padding: 8px 10px;
                border: 1px solid #CBD5E1;
                border-radius: 8px;
                background-color: #F1F5F9;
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
    # MODERN PRONUNCIATION INPUT STYLE
    # ==================================================

    def pronunciation_input_style(self):

        return """
            QLineEdit {
                font-size: 12px;
                color: #475569;
                padding: 6px 10px;
                border: 1px solid #E2E8F0;
                border-radius: 8px;
                background-color: #F8FAFC;
                selection-background-color: #93C5FD;
            }

            QLineEdit:hover {
                background-color: #FFFFFF;
                border: 1px solid #CBD5E1;
            }

            QLineEdit:focus {
                background-color: #FFFFFF;
                border: 2px solid #60A5FA;
            }

            QLineEdit:disabled {
                background-color: #E2E8F0;
                color: #94A3B8;
            }
        """

    # ==================================================
    # POPULATE TABLE
    # ==================================================

    def populate_table(self, vocabulary):

        self.loading_table = True

        # Keep exact vocabulary IDs for displayed rows.
        self.table_vocabulary_ids = [
            item["id"] for item in vocabulary
        ]

        try:

            self.table.clearContents()
            self.table.setRowCount(len(vocabulary))

            self.languages = self.data.get("languages", [])

            for row, item in enumerate(vocabulary):

                translations = {
                    translation["languageId"]: translation
                    for translation in item.get(
                        "translations", []
                    )
                }

                # ======================================
                # LANGUAGE CELLS
                # ======================================

                for column, language in enumerate(self.languages):

                    translation = translations.get(
                        language["id"], {}
                    )

                    vocabulary_id = item["id"]
                    language_id = language["id"]

                    cell_widget = QWidget()

                    cell_layout = QVBoxLayout(cell_widget)

                    cell_layout.setContentsMargins(
                        7, 7, 7, 7
                    )

                    cell_layout.setSpacing(6)

                    # ==================================
                    # WORD INPUT
                    # ==================================

                    word_edit = QLineEdit(
                        translation.get("content") or ""
                    )

                    word_edit.setPlaceholderText(
                        f"Enter {language['name']} word"
                    )

                    word_edit.setMinimumHeight(36)

                    word_edit.setStyleSheet(
                        self.word_input_style()
                    )

                    word_edit.editingFinished.connect(
                        lambda edit=word_edit,
                               vid=vocabulary_id,
                               lid=language_id:
                        self.save_translation(
                            vid, lid, "content", edit
                        )
                    )

                    # ENTER: WORD -> PRONUNCIATION

                    word_edit.returnPressed.connect(
                        lambda r=row,
                               c=column,
                               vid=vocabulary_id,
                               lid=language_id,
                               edit=word_edit:
                        QTimer.singleShot(
                            0,
                            lambda:
                            self.handle_enter_navigation(
                                r,
                                c,
                                "content",
                                vid,
                                lid,
                                edit
                            )
                        )
                    )

                    # ==================================
                    # PRONUNCIATION INPUT
                    # ==================================

                    pronunciation_edit = QLineEdit(
                        translation.get("pronunciation") or ""
                    )

                    pronunciation_edit.setPlaceholderText(
                        "Pronunciation..."
                    )

                    pronunciation_edit.setMinimumHeight(30)

                    pronunciation_edit.setStyleSheet(
                        self.pronunciation_input_style()
                    )

                    pronunciation_edit.editingFinished.connect(
                        lambda edit=pronunciation_edit,
                               vid=vocabulary_id,
                               lid=language_id:
                        self.save_translation(
                            vid, lid, "pronunciation", edit
                        )
                    )

                    # ENTER: PRONUNCIATION -> NEXT LANGUAGE
                    # OR CREATE NEW ROW AFTER FINAL LANGUAGE

                    pronunciation_edit.returnPressed.connect(
                        lambda r=row,
                               c=column,
                               vid=vocabulary_id,
                               lid=language_id,
                               edit=pronunciation_edit:
                        QTimer.singleShot(
                            0,
                            lambda:
                            self.handle_enter_navigation(
                                r,
                                c,
                                "pronunciation",
                                vid,
                                lid,
                                edit
                            )
                        )
                    )

                    cell_layout.addWidget(word_edit)
                    cell_layout.addWidget(pronunciation_edit)

                    self.table.setCellWidget(
                        row, column, cell_widget
                    )

                # ======================================
                # CATEGORY
                # ======================================

                category = next(
                    (
                        c["name"]
                        for c in self.data.get(
                            "categories", []
                        )
                        if c["id"] == item.get("categoryId")
                    ),
                    "Unknown"
                )

                category_item = QTableWidgetItem(category)

                category_item.setFlags(
                    category_item.flags() & ~Qt.ItemIsEditable
                )

                category_column = len(self.languages)

                self.table.setItem(
                    row, category_column, category_item
                )

                # ======================================
                # SUBCATEGORY
                # ======================================

                subcategory = next(
                    (
                        s["name"]
                        for s in self.data.get(
                            "subcategories", []
                        )
                        if s["id"] == item.get("subcategoryId")
                    ),
                    "None"
                )

                subcategory_item = QTableWidgetItem(
                    subcategory
                )

                subcategory_item.setFlags(
                    subcategory_item.flags() & ~Qt.ItemIsEditable
                )

                self.table.setItem(
                    row,
                    category_column + 1,
                    subcategory_item
                )

                # ======================================
                # TYPE
                # ======================================

                type_item = QTableWidgetItem(
                    item.get("type", "")
                )

                type_item.setFlags(
                    type_item.flags() & ~Qt.ItemIsEditable
                )

                self.table.setItem(
                    row,
                    category_column + 2,
                    type_item
                )

                self.table.setRowHeight(row, 100)

            # ======================================
            # COLUMN WIDTHS
            # ======================================

            for column in range(len(self.languages)):
                self.table.setColumnWidth(column, 300)

            self.table.setColumnWidth(
                len(self.languages), 150
            )

            self.table.setColumnWidth(
                len(self.languages) + 1, 150
            )

            self.table.setColumnWidth(
                len(self.languages) + 2, 120
            )

            self.update_count()

        finally:

            self.loading_table = False

    # ==================================================
    # ENTER KEY NAVIGATION
    # ==================================================

    def handle_enter_navigation(
        self,
        row,
        column,
        field,
        vocabulary_id,
        language_id,
        edit
    ):

        if self.loading_table:
            return

        # Save current input before navigating.
        self.save_translation(
            vocabulary_id,
            language_id,
            field,
            edit
        )

        language_count = len(self.languages)

        if language_count == 0:
            return

        # ==============================================
        # WORD -> PRONUNCIATION
        # ==============================================

        if field == "content":

            cell_widget = self.table.cellWidget(
                row, column
            )

            if not cell_widget:
                return

            layout = cell_widget.layout()

            if not layout or layout.count() < 2:
                return

            pronunciation_edit = (
                layout.itemAt(1).widget()
            )

            if pronunciation_edit:
                pronunciation_edit.setFocus()
                pronunciation_edit.selectAll()

            return

        # ==============================================
        # PRONUNCIATION -> NEXT LANGUAGE WORD
        # ==============================================

        if column < language_count - 1:

            next_column = column + 1

            next_cell = self.table.cellWidget(
                row, next_column
            )

            if not next_cell:
                return

            next_layout = next_cell.layout()

            if not next_layout or next_layout.count() < 1:
                return

            next_word_edit = (
                next_layout.itemAt(0).widget()
            )

            if next_word_edit:
                next_word_edit.setFocus()
                next_word_edit.selectAll()

            return

        # ==============================================
        # FINAL PRONUNCIATION -> CREATE NEW ROW
        # ==============================================

        new_id = self.add_vocabulary_row()

        if new_id is None:
            return

        # Wait until the table is rebuilt before focusing.
        QTimer.singleShot(
            0,
            lambda vid=new_id:
            self.focus_vocabulary_word(vid)
        )

    # ==================================================
    # FOCUS FIRST WORD OF NEW ROW
    # ==================================================

    def focus_vocabulary_word(self, vocabulary_id):

        if not self.languages:
            return

        row_ids = getattr(
            self,
            "table_vocabulary_ids",
            []
        )

        try:

            row = row_ids.index(vocabulary_id)

        except ValueError:

            return

        cell_widget = self.table.cellWidget(row, 0)

        if not cell_widget:
            return

        layout = cell_widget.layout()

        if not layout or layout.count() < 1:
            return

        word_edit = layout.itemAt(0).widget()

        if word_edit:

            self.table.scrollToItem(
                self.table.item(
                    row,
                    len(self.languages)
                )
            )

            word_edit.setFocus()
            word_edit.selectAll()

    # ==================================================
    # FIND VOCABULARY BY ID
    # ==================================================

    def get_item_by_id(self, vocabulary_id):

        return next(
            (
                item
                for item in self.data.get("vocabulary", [])
                if item["id"] == vocabulary_id
            ),
            None
        )

    # ==================================================
    # CHECK WHETHER ENTRY HAS A WORD
    # ==================================================

    def vocabulary_has_content(self, item):

        for translation in item.get("translations", []):

            content = str(
                translation.get("content") or ""
            ).strip()

            if content:
                return True

        return False

    # ==================================================
    # SYNCHRONIZE ALL TABLE ROWS WITH JSON DATA
    # ==================================================

    def sync_table_to_data(self):

        row_ids = getattr(
            self,
            "table_vocabulary_ids",
            []
        )

        for row, vocabulary_id in enumerate(row_ids):

            item = self.get_item_by_id(vocabulary_id)

            if not item:
                continue

            for column, language in enumerate(self.languages):

                cell_widget = self.table.cellWidget(
                    row, column
                )

                if not cell_widget:
                    continue

                layout = cell_widget.layout()

                if not layout or layout.count() < 2:
                    continue

                word_edit = layout.itemAt(0).widget()

                pronunciation_edit = (
                    layout.itemAt(1).widget()
                )

                if not isinstance(word_edit, QLineEdit):
                    continue

                if not isinstance(
                    pronunciation_edit, QLineEdit
                ):
                    continue

                language_id = language["id"]

                translation = next(
                    (
                        t for t in item.get("translations", [])
                        if t.get("languageId") == language_id
                    ),
                    None
                )

                if translation is None:

                    translation = {
                        "languageId": language_id,
                        "content": "",
                        "pronunciation": None
                    }

                    item.setdefault(
                        "translations", []
                    ).append(translation)

                word = word_edit.text().strip()

                pronunciation = (
                    pronunciation_edit.text().strip()
                )

                translation["content"] = word

                translation["pronunciation"] = (
                    pronunciation if pronunciation else None
                )

    # ==================================================
    # SAVE WORD / PRONUNCIATION
    # ==================================================

    def save_translation(
        self, vocabulary_id, language_id, field, edit
    ):

        if self.loading_table:
            return

        item = self.get_item_by_id(vocabulary_id)

        if not item:
            return

        new_value = edit.text().strip()

        translation = next(
            (
                t for t in item.get("translations", [])
                if t.get("languageId") == language_id
            ),
            None
        )

        if translation is None:

            translation = {
                "languageId": language_id,
                "content": "",
                "pronunciation": None
            }

            item.setdefault("translations", []).append(
                translation
            )

        old_value = str(
            translation.get(field) or ""
        ).strip()

        # NO CHANGE

        if old_value == new_value:
            return

        # ==============================================
        # WORD VALIDATION
        # ==============================================

        if field == "content" and not new_value:

            if not self.vocabulary_has_content(item):
                return

            QMessageBox.warning(
                self,
                "Empty Word",
                "Word cannot be empty. "
                "Please enter a word or restore the previous value."
            )

            edit.setText(
                translation.get("content") or ""
            )

            return

        # ==============================================
        # PRONUNCIATION REQUIRES A WORD
        # ==============================================

        if field == "pronunciation" and new_value:

            if not self.vocabulary_has_content(item):

                QMessageBox.information(
                    self,
                    "Enter Word First",
                    "Please enter the word before adding its pronunciation."
                )

                edit.clear()

                return

        # ==============================================
        # UPDATE VALUE
        # ==============================================

        translation[field] = (
            new_value if new_value else None
        )

        # ==============================================
        # SAVE WITHOUT DELETING OTHER EMPTY ROWS
        # ==============================================

        if self.vocabulary_has_content(item):

            if (
                self.parent_window
                and hasattr(self.parent_window, "save_data")
            ):

                self.parent_window.save_data()

    # ==================================================
    # COUNT
    # ==================================================

    def update_count(self):

        self.count_label.setText(
            f"Showing {self.table.rowCount()} vocabulary entries"
        )
