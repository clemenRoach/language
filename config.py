import os
from datetime import datetime

BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

FILE_NAME = os.path.join(
    BASE_DIR,
    "language_backup.json"
)

DEFAULT_DATA = {
    "format": "language_learning_backup",
    "version": 3,
    "exportedAt": datetime.now().isoformat(),

    "categories": [],
    "subcategories": [],
    "types": [],
    "languages": [],
    "vocabulary": []
}