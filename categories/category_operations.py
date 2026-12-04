
from PyQt5.QtWidgets import (
    QMessageBox, QInputDialog, QLineEdit
)

from helpers import next_id


class CategoryOperations:

    # =====================================================
    # ADD CATEGORY
    # =====================================================

    def add_category(self):

        name = self.new_category_edit.text().strip()

        if not name:
            QMessageBox.warning(
                self, "Missing name",
                "Enter a category name."
            )
            return

        if any(
            item["name"].strip().casefold() == name.casefold()
            for item in self.data["categories"]
        ):
            QMessageBox.warning(
                self, "Duplicate category",
                "This category already exists."
            )
            return

        self.data["categories"].append({
            "id": next_id(self.data["categories"]),
            "name": name
        })

        self.new_category_edit.clear()
        self.save_data()
        self.refresh_all()

    # =====================================================
    # EDIT CATEGORY
    # =====================================================

    def edit_category(self):

        ids = self.selected_ids(self.category_table)

        if len(ids) != 1:
            QMessageBox.information(
                self, "Select category",
                "Select exactly one category to edit."
            )
            return

        self.edit_category_by_id(ids[0])

    def edit_category_row(self, category_id):

        self.edit_category_by_id(category_id)

    def edit_category_by_id(self, category_id):

        category = next(
            (
                item for item in self.data["categories"]
                if item["id"] == category_id
            ),
            None
        )

        if category is None:
            return

        new_name, ok = QInputDialog.getText(
            self,
            "Edit category",
            "Category name:",
            QLineEdit.Normal,
            category["name"]
        )

        if not ok:
            return

        new_name = new_name.strip()

        if not new_name:
            QMessageBox.warning(
                self, "Missing name",
                "Enter a category name."
            )
            return

        if any(
            item["id"] != category_id
            and item["name"].strip().casefold() == new_name.casefold()
            for item in self.data["categories"]
        ):
            QMessageBox.warning(
                self, "Duplicate category",
                "This category already exists."
            )
            return

        category["name"] = new_name

        self.save_data()
        self.refresh_all()

    # =====================================================
    # DELETE SINGLE CATEGORY
    # =====================================================

    def delete_category(self):

        ids = self.selected_ids(self.category_table)

        if len(ids) != 1:
            QMessageBox.information(
                self, "Select category",
                "Select exactly one category to delete."
            )
            return

        self.delete_category_by_id(ids[0])

    def delete_category_row(self, category_id):

        self.delete_category_by_id(category_id)

    def delete_category_by_id(self, category_id):

        if (
            any(
                item.get("categoryId") == category_id
                for item in self.data.get("vocabulary", [])
            )
            or any(
                item.get("categoryId") == category_id
                for item in self.data.get("subcategories", [])
            )
        ):
            QMessageBox.warning(
                self, "Category in use",
                "This category contains vocabulary or subcategories. "
                "Delete or move those items first."
            )
            return

        answer = QMessageBox.question(
            self,
            "Delete category",
            "Are you sure you want to delete this category?",
            QMessageBox.Yes | QMessageBox.No
        )

        if answer == QMessageBox.Yes:

            self.data["categories"] = [
                item for item in self.data["categories"]
                if item["id"] != category_id
            ]

            self.save_data()
            self.refresh_all()

    # =====================================================
    # DELETE SELECTED CATEGORIES
    # =====================================================

    def delete_selected_categories(self):

        ids = self.selected_ids(self.category_table)

        if not ids:
            QMessageBox.information(
                self, "Select categories",
                "Select one or more categories first."
            )
            return

        for category_id in ids:

            if (
                any(
                    item.get("categoryId") == category_id
                    for item in self.data.get("vocabulary", [])
                )
                or any(
                    item.get("categoryId") == category_id
                    for item in self.data.get("subcategories", [])
                )
            ):
                QMessageBox.warning(
                    self, "Category in use",
                    "One or more selected categories contain vocabulary "
                    "or subcategories. Remove or move those items first."
                )
                return

        answer = QMessageBox.question(
            self,
            "Delete categories",
            f"Are you sure you want to delete {len(ids)} selected categories?",
            QMessageBox.Yes | QMessageBox.No
        )

        if answer == QMessageBox.Yes:

            self.data["categories"] = [
                item for item in self.data["categories"]
                if item["id"] not in ids
            ]

            self.save_data()
            self.refresh_all()
