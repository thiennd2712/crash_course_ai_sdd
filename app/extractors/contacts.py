import re

_PHONE_REGEX = re.compile(
    r"(?:\+\d{1,3}[-. ]?)?"
    r"(?:\(?\d{1,4}\)?[-. ]?){2,5}"
    r"(?:ext\.?\s*\d+)?"
)

_NON_PHONE_EDGE = re.compile(r"^[^\d(+]+|[^)\d]+$")

_MIN_PHONE_DIGITS = 7


def extract_contacts(all_text: str) -> list[str]:
    matches = _PHONE_REGEX.finditer(all_text)
    seen: dict[str, bool] = {}

    for match in matches:
        raw = match.group()
        cleaned = _NON_PHONE_EDGE.sub("", raw)
        digit_count = sum(1 for ch in cleaned if ch.isdigit())
        if cleaned and digit_count >= _MIN_PHONE_DIGITS and cleaned not in seen:
            seen[cleaned] = True

    return list(seen.keys())
