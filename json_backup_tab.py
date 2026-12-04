
import json

from PyQt5.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTextEdit, QGroupBox, QFileDialog, QMessageBox
)
from PyQt5.QtGui import QFont

from data_manager import (
    export_data,
    import_data,
    validate_data,
    migrate_data
)


class JsonBackupTabMixin:

    def build_json_tab(self):
        layout = QVBoxLayout(self.json_tab)

        heading = QLabel("🧩 JSON Data Viewer and Editor")
        heading.setFont(QFont("Arial", 19, QFont.Bold))
        layout.addWidget(heading)

        self.json_editor = QTextEdit()
        self.json_editor.setFont(QFont("Consolas", 10))
        self.json_editor.setMinimumHeight(450)
        layout.addWidget(self.json_editor)

        buttons = QHBoxLayout()

        refresh_button = QPushButton("Reload Current JSON")
        apply_button = QPushButton("Apply JSON Changes")

        refresh_button.clicked.connect(self.refresh_json_editor)
        apply_button.clicked.connect(self.apply_json_changes)

        buttons.addWidget(refresh_button)
        buttons.addWidget(apply_button)
        buttons.addStretch()

        layout.addLayout(buttons)

    def build_backup_tab(self):
        layout = QVBoxLayout(self.backup_tab)

        heading = QLabel("💾 Backup Management")
        heading.setFont(QFont("Arial", 19, QFont.Bold))
        layout.addWidget(heading)

        export_group = QGroupBox("Export Backup")
        export_layout = QVBoxLayout(export_group)

        export_button = QPushButton("⬇ Export JSON Backup")
        export_button.clicked.connect(self.export_backup)

        export_layout.addWidget(
            QLabel("Save your current data as a JSON file.")
        )
        export_layout.addWidget(export_button)
        layout.addWidget(export_group)

        import_group = QGroupBox("Import Backup")
        import_layout = QVBoxLayout(import_group)

        import_button = QPushButton("Import JSON Backup")
        import_button.clicked.connect(self.import_backup)

        import_layout.addWidget(
            QLabel("Load a previously saved JSON backup.")
        )
        import_layout.addWidget(import_button)
        layout.addWidget(import_group)

        layout.addStretch()

    def refresh_json_editor(self):
        self.json_editor.setPlainText(
            json.dumps(
                self.data,
                ensure_ascii=False,
                indent=4
            )
        )

    def apply_json_changes(self):
        try:
            updated = json.loads(
                self.json_editor.toPlainText()
            )

            # Upgrade older JSON structures to version 4.
            updated = migrate_data(updated)

            # Validate before replacing current application data.
            validate_data(updated)

            # Save the new data first.
            self.data = updated
            self.save_data()

            self.refresh_all()

            QMessageBox.information(
                self,
                "Success",
                "JSON updated successfully."
            )

        except (
            json.JSONDecodeError,
            ValueError,
            TypeError,
            KeyError,
            OSError
        ) as error:
            QMessageBox.critical(
                self,
                "Invalid JSON",
                str(error)
            )

    def export_backup(self):
        path, _ = QFileDialog.getSaveFileName(
            self,
            "Export JSON Backup",
            "language_learning_backup.json",
            "JSON Files (*.json)"
        )

        if not path:
            return

        try:
            export_data(self.data, path)

            QMessageBox.information(
                self,
                "Export complete",
                f"Backup exported successfully:\n{path}"
            )

        except (OSError, ValueError, TypeError, KeyError) as error:
            QMessageBox.critical(
                self,
                "Export error",
                str(error)
            )

    def import_backup(self):
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Import JSON Backup",
            "",
            "JSON Files (*.json)"
        )

        if not path:
            return

        try:
            imported = import_data(path)

            answer = QMessageBox.question(
                self,
                "Replace current data?",
                "Importing will replace your current data. Continue?",
                QMessageBox.Yes | QMessageBox.No
            )

            if answer != QMessageBox.Yes:
                return

            self.data = imported
            self.save_data()
            self.refresh_all()

            QMessageBox.information(
                self,
                "Import complete",
                "Backup imported successfully."
            )

        except (
            OSError,
            json.JSONDecodeError,
            ValueError,
            TypeError,
            KeyError
        ) as error:
            QMessageBox.critical(
                self,
                "Import failed",
                str(error)
            )
