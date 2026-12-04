from PyQt5.QtWidgets import (
    QTableWidgetItem, QHeaderView, QAbstractItemView,
    QCheckBox, QWidget, QHBoxLayout, QPushButton
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QColor, QBrush, QFont


class CategoriesTableHelpers:

    def setup_management_table(self, table, headers):

        table.setColumnCount(len(headers) + 1)
        table.setHorizontalHeaderLabels(["Select"] + headers)

        table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        table.setSelectionBehavior(QAbstractItemView.SelectRows)
        table.setSelectionMode(QAbstractItemView.NoSelection)

        table.setAlternatingRowColors(True)
        table.verticalHeader().setVisible(False)
        table.verticalHeader().setDefaultSectionSize(48)
        table.setShowGrid(True)
        table.setSortingEnabled(False)

        header = table.horizontalHeader()
        header.setDefaultAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        header.setSectionResizeMode(QHeaderView.Stretch)
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(
            table.columnCount() - 1,
            QHeaderView.ResizeToContents
        )

    def create_table_item(self, value, color, bold=False):

        item = QTableWidgetItem(str(value))
        item.setForeground(QBrush(QColor(color)))
        item.setTextAlignment(Qt.AlignVCenter | Qt.AlignLeft)

        font = QFont("Segoe UI", 10)
        font.setBold(bold)
        item.setFont(font)

        return item

    def add_row_checkbox(self, table, row, checked=False):

        checkbox = QCheckBox()
        checkbox.setCursor(Qt.PointingHandCursor)
        checkbox.setChecked(checked)

        container = QWidget()
        container.setAttribute(Qt.WA_TranslucentBackground)
        layout = QHBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        layout.addWidget(checkbox)

        table.setCellWidget(row, 0, container)

        checkbox.stateChanged.connect(
            lambda state, t=table: self.update_select_all_state(t)
        )

    def get_row_checkbox(self, table, row):

        container = table.cellWidget(row, 0)

        if container:
            return container.findChild(QCheckBox)

        return None

    def get_checked_ids(self, table):

        ids = []

        for row in range(table.rowCount()):

            checkbox = self.get_row_checkbox(table, row)

            if checkbox and checkbox.isChecked():

                item = table.item(row, 1)

                if item:
                    ids.append(int(item.text()))

        return ids

    def selected_ids(self, table):
        return self.get_checked_ids(table)

    def toggle_all_checkboxes(self, table, checked):

        for row in range(table.rowCount()):

            checkbox = self.get_row_checkbox(table, row)

            if checkbox:
                checkbox.blockSignals(True)
                checkbox.setChecked(bool(checked))
                checkbox.blockSignals(False)

        self.update_select_all_state(table)

    def update_select_all_state(self, table):

        selector = self._table_selectors.get(table)

        if selector is None:
            return

        total = table.rowCount()

        checked_count = sum(
            1 for row in range(total)
            if (
                self.get_row_checkbox(table, row)
                and self.get_row_checkbox(table, row).isChecked()
            )
        )

        selector.blockSignals(True)

        if total == 0 or checked_count == 0:
            selector.setCheckState(Qt.Unchecked)

        elif checked_count == total:
            selector.setCheckState(Qt.Checked)

        else:
            selector.setCheckState(Qt.PartiallyChecked)

        selector.blockSignals(False)

    # =====================================================
    # ACTION BUTTONS
    # =====================================================

    def add_action_buttons(
        self, table, row, record_id,
        edit_callback, delete_callback
    ):

        container = QWidget()
        container.setAttribute(Qt.WA_TranslucentBackground)
        layout = QHBoxLayout(container)
        layout.setContentsMargins(6, 4, 6, 4)
        layout.setSpacing(8)
        layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)

        edit_button = QPushButton("✎ Edit")
        edit_button.setObjectName("rowEditButton")
        edit_button.setCursor(Qt.PointingHandCursor)
        edit_button.setMinimumHeight(30)

        delete_button = QPushButton("✕ Delete")
        delete_button.setObjectName("rowDeleteButton")
        delete_button.setCursor(Qt.PointingHandCursor)
        delete_button.setMinimumHeight(30)

        # Pass the actual record ID, not the row number.
        edit_button.clicked.connect(
            lambda checked=False, rid=record_id:
                edit_callback(rid)
        )

        delete_button.clicked.connect(
            lambda checked=False, rid=record_id:
                delete_callback(rid)
        )

        layout.addWidget(edit_button)
        layout.addWidget(delete_button)

        table.setCellWidget(
            row, table.columnCount() - 1, container
        )

    # =====================================================
    # ADD TABLE ROW
    # =====================================================

    def add_table_row(
        self, table, row, values,
        edit_callback, delete_callback,
        selected_ids=None
    ):

        selected_ids = selected_ids or set()
        record_id = int(values[0][0])

        self.add_row_checkbox(
            table, row, record_id in selected_ids
        )

        for col, (value, color, bold) in enumerate(
            values, start=1
        ):

            table.setItem(
                row, col,
                self.create_table_item(value, color, bold)
            )

        self.add_action_buttons(
            table,
            row,
            record_id,
            edit_callback,
            delete_callback
        )