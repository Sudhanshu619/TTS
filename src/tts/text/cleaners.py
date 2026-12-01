"""Basic text normalization. Number/abbreviation expansion to be added per language."""
import re
import unicodedata

_ws = re.compile(r"\s+")


def clean(text: str, lang: str) -> str:
    text = unicodedata.normalize("NFC", text)
    if lang == "en":
        text = text.lower()
    return _ws.sub(" ", text).strip()
