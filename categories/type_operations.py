
from PyQt5.QtWidgets import (
    QMessageBox, QInputDialog, QLineEdit
)

from helpers import next_id


class TypeOperations:

    # =====================================================
    # ADD TYPE
    # =====================================================

    def add_type(self):

        name = self.new_type_edit.text().strip()

        if not name:
            QMessageBox.warning(
                self, "Missing name", "Enter a vocabulary type."
            )
            return

        if any(
            item["name"].strip().casefold() == name.casefold()
            for item in self.data["types"]
        ):
            QMessageBox.warning(
                self, "Duplicate type",
                "This vocabulary type already exists."
            )
            return

        self.data["types"].append({
            "id": next_id(self.data["types"]),
            "name": name
        })

        self.new_type_edit.clear()
        self.save_data()
        self.refresh_all()

    # =====================================================
    # EDIT TYPE
    # =====================================================

    def edit_type(self):

        ids = self.selected_ids(self.type_table)

        if len(ids) != 1:
            QMessageBox.information(
                self, "Select type",
                "Select exactly one type to edit."
            )
            return

        self.edit_type_by_id(ids[0])

    # Row callback receives the actual type ID.
    def edit_type_row(self, type_id):

        self.edit_type_by_id(type_id)

    def edit_type_by_id(self, type_id):

        vocabulary_type = next(
            (
                item for item in self.data["types"]
                if item["id"] == type_id
            ),
            None
        )

        if vocabulary_type is None:
            return

        old_name = vocabulary_type["name"]

        new_name, ok = QInputDialog.getText(
            self,
            "Edit vocabulary type",
            "Type name:",
            QLineEdit.Normal,
            old_name
        )

        if not ok:
            return

        new_name = new_name.strip()

        if not new_name:
            QMessageBox.warning(
                self, "Missing name",
                "Enter a vocabulary type."
            )
            return

        if any(
            item["id"] != type_id
            and item["name"].strip().casefold() == new_name.casefold()
            for item in self.data["types"]
        ):
            QMessageBox.warning(
                self, "Duplicate type",
                "This vocabulary type already exists."
            )
            return

        vocabulary_type["name"] = new_name

        # Update existing vocabulary entries using this type.
        for vocab_item in self.data.get("vocabulary", []):

            if (
                str(vocab_item.get("type", "")).strip().casefold()
                == old_name.strip().casefold()
            ):
                vocab_item["type"] = new_name

        self.save_data()
        self.refresh_all()

    # =====================================================
    # DELETE SINGLE TYPE
    # =====================================================

    def delete_type(self):

        ids = self.selected_ids(self.type_table)

        if len(ids) != 1:
            QMessageBox.information(
                self, "Select type",
                "Select exactly one type to delete."
            )
            return

        self.delete_type_by_id(ids[0])

    # Row callback receives the actual type ID.
    def delete_type_row(self, type_id):

        self.delete_type_by_id(type_id)

    def delete_type_by_id(self, type_id):

        vocabulary_type = next(
            (
                item for item in self.data["types"]
                if item["id"] == type_id
            ),
            None
        )

        if vocabulary_type is None:
            return

        type_name = vocabulary_type["name"]

        if any(
            str(item.get("type", "")).strip().casefold()
            == type_name.strip().casefold()
            for item in self.data.get("vocabulary", [])
        ):
            QMessageBox.warning(
                self, "Type in use",
                "This type is assigned to vocabulary entries. "
                "Change those entries first."
            )
            return

        answer = QMessageBox.question(
            self,
            "Delete type",
            f"Are you sure you want to delete '{type_name}'?",
            QMessageBox.Yes | QMessageBox.No
        )

        if answer == QMessageBox.Yes:

            self.data["types"] = [
                item for item in self.data["types"]
                if item["id"] != type_id
            ]

            self.save_data()
            self.refresh_all()

    # =====================================================
    # DELETE SELECTED TYPES
    # =====================================================

    def delete_selected_types(self):

        ids = self.selected_ids(self.type_table)

        if not ids:
            QMessageBox.information(
                self, "Select types",
                "Select one or more types first."
            )
            return

        selected_types = [
            item for item in self.data["types"]
            if item["id"] in ids
        ]

        names = {
            item["name"].strip().casefold()
            for item in selected_types
        }

        if any(
            str(item.get("type", "")).strip().casefold() in names
            for item in self.data.get("vocabulary", [])
        ):
            QMessageBox.warning(
                self, "Type in use",
                "One or more selected types are assigned to vocabulary. "
                "Change those entries first."
            )
            return

        answer = QMessageBox.question(
            self,
            "Delete types",
            f"Are you sure you want to delete {len(ids)} selected types?",
            QMessageBox.Yes | QMessageBox.No
        )

        if answer == QMessageBox.Yes:

            self.data["types"] = [
                item for item in self.data["types"]
                if item["id"] not in ids
            ]

            self.save_data()
            self.refresh_all()
