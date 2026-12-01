"""Arabic text normalization helpers."""

import re

_DIACRITICS_AND_TATWEEL = re.compile(r"[\u064B-\u0652\u0640]")
_ALEF_VARIANTS = re.compile(r"[أإآٱ]")


def normalize_arabic(text: str) -> str:
    """Unify letter variants so matching does not depend on spelling quirks."""
    text = _DIACRITICS_AND_TATWEEL.sub("", text)
    text = _ALEF_VARIANTS.sub("ا", text)
    return text.replace("ى", "ي").replace("ة", "ه")
