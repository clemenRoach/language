
from PyQt5.QtWidgets import QDialog
from PyQt5.QtCore import Qt

from vocabulary_workspace_ui import VocabularyWorkspaceUIMixin
from vocabulary_workspace_table import VocabularyWorkspaceTableMixin
from vocabulary_workspace_actions import VocabularyWorkspaceActionsMixin


class VocabularyWorkspaceDialog(
    QDialog,
    VocabularyWorkspaceUIMixin,
    VocabularyWorkspaceTableMixin,
    VocabularyWorkspaceActionsMixin
):

    def __init__(self, data, parent=None):
        super().__init__(parent)

        self.data = data
        self.parent_window = parent

        self.languages = self.data.get("languages", [])

        self.edit_mode = False
        self.loading_table = False

        self.visible_vocabulary_ids = []

        self.setWindowTitle("Vocabulary Workspace")

        self.setWindowFlags(
            Qt.Window |
            Qt.WindowMinMaxButtonsHint |
            Qt.WindowCloseButtonHint
        )

        self.resize(1400, 850)
        self.setMinimumSize(900, 600)

        self.build_ui()

        self.setWindowState(
            self.windowState() | Qt.WindowMaximized
        )
