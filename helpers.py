
def next_id(items):
    """Generate the next available numeric ID."""

    return max(
        (
            item.get("id", 0)
            for item in items
            if isinstance(item.get("id", 0), int)
        ),
        default=0
    ) + 1


def category_name(data, category_id):
    """Return the category name for a category ID."""

    for category in data.get("categories", []):
        if category.get("id") == category_id:
            return category.get("name", "Unknown")

    return "Unknown"


def subcategory_name(data, subcategory_id):
    """Return the subcategory name for a subcategory ID."""

    if subcategory_id is None:
        return "None"

    for subcategory in data.get("subcategories", []):
        if subcategory.get("id") == subcategory_id:
            return subcategory.get("name", "Unknown")

    return "Unknown"


def translation_for(item, language_id):
    """Find a translation for a particular language."""

    for translation in item.get("translations", []):
        if translation.get("languageId") == language_id:
            return translation

    return {
        "languageId": language_id,
        "content": "",
        "pronunciation": None
    }


def type_name(data, type_id):
    """Return a custom vocabulary type name."""

    for vocabulary_type in data.get("types", []):
        if vocabulary_type.get("id") == type_id:
            return vocabulary_type.get("name", "Unknown")

    return "Unknown"
