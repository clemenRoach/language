
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QTableWidget, QTableWidgetItem, QHeaderView,
    QGroupBox, QAbstractItemView
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont

from helpers import category_name, translation_for


class DashboardTabMixin:

    def build_dashboard(self):

        layout = QVBoxLayout(self.dashboard_tab)

        heading = QLabel("Dashboard")
        heading.setFont(QFont("Arial", 19, QFont.Bold))
        layout.addWidget(heading)

        # =====================================================
        # DASHBOARD METRIC CARDS
        # =====================================================

        cards = QHBoxLayout()
        self.metric_labels = {}

        for key, title in [
            ("vocabulary", "Vocabulary"),
            ("categories", "Categories"),
            ("languages", "Languages"),
            ("subcategories", "Subcategories")
        ]:

            box = QGroupBox(title)
            box_layout = QVBoxLayout(box)

            number = QLabel("0")
            number.setAlignment(Qt.AlignCenter)
            number.setFont(QFont("Arial", 25, QFont.Bold))

            box_layout.addWidget(number)

            self.metric_labels[key] = number
            cards.addWidget(box)

        layout.addLayout(cards)

        # =====================================================
        # RECENT VOCABULARY
        # =====================================================

        recent_title = QLabel("Recent Vocabulary")
        recent_title.setFont(QFont("Arial", 16, QFont.Bold))
        layout.addWidget(recent_title)

        self.recent_table = QTableWidget()

        self.recent_table.setEditTriggers(
            QAbstractItemView.NoEditTriggers
        )

        self.recent_table.setSelectionBehavior(
            QAbstractItemView.SelectRows
        )

        self.recent_table.setSelectionMode(
            QAbstractItemView.SingleSelection
        )

        self.recent_table.setAlternatingRowColors(True)

        self.recent_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.Stretch
        )

        self.recent_table.verticalHeader().setVisible(False)

        layout.addWidget(self.recent_table)

        # =====================================================
        # LANGUAGES
        # =====================================================

        languages_title = QLabel("Languages")
        languages_title.setFont(QFont("Arial", 16, QFont.Bold))
        layout.addWidget(languages_title)

        self.languages_label = QLabel()
        self.languages_label.setWordWrap(True)

        layout.addWidget(self.languages_label)

        layout.addStretch()

    # =====================================================
    # REFRESH DASHBOARD
    # =====================================================

    def refresh_dashboard(self):

        # -----------------------------------------------------
        # UPDATE METRIC CARDS
        # -----------------------------------------------------

        for key, label in self.metric_labels.items():

            count = len(self.data.get(key, []))

            label.setText(str(count))

        # -----------------------------------------------------
        # UPDATE LANGUAGE LIST
        # -----------------------------------------------------

        languages = self.data.get("languages", [])

        language_names = [
            f"🌐 {language.get('name', '')}"
            for language in languages
        ]

        self.languages_label.setText(
            "     ".join(language_names)
        )

        # -----------------------------------------------------
        # GET RECENT VOCABULARY
        # -----------------------------------------------------

        vocabulary = self.data.get("vocabulary", [])

        recent = vocabulary[-5:][::-1]

        # -----------------------------------------------------
        # SET TABLE COLUMNS
        # -----------------------------------------------------

        self.recent_table.setRowCount(len(recent))

        self.recent_table.setColumnCount(
            3 + len(languages)
        )

        headers = [
            "ID",
            "Category",
            "Type"
        ] + [
            language.get("name", "")
            for language in languages
        ]

        self.recent_table.setHorizontalHeaderLabels(headers)

        # -----------------------------------------------------
        # POPULATE RECENT VOCABULARY
        # -----------------------------------------------------

        for row, item in enumerate(recent):

            category_id = item.get("categoryId")

            category = category_name(
                self.data,
                category_id
            )

            values = [
                str(item.get("id", "")),
                str(category),
                str(item.get("type", ""))
            ]

            # Add translation for every configured language.
            for language in languages:

                translation = translation_for(
                    item,
                    language["id"]
                )

                values.append(
                    str(translation.get("content", ""))
                )

            for col, value in enumerate(values):

                cell = QTableWidgetItem(value)

                self.recent_table.setItem(
                    row,
                    col,
                    cell
                )

        self.recent_table.resizeRowsToContents()
