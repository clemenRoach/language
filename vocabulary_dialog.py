
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout,
    QPushButton, QComboBox, QLineEdit,
    QGroupBox, QMessageBox
)

from helpers import next_id, translation_for


class VocabularyDialog(QDialog):

    def __init__(self, data, parent=None, item=None):
        super().__init__(parent)

        self.data = data
        self.item = item

        self.setWindowTitle(
            "Edit Vocabulary" if item else "Add Vocabulary"
        )
        self.setMinimumWidth(500)

        layout = QVBoxLayout(self)
        form = QFormLayout()

        # -------------------------------------------------
        # CATEGORY
        # -------------------------------------------------

        self.category_combo = QComboBox()

        for category in data.get("categories", []):
            self.category_combo.addItem(
                category["name"],
                category["id"]
            )

        # -------------------------------------------------
        # SUBCATEGORY
        # -------------------------------------------------

        self.subcategory_combo = QComboBox()

        self.category_combo.currentIndexChanged.connect(
            self.refresh_subcategories
        )

        # -------------------------------------------------
        # CUSTOM TYPE
        # -------------------------------------------------

        self.type_combo = QComboBox()

        for vocabulary_type in data.get("types", []):
            self.type_combo.addItem(
                vocabulary_type["name"]
            )

        form.addRow("Category:", self.category_combo)
        form.addRow("Subcategory:", self.subcategory_combo)
        form.addRow("Type:", self.type_combo)

        layout.addLayout(form)

        # -------------------------------------------------
        # TRANSLATION FIELDS
        # -------------------------------------------------

        self.fields = {}

        for language in data["languages"]:

            group = QGroupBox(language["name"])
            group_layout = QFormLayout(group)

            word_edit = QLineEdit()
            pronunciation_edit = QLineEdit()

            pronunciation_edit.setPlaceholderText("Optional")

            self.fields[language["id"]] = (
                word_edit,
                pronunciation_edit
            )

            group_layout.addRow("Word:", word_edit)
            group_layout.addRow(
                "Pronunciation:",
                pronunciation_edit
            )

            layout.addWidget(group)

        # -------------------------------------------------
        # RESTORE EXISTING VOCABULARY WHEN EDITING
        # -------------------------------------------------

        if item:

            category_index = self.category_combo.findData(
                item.get("categoryId")
            )

            if category_index >= 0:
                self.category_combo.setCurrentIndex(
                    category_index
                )

            # Refresh subcategories for the selected category.
            self.refresh_subcategories()

            subcategory_index = self.subcategory_combo.findData(
                item.get("subcategoryId")
            )

            if subcategory_index >= 0:
                self.subcategory_combo.setCurrentIndex(
                    subcategory_index
                )

            self.type_combo.setCurrentText(
                item.get("type", "")
            )

            for language in data["languages"]:

                translation = translation_for(
                    item,
                    language["id"]
                )

                word_edit, pronunciation_edit = self.fields[
                    language["id"]
                ]

                word_edit.setText(
                    translation.get("content", "")
                )

                pronunciation_edit.setText(
                    translation.get("pronunciation") or ""
                )

        # -------------------------------------------------
        # BUTTONS
        # -------------------------------------------------

        buttons = QHBoxLayout()

        save_button = QPushButton("Save")
        cancel_button = QPushButton("Cancel")

        save_button.clicked.connect(self.save_and_accept)
        cancel_button.clicked.connect(self.reject)

        buttons.addStretch()
        buttons.addWidget(save_button)
        buttons.addWidget(cancel_button)

        layout.addLayout(buttons)

    # =====================================================
    # FILTER SUBCATEGORIES BY SELECTED CATEGORY
    # =====================================================

    def refresh_subcategories(self):

        category_id = self.category_combo.currentData()

        previous_subcategory_id = (
            self.subcategory_combo.currentData()
        )

        self.subcategory_combo.blockSignals(True)
        self.subcategory_combo.clear()

        self.subcategory_combo.addItem(
            "No Subcategory",
            None
        )

        if category_id is not None:

            for subcategory in self.data.get(
                "subcategories", []
            ):

                if subcategory.get("categoryId") == category_id:

                    self.subcategory_combo.addItem(
                        subcategory["name"],
                        subcategory["id"]
                    )

        index = self.subcategory_combo.findData(
            previous_subcategory_id
        )

        if index >= 0:
            self.subcategory_combo.setCurrentIndex(index)

        self.subcategory_combo.blockSignals(False)

    # =====================================================
    # SAVE VALIDATION
    # =====================================================

    def save_and_accept(self):

        vocabulary = self.get_vocabulary()

        if vocabulary is not None:
            self.accept()

    # =====================================================
    # RETURN VOCABULARY DATA
    # =====================================================

    def get_vocabulary(self):

        translations = []

        for language in self.data["languages"]:

            word_edit, pronunciation_edit = self.fields[
                language["id"]
            ]

            word = word_edit.text().strip()

            if not word:
                QMessageBox.warning(
                    self,
                    "Missing translation",
                    f"Please enter the {language['name']} translation."
                )
                return None

            pronunciation = (
                pronunciation_edit.text().strip() or None
            )

            translations.append({
                "languageId": language["id"],
                "content": word,
                "pronunciation": pronunciation
            })

        # Category validation.
        category_id = self.category_combo.currentData()

        if category_id is None:
            QMessageBox.warning(
                self,
                "Category required",
                "Create a category first."
            )
            return None

        # Subcategory validation.
        subcategory_id = self.subcategory_combo.currentData()

        if subcategory_id is not None:

            valid_subcategory = any(
                subcategory["id"] == subcategory_id
                and subcategory["categoryId"] == category_id
                for subcategory in self.data.get(
                    "subcategories", []
                )
            )

            if not valid_subcategory:
                QMessageBox.warning(
                    self,
                    "Invalid subcategory",
                    "Select a subcategory belonging to the chosen category."
                )
                return None

        # Custom type validation.
        type_name = self.type_combo.currentText().strip()

        if not type_name:
            QMessageBox.warning(
                self,
                "Type required",
                "Create a vocabulary type first."
            )
            return None

        valid_type = any(
            vocabulary_type["name"].casefold() == type_name.casefold()
            for vocabulary_type in self.data.get("types", [])
        )

        if not valid_type:
            QMessageBox.warning(
                self,
                "Invalid type",
                "Select a valid custom vocabulary type."
            )
            return None

        return {
            "id": (
                self.item["id"]
                if self.item
                else next_id(self.data["vocabulary"])
            ),
            "categoryId": category_id,
            "subcategoryId": subcategory_id,
            "type": type_name,
            "translations": translations
        }
