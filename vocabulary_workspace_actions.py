
from PyQt5.QtWidgets import QMessageBox


class VocabularyWorkspaceActionsMixin:

    # ==================================================
    # CREATE NEW
    # ==================================================

    def create_new(self):

        if not self.data.get("categories"):

            QMessageBox.warning(
                self,
                "No Categories",
                "Create a category first."
            )

            return

        if not self.data.get("types"):

            QMessageBox.warning(
                self,
                "No Types",
                "Create a vocabulary type first."
            )

            return

        self.edit_mode = False

        self.editor_title.setText(
            "＋ Create New Vocabulary"
        )

        self.mode_label.setText("Create Mode")

        self.add_row_button.show()

        self.search_edit.clear()

        self.reset_filters()

        self.visible_vocabulary_ids = []

        self.populate_table([])

        self.stack.setCurrentWidget(self.editor_page)

        # Create a temporary row.
        # It will not be saved until the user enters data.
        self.add_vocabulary_row()

    # ==================================================
    # EDIT EXISTING
    # ==================================================

    def show_existing(self):

        self.edit_mode = True

        self.editor_title.setText(
            "✏ Edit Vocabulary Library"
        )

        self.mode_label.setText("Excel Edit Mode")

        self.add_row_button.show()

        self.search_edit.clear()

        self.reset_filters()

        self.stack.setCurrentWidget(self.editor_page)

        self.apply_filters()

    # ==================================================
    # RESET FILTERS
    # ==================================================

    def reset_filters(self):

        self.category_filter.blockSignals(True)
        self.subcategory_filter.blockSignals(True)
        self.type_filter.blockSignals(True)

        self.category_filter.setCurrentIndex(0)
        self.type_filter.setCurrentIndex(0)

        self.subcategory_filter.clear()

        self.subcategory_filter.addItem(
            "All Subcategories", None
        )

        self.category_filter.blockSignals(False)
        self.subcategory_filter.blockSignals(False)
        self.type_filter.blockSignals(False)

        self.refresh_subcategory_filter()

    # ==================================================
    # CATEGORY FILTER CHANGED
    # ==================================================

    def category_filter_changed(self):

        self.refresh_subcategory_filter()
        self.apply_filters()

    # ==================================================
    # REFRESH SUBCATEGORY FILTER
    # ==================================================

    def refresh_subcategory_filter(self):

        category_id = self.category_filter.currentData()

        current_subcategory = (
            self.subcategory_filter.currentData()
        )

        self.subcategory_filter.blockSignals(True)

        self.subcategory_filter.clear()

        self.subcategory_filter.addItem(
            "All Subcategories", None
        )

        for subcategory in self.data.get(
            "subcategories", []
        ):

            if (
                category_id is None
                or subcategory.get("categoryId") == category_id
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

    # ==================================================
    # FILTER VOCABULARY
    # ==================================================

    def apply_filters(self):

        if not hasattr(self, "table"):
            return

        if not self.edit_mode:
            return

        search = (
            self.search_edit.text().strip().casefold()
        )

        category_id = self.category_filter.currentData()
        subcategory_id = self.subcategory_filter.currentData()
        vocabulary_type = self.type_filter.currentData()

        filtered = []

        for item in self.data.get("vocabulary", []):

            if (
                category_id is not None
                and item.get("categoryId") != category_id
            ):
                continue

            if (
                subcategory_id is not None
                and item.get("subcategoryId") != subcategory_id
            ):
                continue

            if (
                vocabulary_type is not None
                and item.get("type") != vocabulary_type
            ):
                continue

            searchable_parts = [
                str(item.get("type", ""))
            ]

            for translation in item.get(
                "translations", []
            ):

                searchable_parts.extend([
                    str(translation.get("content", "")),
                    str(
                        translation.get("pronunciation") or ""
                    )
                ])

            searchable_text = " ".join(
                searchable_parts
            ).casefold()

            if search and search not in searchable_text:
                continue

            filtered.append(item)

        self.visible_vocabulary_ids = [
            item["id"] for item in filtered
        ]

        self.populate_table(filtered)

    # ==================================================
    # CHECK WHETHER A RECORD IS EMPTY
    # ==================================================

    def is_empty_vocabulary(self, item):

        translations = item.get("translations", [])

        for translation in translations:

            content = str(
                translation.get("content") or ""
            ).strip()

            pronunciation = str(
                translation.get("pronunciation") or ""
            ).strip()

            if content or pronunciation:
                return False

        return True

    # ==================================================
    # REMOVE EMPTY RECORDS
    # ==================================================

    def remove_empty_vocabulary_records(self):

        self.data["vocabulary"] = [
            item
            for item in self.data.get("vocabulary", [])
            if not self.is_empty_vocabulary(item)
        ]

    # ==================================================
    # ADD NEW ROW
    # ==================================================

    def add_vocabulary_row(self):

        categories = self.data.get("categories", [])
        types = self.data.get("types", [])

        if not categories or not types:

            QMessageBox.warning(
                self,
                "Missing Setup",
                "Create at least one category and one type first."
            )

            return None

        # USE SELECTED FILTERS WHERE POSSIBLE

        selected_category = self.category_filter.currentData()

        selected_subcategory = (
            self.subcategory_filter.currentData()
        )

        selected_type = self.type_filter.currentData()

        category_id = selected_category

        if category_id is None:
            category_id = categories[0]["id"]

        # VALIDATE SUBCATEGORY

        valid_subcategory = next(
            (
                subcategory
                for subcategory in self.data.get(
                    "subcategories", []
                )
                if (
                    subcategory.get("id") == selected_subcategory
                    and subcategory.get("categoryId") == category_id
                )
            ),
            None
        )

        subcategory_id = (
            valid_subcategory["id"]
            if valid_subcategory
            else None
        )

        # USE SELECTED TYPE, OTHERWISE FIRST TYPE

        vocabulary_type = selected_type or types[0]["name"]

        # GENERATE A UNIQUE ID

        existing_ids = [
            item["id"]
            for item in self.data.get("vocabulary", [])
            if isinstance(item.get("id"), int)
            and not isinstance(item.get("id"), bool)
        ]

        new_id = max(existing_ids, default=0) + 1

        # CREATE NEW VOCABULARY RECORD

        new_item = {
            "id": new_id,
            "categoryId": category_id,
            "subcategoryId": subcategory_id,
            "type": vocabulary_type,

            "translations": [
                {
                    "languageId": language["id"],
                    "content": "",
                    "pronunciation": None
                }
                for language in self.languages
            ]
        }

        # ADD TO MEMORY.
        # DO NOT SAVE AN EMPTY ROW TO JSON.

        self.data.setdefault("vocabulary", []).append(
            new_item
        )

        if self.edit_mode:

            self.apply_filters()

        else:

            self.visible_vocabulary_ids.append(new_id)

            new_items = [
                self.get_item_by_id(vocabulary_id)
                for vocabulary_id in self.visible_vocabulary_ids
            ]

            new_items = [
                item for item in new_items
                if item is not None
            ]

            self.populate_table(new_items)

        # SCROLL TO NEW ENTRY

        if self.table.rowCount() > 0:

            if (
                self.edit_mode
                and new_id in self.visible_vocabulary_ids
            ):

                new_row = self.visible_vocabulary_ids.index(
                    new_id
                )

            elif not self.edit_mode:

                new_row = self.table.rowCount() - 1

            else:

                new_row = -1

            if 0 <= new_row < self.table.rowCount():

                self.table.scrollToItem(
                    self.table.item(
                        new_row,
                        len(self.languages)
                    )
                )

        # RETURN ID FOR ENTER-KEY NAVIGATION

        return new_id

    # ==================================================
    # SAVE TO MAIN APPLICATION
    # ==================================================

    def persist_changes(self):

        # Remove records that have no translation
        # or pronunciation.
        self.remove_empty_vocabulary_records()

        if (
            self.parent_window
            and hasattr(self.parent_window, "save_data")
        ):

            self.parent_window.save_data()

    # ==================================================
    # SAVE BUTTON
    # ==================================================

    def save_all(self):

        # Synchronize visible table inputs with JSON data.
        self.sync_table_to_data()

        # Remove genuinely empty records.
        self.remove_empty_vocabulary_records()

        # Save the complete data.
        if (
            self.parent_window
            and hasattr(self.parent_window, "save_data")
        ):

            self.parent_window.save_data()

        QMessageBox.information(
            self,
            "Saved",
            "All vocabulary records saved successfully."
        )

        self.accept()

    # ==================================================
    # BACK BUTTON
    # ==================================================

    def go_home(self):

        self.search_edit.clear()

        self.reset_filters()

        self.stack.setCurrentWidget(self.home_page)

        self.mode_label.setText(
            "Choose an operation"
        )
