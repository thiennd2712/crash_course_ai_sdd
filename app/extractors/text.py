from collections import Counter

import pdfplumber

from app.models import ContentEntry


def extract_content(pdf: pdfplumber.PDF) -> list[ContentEntry]:
    entries: list[ContentEntry] = []
    for i, page in enumerate(pdf.pages):
        text = page.extract_text() or ""
        title = _detect_title(page)
        entries.append(ContentEntry(page=i + 1, text=text, title=title))
    return entries


def _detect_title(page: pdfplumber.page.Page) -> str | None:
    chars = page.chars
    if not chars:
        return None

    size_counter: Counter[float] = Counter()
    for char in chars:
        size_counter[round(char["size"], 1)] += 1

    if not size_counter:
        return None

    body_size = size_counter.most_common(1)[0][0]
    larger_chars = [c for c in chars if c["size"] > body_size]

    if larger_chars:
        larger_chars.sort(key=lambda c: (round(c["top"], 1), c["x0"]))
        lines: list[str] = []
        current_line: list[dict] = []
        current_top = larger_chars[0]["top"]

        for char in larger_chars:
            if abs(char["top"] - current_top) > char["size"] * 0.5:
                line_text = "".join(c["text"] for c in current_line)
                lines.append(line_text.strip())
                current_line = [char]
                current_top = char["top"]
            else:
                current_line.append(char)

        if current_line:
            line_text = "".join(c["text"] for c in current_line)
            lines.append(line_text.strip())

        for line in lines:
            if line:
                return line

    full_text = page.extract_text() or ""
    for line in full_text.split("\n"):
        stripped = line.strip()
        if stripped:
            return stripped

    return None
