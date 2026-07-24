import re
from collections import Counter

from app.models import KeywordEntry

_STOP_WORDS: frozenset[str] = frozenset({
    "the", "a", "an", "in", "of", "and", "to", "is", "it", "for",
    "on", "that", "with", "as", "at", "be", "by", "or", "from",
    "this", "are", "was", "but", "not", "we", "they", "has", "had",
    "have", "been", "can", "will", "would", "could", "should", "may",
    "more", "one", "all", "no", "so", "if", "up", "out", "about",
    "than", "then", "also", "into", "over",
})


def extract_keywords(all_text: str) -> list[KeywordEntry]:
    tokens = [w.lower() for w in re.split(r"\W+", all_text) if w]
    filtered = [w for w in tokens if w not in _STOP_WORDS]
    counter = Counter(filtered)
    return [
        KeywordEntry(word=word, count=count)
        for word, count in counter.most_common(10)
    ]
