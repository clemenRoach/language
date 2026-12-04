
import re
import unicodedata


class TranslationPracticeHelpersMixin:

    def clear_practice_layout(self, layout):

        while layout.count():

            item = layout.takeAt(0)

            widget = item.widget()

            if widget is not None:
                widget.deleteLater()

            child_layout = item.layout()

            if child_layout is not None:
                self.clear_practice_layout(child_layout)

    # ======================================================
    # WORD
    # ======================================================

    def get_practice_word(self, translation):

        if not translation:
            return ""

        return str(
            translation.get("content", "") or ""
        ).strip()

    # ======================================================
    # PRONUNCIATION
    # ======================================================

    def get_practice_pronunciation(self, translation):

        if not translation:
            return ""

        return str(
            translation.get("pronunciation", "") or ""
        ).strip()

    # ======================================================
    # PRACTICE VALUE
    # ======================================================

    def get_practice_value(self, translation):

        word = self.get_practice_word(translation)

        pronunciation = self.get_practice_pronunciation(
            translation
        )

        if self.practice_use_pronunciation:
            return pronunciation or word

        return word or pronunciation

    # ======================================================
    # QUESTION DISPLAY
    # ======================================================

    def get_practice_question_display(self, translation):

        word = self.get_practice_word(translation)

        pronunciation = self.get_practice_pronunciation(
            translation
        )

        values = []

        if word:
            values.append(word)

        if pronunciation and pronunciation != word:
            values.append(pronunciation)

        return "\n".join(values)

    # ======================================================
    # GET TRANSLATION
    # ======================================================

    def get_practice_translation(self, entry, language_id):

        if not entry:
            return None

        for translation in entry.get("translations", []):

            if (
                str(translation.get("languageId"))
                == str(language_id)
            ):
                return translation

        return None

    # ======================================================
    # NORMALIZE ANSWER
    # ======================================================

    def normalize_practice_answer(self, answer):

        answer = str(answer or "")

        # Normalize Unicode characters.
        answer = unicodedata.normalize("NFC", answer)

        # Remove leading/trailing whitespace.
        answer = answer.strip()

        # Make comparison case-insensitive.
        answer = answer.casefold()

        # Normalize repeated spaces and line breaks.
        answer = re.sub(r"\s+", " ", answer)

        return answer
