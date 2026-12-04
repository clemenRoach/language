
import json
import os
import copy
from datetime import datetime

from PyQt5.QtWidgets import QMessageBox

from config import FILE_NAME, DEFAULT_DATA


# ==================================================
# CURRENT DATA VERSION
# ==================================================

CURRENT_VERSION = 3


# ==================================================
# MIGRATE DATA
# ==================================================

def migrate_data(data):
    """
    Prepare older data for the current application format.

    Version 3:
        categories
        subcategories
        types
        languages
        vocabulary
    """

    if not isinstance(data, dict):
        raise ValueError("JSON root must be an object.")

    data = copy.deepcopy(data)

    data.setdefault("format", "language_learning_backup")
    data.setdefault("exportedAt", datetime.now().isoformat())

    version = data.get("version", 3)

    if not isinstance(version, int) or isinstance(version, bool) or version < 1:
        raise ValueError("Invalid data version.")

    if version > CURRENT_VERSION:
        raise ValueError(
            f"This file uses version {version}, "
            f"but this application supports up to version "
            f"{CURRENT_VERSION}."
        )

    # Ensure all required collections exist.
    data.setdefault("categories", [])
    data.setdefault("subcategories", [])
    data.setdefault("types", [])
    data.setdefault("languages", [])
    data.setdefault("vocabulary", [])

    # Preserve existing vocabulary types by creating
    # custom type records for values not already registered.
    existing_type_names = {
        str(item.get("name", "")).strip().casefold()
        for item in data["types"]
        if isinstance(item, dict)
    }

    next_type_id = max(
        [
            item.get("id", 0)
            for item in data["types"]
            if isinstance(item, dict)
            and isinstance(item.get("id"), int)
            and not isinstance(item.get("id"), bool)
        ],
        default=0
    ) + 1

    for entry in data["vocabulary"]:

        if not isinstance(entry, dict):
            continue

        type_name = str(entry.get("type", "")).strip()

        if not type_name:
            continue

        normalized_name = type_name.casefold()

        if normalized_name not in existing_type_names:

            data["types"].append({
                "id": next_type_id,
                "name": type_name
            })

            existing_type_names.add(normalized_name)

            next_type_id += 1

    # Ensure every vocabulary entry has a subcategoryId.
    for entry in data["vocabulary"]:

        if isinstance(entry, dict):
            entry.setdefault("subcategoryId", None)

    # Update data version.
    data["version"] = CURRENT_VERSION

    return data


# ==================================================
# VALIDATE DATA
# ==================================================

def validate_data(data):

    if not isinstance(data, dict):
        raise ValueError("JSON root must be an object.")

    required = [
        "format",
        "version",
        "exportedAt",
        "categories",
        "subcategories",
        "types",
        "languages",
        "vocabulary"
    ]

    for key in required:

        if key not in data:
            raise ValueError(
                f"Missing required field: {key}"
            )

    if data["version"] != CURRENT_VERSION:
        raise ValueError(
            f"Expected data version {CURRENT_VERSION}."
        )

    collections = [
        "categories",
        "subcategories",
        "types",
        "languages",
        "vocabulary"
    ]

    for key in collections:

        if not isinstance(data[key], list):
            raise ValueError(
                f"{key} must be a JSON array."
            )

    # --------------------------------------------------
    # VALIDATE CATEGORIES
    # --------------------------------------------------

    for item in data["categories"]:

        if not isinstance(item, dict):
            raise ValueError("Invalid category object.")

        if "id" not in item or "name" not in item:
            raise ValueError(
                "Each category must contain id and name."
            )

    category_ids = {
        item["id"] for item in data["categories"]
    }

    # --------------------------------------------------
    # VALIDATE SUBCATEGORIES
    # --------------------------------------------------

    for item in data["subcategories"]:

        if not isinstance(item, dict):
            raise ValueError("Invalid subcategory object.")

        if not all(
            key in item
            for key in ["id", "categoryId", "name"]
        ):
            raise ValueError(
                "Each subcategory must contain id, categoryId and name."
            )

        if item["categoryId"] not in category_ids:
            raise ValueError(
                "A subcategory refers to a category that does not exist."
            )

    subcategory_ids = {
        item["id"] for item in data["subcategories"]
    }

    # --------------------------------------------------
    # VALIDATE TYPES
    # --------------------------------------------------

    for item in data["types"]:

        if not isinstance(item, dict):
            raise ValueError("Invalid type object.")

        if "id" not in item or "name" not in item:
            raise ValueError(
                "Each custom type must contain id and name."
            )

    # --------------------------------------------------
    # VALIDATE LANGUAGES
    # --------------------------------------------------

    for item in data["languages"]:

        if not isinstance(item, dict):
            raise ValueError("Invalid language object.")

        if "id" not in item or "name" not in item:
            raise ValueError(
                "Each language must contain id and name."
            )

    # --------------------------------------------------
    # VALIDATE VOCABULARY
    # --------------------------------------------------

    for item in data["vocabulary"]:

        if not isinstance(item, dict):
            raise ValueError(
                "Vocabulary entries must be objects."
            )

        required_vocabulary_fields = [
            "id",
            "categoryId",
            "type",
            "translations"
        ]

        for key in required_vocabulary_fields:

            if key not in item:
                raise ValueError(
                    f"Vocabulary entry is missing {key}."
                )

        if item["categoryId"] not in category_ids:
            raise ValueError(
                "A vocabulary entry refers to a category that does not exist."
            )

        subcategory_id = item.get("subcategoryId")

        if (
            subcategory_id is not None
            and subcategory_id not in subcategory_ids
        ):
            raise ValueError(
                "A vocabulary entry refers to a subcategory that does not exist."
            )

        if not isinstance(item["translations"], list):
            raise ValueError(
                "Translations must be an array."
            )


# ==================================================
# LOAD DATA
# ==================================================

def load_data():

    if os.path.exists(FILE_NAME):

        try:

            with open(FILE_NAME, "r", encoding="utf-8") as f:
                loaded = json.load(f)

            loaded = migrate_data(loaded)

            validate_data(loaded)

            # Save migrated data in the current format.
            save_data(loaded)

            return loaded

        except Exception as error:

            QMessageBox.warning(
                None,
                "Backup file problem",
                f"Could not load {FILE_NAME}.\n"
                f"Using default data.\n\n{error}"
            )

    # Use default data if the backup file
    # does not exist or cannot be loaded.
    default_data = migrate_data(
        copy.deepcopy(DEFAULT_DATA)
    )

    validate_data(default_data)

    return default_data


# ==================================================
# SAVE DATA
# ==================================================

def save_data(data):

    data = migrate_data(data)

    validate_data(data)

    data["exportedAt"] = datetime.now().isoformat()

    with open(FILE_NAME, "w", encoding="utf-8") as f:

        json.dump(
            data,
            f,
            ensure_ascii=False,
            indent=4
        )


# ==================================================
# EXPORT DATA
# ==================================================

def export_data(data, path):

    export_copy = migrate_data(data)

    validate_data(export_copy)

    export_copy["exportedAt"] = datetime.now().isoformat()

    with open(path, "w", encoding="utf-8") as f:

        json.dump(
            export_copy,
            f,
            ensure_ascii=False,
            indent=4
        )


# ==================================================
# IMPORT DATA
# ==================================================

def import_data(path):

    with open(path, "r", encoding="utf-8") as f:
        imported = json.load(f)

    imported = migrate_data(imported)

    validate_data(imported)

    return imported
