import re

_EMAIL_REGEX = re.compile(
    r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"
)


def extract_emails(all_text: str) -> list[str]:
    matches = _EMAIL_REGEX.finditer(all_text)
    seen: dict[str, bool] = {}

    for match in matches:
        email = match.group().strip().rstrip(".,;:)")
        if email and email not in seen:
            seen[email] = True

    return list(seen.keys())
