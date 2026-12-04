
from PyQt5.QtWidgets import (
    QMessageBox, QDialog, QFormLayout, QComboBox,
    QLineEdit, QDialogButtonBox
)

from helpers import next_id


class SubcategoryOperations:

    # =====================================================
    # ADD SUBCATEGORY
    # =====================================================

    def add_subcategory(self):

        category_id = self.subcategory_parent_combo.currentData()
        name = self.new_subcategory_edit.text().strip()

        if category_id is None:
            QMessageBox.warning(
                self, "Select category",
                "Create and select a parent category first."
            )
            return

        if not name:
            QMessageBox.warning(
                self, "Missing name",
                "Enter a subcategory name."
            )
            return

        if any(
            item.get("categoryId") == category_id
            and item["name"].strip().casefold() == name.casefold()
            for item in self.data["subcategories"]
        ):
            QMessageBox.warning(
                self, "Duplicate subcategory",
                "This subcategory already exists in this category."
            )
            return

        self.data["subcategories"].append({
            "id": next_id(self.data["subcategories"]),
            "categoryId": category_id,
            "name": name
        })

        self.new_subcategory_edit.clear()
        self.save_data()
        self.refresh_all()

    # =====================================================
    # EDIT SUBCATEGORY
    # =====================================================

    def edit_subcategory(self):

        ids = self.selected_ids(self.subcategory_table)

        if len(ids) != 1:
            QMessageBox.information(
                self, "Select subcategory",
                "Select exactly one subcategory to edit."
            )
            return

        self.edit_subcategory_by_id(ids[0])

    def edit_subcategory_row(self, subcategory_id):

        self.edit_subcategory_by_id(subcategory_id)

    def edit_subcategory_by_id(self, subcategory_id):

        subcategory = next(
            (
                item for item in self.data["subcategories"]
                if item["id"] == subcategory_id
            ),
            None
        )

        if subcategory is None:
            return

        categories = self.data.get("categories", [])

        if not categories:
            QMessageBox.warning(
                self, "Missing category",
                "Create a parent category first."
            )
            return

        dialog = QDialog(self)
        dialog.setWindowTitle("Edit subcategory")

        layout = QFormLayout(dialog)

        parent_combo = QComboBox(dialog)

        for category in categories:
            parent_combo.addItem(
                category["name"],
                category["id"]
            )

        index = parent_combo.findData(
            subcategory.get("categoryId")
        )

        if index >= 0:
            parent_combo.setCurrentIndex(index)

        name_edit = QLineEdit(dialog)
        name_edit.setText(subcategory["name"])

        buttons = QDialogButtonBox(
            QDialogButtonBox.Save | QDialogButtonBox.Cancel,
            dialog
        )

        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)

        layout.addRow("Parent category:", parent_combo)
        layout.addRow("Subcategory name:", name_edit)
        layout.addRow(buttons)

        if dialog.exec_() != QDialog.Accepted:
            return

        new_parent_id = parent_combo.currentData()
        new_name = name_edit.text().strip()

        if not new_name:
            QMessageBox.warning(
                self, "Missing name",
                "Enter a subcategory name."
            )
            return

        if any(
            item["id"] != subcategory_id
            and item.get("categoryId") == new_parent_id
            and item["name"].strip().casefold() == new_name.casefold()
            for item in self.data["subcategories"]
        ):
            QMessageBox.warning(
                self, "Duplicate subcategory",
                "This subcategory already exists in this category."
            )
            return

        subcategory["categoryId"] = new_parent_id
        subcategory["name"] = new_name

        # Update the parent category of associated vocabulary.
        for vocab_item in self.data.get("vocabulary", []):

            if vocab_item.get("subcategoryId") == subcategory_id:
                vocab_item["categoryId"] = new_parent_id

        self.save_data()
        self.refresh_all()

    # =====================================================
    # DELETE SINGLE SUBCATEGORY
    # =====================================================

    def delete_subcategory(self):

        ids = self.selected_ids(self.subcategory_table)

        if len(ids) != 1:
            QMessageBox.information(
                self, "Select subcategory",
                "Select exactly one subcategory to delete."
            )
            return

        self.delete_subcategory_by_id(ids[0])

    def delete_subcategory_row(self, subcategory_id):

        self.delete_subcategory_by_id(subcategory_id)

    def delete_subcategory_by_id(self, subcategory_id):

        if any(
            item.get("subcategoryId") == subcategory_id
            for item in self.data.get("vocabulary", [])
        ):
            QMessageBox.warning(
                self, "Subcategory in use",
                "This subcategory contains vocabulary. "
                "Move those entries first."
            )
            return

        answer = QMessageBox.question(
            self,
            "Delete subcategory",
            "Are you sure you want to delete this subcategory?",
            QMessageBox.Yes | QMessageBox.No
        )

        if answer == QMessageBox.Yes:

            self.data["subcategories"] = [
                item for item in self.data["subcategories"]
                if item["id"] != subcategory_id
            ]

            self.save_data()
            self.refresh_all()

    # =====================================================
    # DELETE SELECTED SUBCATEGORIES
    # =====================================================

    def delete_selected_subcategories(self):

        ids = self.selected_ids(self.subcategory_table)

        if not ids:
            QMessageBox.information(
                self, "Select subcategories",
                "Select one or more subcategories first."
            )
            return

        if any(
            item.get("subcategoryId") in ids
            for item in self.data.get("vocabulary", [])
        ):
            QMessageBox.warning(
                self, "Subcategory in use",
                "One or more selected subcategories contain vocabulary. "
                "Move those entries first."
            )
            return

        answer = QMessageBox.question(
            self,
            "Delete subcategories",
            f"Are you sure you want to delete "
            f"{len(ids)} selected subcategories?",
            QMessageBox.Yes | QMessageBox.No
        )

        if answer == QMessageBox.Yes:

            self.data["subcategories"] = [
                item for item in self.data["subcategories"]
                if item["id"] not in ids
            ]

            self.save_data()
            self.refresh_all()
