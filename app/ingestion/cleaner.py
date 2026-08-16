"""Text cleaning and normalization module."""

import re
import unicodedata


class TextCleaner:
    """Preprocesses raw extracted document text for high-quality embedding."""

    @staticmethod
    def clean(text: str) -> str:
        """Apply comprehensive text normalization pipeline."""
        if not text:
            return ""

        # Normalize unicode characters (NFKC)
        normalized = unicodedata.normalize("NFKC", text)

        # Replace non-breaking spaces and special quotes
        normalized = normalized.replace("\u00a0", " ")
        normalized = normalized.replace("“", '"').replace("”", '"')
        normalized = normalized.replace("‘", "'").replace("’", "'")
        normalized = normalized.replace("—", " - ").replace("–", " - ")

        # Remove decorative divider lines (e.g., ====, ----, ****)
        normalized = re.sub(r'^[=\-*_#~]{3,}\s*$', '', normalized, flags=re.MULTILINE)

        # Normalize multiple horizontal whitespaces
        normalized = re.sub(r'[ \t]+', ' ', normalized)

        # Normalize consecutive newlines (max 2 consecutive newlines)
        normalized = re.sub(r'\n{3,}', '\n\n', normalized)

        # Strip leading and trailing whitespace per line
        lines = [line.strip() for line in normalized.split('\n')]
        cleaned = '\n'.join(line for line in lines if line)

        return cleaned.strip()
