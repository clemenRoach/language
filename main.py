
import sys

from PyQt5.QtWidgets import QApplication
from PyQt5.QtGui import QFont

from main_window import MainWindow


if __name__ == "__main__":

    app = QApplication(sys.argv)

    app.setStyle("Fusion")

    # Use a Windows font with better Indic-language support.
    app.setFont(QFont("Nirmala UI", 10))

    window = MainWindow()

    # Open the application maximized.
    window.showMaximized()

    sys.exit(app.exec_())
