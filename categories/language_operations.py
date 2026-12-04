
from PyQt5.QtWidgets import QMessageBox, QInputDialog


class LanguageOperations:

    def add_language(self):

        name = self.new_language_edit.text().strip()

        if not name:
            QMessageBox.warning(
                self, "Missing information",
                "Please enter a language name."
            )
            return

        languages = self.data.setdefault("languages", [])

        if any(
            item["name"].casefold() == name.casefold()
            for item in languages
        ):
            QMessageBox.warning(
                self, "Duplicate language",
                "This language already exists."
            )
            return

        new_id = max(
            (item["id"] for item in languages),
            default=0
        ) + 1

        languages.append({
            "id": new_id,
            "name": name
        })

        self.save_data()
        self.new_language_edit.clear()
        self.refresh_all()

    def edit_language(self):

        selected = self.selected_ids(self.language_table)

        if len(selected) != 1:
            QMessageBox.warning(
                self, "Select one language",
                "Please select exactly one language to edit."
            )
            return

        self.edit_language_row(selected[0])

    def edit_language_row(self, language_id):

        language = next(
            (
                item for item in self.data.get("languages", [])
                if item["id"] == language_id
            ),
            None
        )

        if language is None:
            return

        name, accepted = QInputDialog.getText(
            self,
            "Edit language",
            "Language name:",
            text=language["name"]
        )

        if not accepted:
            return

        name = name.strip()

        if not name:
            QMessageBox.warning(
                self, "Missing information",
                "Language name cannot be empty."
            )
            return

        duplicate = any(
            item["id"] != language_id
            and item["name"].casefold() == name.casefold()
            for item in self.data.get("languages", [])
        )

        if duplicate:
            QMessageBox.warning(
                self, "Duplicate language",
                "This language already exists."
            )
            return

        language["name"] = name

        self.save_data()
        self.refresh_all()

    def delete_language_row(self, language_id):

        self.delete_languages([language_id])

    def delete_selected_languages(self):

        selected = self.selected_ids(self.language_table)

        if not selected:
            QMessageBox.information(
                self, "No selection",
                "Please select at least one language."
            )
            return

        self.delete_languages(selected)

    def delete_languages(self, language_ids):

        languages = self.data.get("languages", [])

        selected_languages = [
            language for language in languages
            if language["id"] in language_ids
        ]

        if not selected_languages:
            return

        blocked = []

        for language in selected_languages:

            used_count = sum(
                1
                for vocabulary in self.data.get("vocabulary", [])
                for translation in vocabulary.get("translations", [])
                if translation.get("languageId") == language["id"]
            )

            if used_count:
                blocked.append(
                    f"{language['name']} ({used_count} translations)"
                )

        if blocked:
            QMessageBox.warning(
                self,
                "Language in use",
                "These languages have existing vocabulary translations "
                "and cannot be deleted:\n\n"
                + "\n".join(blocked)
                + "\n\nRemove or reassign those translations first."
            )
            return

        names = ", ".join(
            language["name"] for language in selected_languages
        )

        answer = QMessageBox.question(
            self,
            "Confirm deletion",
            f"Delete the following languages?\n\n{names}",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )

        if answer != QMessageBox.Yes:
            return

        self.data["languages"] = [
            language for language in languages
            if language["id"] not in language_ids
        ]

        self.save_data()
        self.refresh_all()
