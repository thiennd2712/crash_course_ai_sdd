import re

import pdfplumber

_TEXT_URL_REGEX = re.compile(
    r"(?:https?://[^\s<>\"{}|\\^`\[\]]+"
    r"|www\.[^\s<>\"{}|\\^`\[\]]+\.[^\s<>\"{}|\\^`\[\]]+"
    r"|ftp://[^\s<>\"{}|\\^`\[\]]+"
    r"|mailto:[^\s<>\"{}|\\^`\[\]]+)"
)


def extract_links(pdf: pdfplumber.PDF) -> list[str]:
    seen: dict[str, bool] = {}

    for page in pdf.pages:
        text = page.extract_text() or ""
        for match in _TEXT_URL_REGEX.finditer(text):
            url = match.group().strip().rstrip(".,;:)")
            if url and url not in seen:
                seen[url] = True

        _extract_annotation_urls(page, seen)

    return list(seen.keys())


def _extract_annotation_urls(
    page: pdfplumber.page.Page, seen: dict[str, bool]
) -> None:
    annots = page.annots or []
    for annot in annots:
        uri = _get_uri_from_annot(annot)
        if uri and uri not in seen:
            seen[uri] = True


def _get_uri_from_annot(annot: dict) -> str | None:
    action = annot.get("A")
    if isinstance(action, dict):
        return action.get("URI")

    action = annot.get("action")
    if isinstance(action, dict):
        return action.get("URI")

    data = annot.get("data")
    if isinstance(data, dict):
        a = data.get("A")
        if isinstance(a, dict):
            return a.get("URI")

    return None
