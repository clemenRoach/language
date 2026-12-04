
from PyQt5.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QLabel,
    QTabWidget,
    QMessageBox,
    QPushButton
)

from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt

from data_manager import load_data, save_data

from dashboard_tab import DashboardTabMixin
from vocabulary_tab import VocabularyTabMixin
from categories.categories_tab import CategoriesTabMixin
from json_backup_tab import JsonBackupTabMixin
from translation_tab import TranslationTabMixin


class MainWindow(
    QMainWindow,
    DashboardTabMixin,
    VocabularyTabMixin,
    CategoriesTabMixin,
    JsonBackupTabMixin,
    TranslationTabMixin
):

    def __init__(self):

        super().__init__()

        # --------------------------------------------------
        # LOAD APPLICATION DATA
        # --------------------------------------------------

        self.data = load_data()

        # --------------------------------------------------
        # WINDOW SETTINGS
        # --------------------------------------------------

        self.setWindowTitle("Language Learning Studio")
        self.resize(1250, 780)

        # --------------------------------------------------
        # APPLICATION STYLING
        # --------------------------------------------------

        self.setStyleSheet("""
            QMainWindow, QWidget {
                background: #f5f6fb;
                color: #20243a;
                font-size: 14px;
            }

            QLabel#HeroTitle {
                color: white;
                font-size: 14px;
                font-weight: bold;
            }

            QLabel#HeroSubtitle {
                color: #e0e7ff;
                font-size: 12px;
            }

            QTabWidget::pane {
                border: 1px solid #dfe3ee;
                background: white;
                border-radius: 8px;
                top: -1px;
            }

            QTabBar::tab {
                background: #e8eaf4;
                color: #20243a;
                padding: 7px 12px;
                margin-right: 3px;
                min-height: 23px;
                font-size: 12px;
                border-top-left-radius: 5px;
                border-top-right-radius: 5px;
            }

            QTabBar::tab:selected {
                background: #4f46e5;
                color: white;
            }

            QTabBar::tab:hover:!selected {
                background: #d9dcf0;
            }

            QPushButton {
                background: #4f46e5;
                color: white;
                border: none;
                padding: 9px 15px;
                border-radius: 6px;
            }

            QPushButton:hover {
                background: #3730a3;
            }

            QLineEdit, QComboBox, QTextEdit {
                background: white;
                border: 1px solid #cfd4e2;
                border-radius: 5px;
                padding: 7px;
            }

            QTableWidget {
                background: white;
                gridline-color: #e5e7eb;
                border: 1px solid #e5e7eb;
            }

            QTableWidget::item:selected {
                background: #dbeafe;
                color: #20243a;
            }

            QHeaderView::section {
                background: #eef0f8;
                padding: 8px;
                border: none;
                font-weight: bold;
            }

            QGroupBox {
                background: white;
                border: 1px solid #dfe3ee;
                border-radius: 8px;
                margin-top: 10px;
                padding: 12px;
                font-weight: bold;
            }
        """)

        # --------------------------------------------------
        # ROOT WIDGET
        # --------------------------------------------------

        root = QWidget()
        self.setCentralWidget(root)

        main_layout = QVBoxLayout(root)

        # No outer margins or spacing.
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # --------------------------------------------------
        # HERO HEADER
        # --------------------------------------------------

        self.hero = QWidget()

        self.hero.setStyleSheet("""
            QWidget {
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:0,
                    stop:0 #312e81,
                    stop:1 #6366f1
                );
                border-radius: 0px;
            }
        """)

        hero_layout = QVBoxLayout(self.hero)
        hero_layout.setContentsMargins(15, 10, 15, 10)

        title = QLabel("📚 Language Learning Studio")
        title.setObjectName("HeroTitle")
        title.setFont(QFont("Segoe UI", 15, QFont.Bold))

        subtitle = QLabel(
            "Manage your Tamil, Hindi and English vocabulary "
            "and practice your language skills."
        )

        subtitle.setObjectName("HeroSubtitle")

        hero_layout.addWidget(title)
        hero_layout.addWidget(subtitle)

        main_layout.addWidget(self.hero)

        # --------------------------------------------------
        # APPLICATION TABS
        # --------------------------------------------------

        self.tabs = QTabWidget()
        self.tabs.setDocumentMode(True)

        main_layout.addWidget(self.tabs, 1)

        # --------------------------------------------------
        # CREATE TAB WIDGETS
        # --------------------------------------------------

        self.dashboard_tab = QWidget()
        self.vocabulary_tab = QWidget()
        self.practice_tab = QWidget()
        self.categories_tab = QWidget()
        self.json_tab = QWidget()
        self.backup_tab = QWidget()

        # --------------------------------------------------
        # ADD TABS
        # --------------------------------------------------

        self.tabs.addTab(
            self.dashboard_tab,
            "Dashboard"
        )

        self.tabs.addTab(
            self.vocabulary_tab,
            "Vocabulary"
        )

        self.tabs.addTab(
            self.practice_tab,
            "🌐 Practice"
        )

        self.tabs.addTab(
            self.categories_tab,
            "Categories"
        )

        self.tabs.addTab(
            self.json_tab,
            "JSON Viewer / Editor"
        )

        self.tabs.addTab(
            self.backup_tab,
            "Import / Export"
        )

        # --------------------------------------------------
        # FLOATING ARROW BUTTON
        # --------------------------------------------------

        self.header_visible = True

        # Parent is root, not the layout.
        # The button does not consume layout space.

        self.header_toggle_button = QPushButton(root)

        self.header_toggle_button.setText("⌃")

        self.header_toggle_button.setFixedSize(44, 36)

        self.header_toggle_button.setFont(
            QFont("Segoe UI Symbol", 28, QFont.Bold)
        )

        self.header_toggle_button.setCursor(
            Qt.PointingHandCursor
        )

        self.header_toggle_button.setToolTip(
            "Hide header and tabs"
        )

        self.header_toggle_button.setFocusPolicy(
            Qt.NoFocus
        )

        # Square floating button.
        self.header_toggle_button.setStyleSheet("""
            QPushButton {
                background-color: #1F2937;
                color: #FFFFFF;
                border: 1px solid #374151;
                border-radius: 0px;
                padding: 0px;
                margin: 0px;
            }

            QPushButton:hover {
                background-color: #4F46E5;
                border: 1px solid #6366F1;
                color: #FFFFFF;
            }

            QPushButton:pressed {
                background-color: #3730A3;
                border: 1px solid #4338CA;
            }
        """)

        self.header_toggle_button.clicked.connect(
            self.toggle_header
        )

        # Position the floating button initially.
        self.position_floating_button()
        self.header_toggle_button.raise_()

        # --------------------------------------------------
        # BUILD EACH TAB
        # --------------------------------------------------

        self.build_dashboard()
        self.build_vocabulary()

        # Build practice tab before refreshing its languages.
        self.build_translation_tab()

        self.build_categories()
        self.build_json_tab()
        self.build_backup_tab()

        # --------------------------------------------------
        # LOAD INITIAL DATA
        # --------------------------------------------------

        self.refresh_all()

        # Keep the floating arrow above all other widgets.
        self.position_floating_button()
        self.header_toggle_button.raise_()

    # ------------------------------------------------------
    # POSITION FLOATING ARROW
    # ------------------------------------------------------

    def position_floating_button(self):

        if not hasattr(self, "header_toggle_button"):
            return

        root = self.centralWidget()

        if root is None:
            return

        # Horizontally centered, touching the top edge.
        x = (
            root.width() -
            self.header_toggle_button.width()
        ) // 2

        y = 0

        self.header_toggle_button.move(x, y)
        self.header_toggle_button.raise_()

    # ------------------------------------------------------
    # HANDLE WINDOW RESIZING
    # ------------------------------------------------------

    def resizeEvent(self, event):

        super().resizeEvent(event)

        self.position_floating_button()

    # ------------------------------------------------------
    # TOGGLE HERO HEADER AND TAB BAR
    # ------------------------------------------------------

    def toggle_header(self):

        self.header_visible = not self.header_visible

        if self.header_visible:

            # Show hero header and tab navigation.
            self.hero.show()
            self.tabs.tabBar().show()

            # Up arrow: click to hide.
            self.header_toggle_button.setText("⌃")

            self.header_toggle_button.setToolTip(
                "Hide header and tabs"
            )

        else:

            # Hide hero header and tab navigation.
            self.hero.hide()
            self.tabs.tabBar().hide()

            # Down arrow: click to show.
            self.header_toggle_button.setText("⌄")

            self.header_toggle_button.setToolTip(
                "Show header and tabs"
            )

        # Refresh layout without reserving space for the arrow.
        self.centralWidget().layout().activate()

        self.position_floating_button()
        self.header_toggle_button.raise_()

    # ------------------------------------------------------
    # SAVE DATA
    # ------------------------------------------------------

    def save_data(self):

        try:
            save_data(self.data)

        except OSError as error:

            QMessageBox.critical(
                self,
                "Save error",
                str(error)
            )

    # ------------------------------------------------------
    # REFRESH ALL TABS
    # ------------------------------------------------------

    def refresh_all(self):

        self.refresh_dashboard()

        self.refresh_vocabulary_filters()

        self.refresh_vocabulary()

        self.refresh_categories()

        self.refresh_json_editor()

        # Refresh practice language selections only
        # after the practice tab has been initialized.

        if hasattr(self, "practice_language_checks"):
            self.refresh_practice_languages()
