
from PyQt5.QtWidgets import (
    QMessageBox, QDialog
)

from vocabulary_dialog import VocabularyDialog


class VocabularyActionsMixin:

    # ==================================================
    # ADD VOCABULARY
    # ==================================================

    def add_vocabulary(self):

        if not self.data.get("categories"):

            QMessageBox.warning(
                self,
                "No categories",
                "Create a category before adding vocabulary."
            )

            return

        if not self.data.get("types"):

            QMessageBox.warning(
                self,
                "No vocabulary types",
                "Create at least one vocabulary type "
                "in Category Management before adding vocabulary."
            )

            return

        dialog = VocabularyDialog(
            self.data,
            self
        )

        if dialog.exec_() == QDialog.Accepted:

            new_item = dialog.get_vocabulary()

            if new_item:

                self.data["vocabulary"].append(new_item)

                self.save_data()
                self.refresh_all()

    # ==================================================
    # EDIT SELECTED VOCABULARY
    # ==================================================

    def edit_vocabulary(self):

        item = self.selected_vocabulary()

        if not item:

            QMessageBox.information(
                self,
                "Select vocabulary",
                "Select a vocabulary row first."
            )

            return

        dialog = VocabularyDialog(
            self.data,
            self,
            item
        )

        if dialog.exec_() == QDialog.Accepted:

            updated = dialog.get_vocabulary()

            if updated:

                index = self.data["vocabulary"].index(item)

                self.data["vocabulary"][index] = updated

                self.save_data()
                self.refresh_all()

    # ==================================================
    # DELETE SELECTED VOCABULARY
    # ==================================================

    def delete_vocabulary(self):

        item = self.selected_vocabulary()

        if not item:

            QMessageBox.information(
                self,
                "Select vocabulary",
                "Select a vocabulary row first."
            )

            return

        answer = QMessageBox.question(
            self,
            "Delete vocabulary",
            "Are you sure you want to delete this vocabulary entry?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )

        if answer == QMessageBox.Yes:

            self.data["vocabulary"].remove(item)

            self.save_data()
            self.refresh_all()
