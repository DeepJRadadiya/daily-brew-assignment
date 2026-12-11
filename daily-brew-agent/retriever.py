"""Load the knowledge base and retrieve relevant entries with BM25."""

import re
from dataclasses import dataclass
from pathlib import Path

from rank_bm25 import BM25Okapi


_TOKEN_PATTERN = re.compile(r"[^\W_]+", re.UNICODE)
_HINGLISH_WORD_MAP = {
    "kitne": "how many",
    "din": "days",
    "kaise": "how",
    "banaye": "make brewing",
    "ghar": "home",
    "kab": "when",
}
_STOP_WORDS = {
    "a", "an", "and", "are", "as", "at", "be", "been", "being", "but",
    "by", "can", "could", "did", "do", "does", "for", "from", "had", "has",
    "have", "he", "her", "here", "hers", "him", "his", "how", "i", "if",
    "in", "into", "is", "it", "its", "may", "me", "might", "more", "much",
    "must", "my", "of", "on", "or", "our", "ours", "please", "she", "should",
    "some", "than", "that", "the", "their", "theirs", "them", "then", "there",
    "these", "they", "this", "those", "to", "us", "was", "we", "were", "what",
    "when", "where", "which", "who", "why", "will", "with", "would", "you",
    "your", "yours", "ka", "ke", "ki", "ko", "se", "me", "mein", "par", "pe",
    "hai", "hain", "ho", "kya", "aur", "bhi", "ye", "yeh", "woh", "kar",
    "karo", "karu", "kare", "karein", "tak",
}
_SYNONYM_GROUPS = {
    "refund": ("refund", "money"),
    "money": ("money", "refund"),
    "arrived": ("arrived", "arrival", "delivery"),
    "arrival": ("arrived", "arrival", "delivery"),
    "delivery": ("arrived", "arrival", "delivery"),
    "diabetic": ("diabetic", "diabetes", "sugar"),
    "diabetes": ("diabetic", "diabetes", "sugar"),
    "sugar": ("diabetic", "diabetes", "sugar"),
    "allergy": ("allergy", "allergies", "allergic", "nut", "nuts"),
    "allergies": ("allergy", "allergies", "allergic", "nut", "nuts"),
    "allergic": ("allergy", "allergies", "allergic", "nut", "nuts"),
    "nut": ("allergy", "allergies", "allergic", "nut", "nuts"),
    "nuts": ("allergy", "allergies", "allergic", "nut", "nuts"),
    "parcel": ("parcel", "package", "order", "orders", "delivery"),
    "package": ("parcel", "package", "order", "orders", "delivery"),
    "order": ("parcel", "package", "order", "orders", "delivery"),
    "orders": ("parcel", "package", "order", "orders", "delivery"),
}
_ORDER_COMPLAINT_CUES = {
    "refund", "refunds", "refunded", "money", "cash", "wait", "waiting",
    "waited", "late", "lateness", "delay", "delayed", "overdue", "missing",
}
_ORDER_COMPLAINT_TERMS = (
    "order", "orders", "delivery", "ship", "shipping", "status", "support",
)
_HEALTH_ENTRY_ID = "kb-003"


@dataclass(frozen=True)
class KBEntry:
    """A parsed knowledge-base entry."""

    id: str
    topic: str
    text: str
    score: float = 0.0


def _tokenize(text: str) -> list[str]:
    tokens = []
    for token in _TOKEN_PATTERN.findall(text.casefold()):
        mapped = _HINGLISH_WORD_MAP.get(token, token)
        for mapped_token in _TOKEN_PATTERN.findall(mapped):
            if mapped_token in _STOP_WORDS:
                continue
            related_tokens = _SYNONYM_GROUPS.get(mapped_token, (mapped_token,))
            tokens.extend(
                related_token
                for related_token in related_tokens
                if related_token not in _STOP_WORDS
            )
    return tokens


def _expand_order_complaint_terms(tokens: list[str]) -> list[str]:
    """Broaden late, missing, or refund complaints to order-related terms."""
    if _ORDER_COMPLAINT_CUES.intersection(tokens):
        return [*tokens, *_ORDER_COMPLAINT_TERMS]
    return tokens


def load_kb(kb_dir: str | Path = "kb") -> list[KBEntry]:
    """Load Markdown entries with id, topic, and text fields."""
    entries = []
    for path in sorted(Path(kb_dir).glob("*.md")):
        fields = {}
        for line in path.read_text(encoding="utf-8").splitlines():
            key, separator, value = line.partition(":")
            if separator and key.strip() in {"id", "topic", "text"}:
                fields[key.strip()] = value.strip()

        missing_fields = {"id", "topic", "text"} - fields.keys()
        if missing_fields:
            missing = ", ".join(sorted(missing_fields))
            raise ValueError(f"{path} is missing required field(s): {missing}")
        entries.append(KBEntry(**fields))

    if not entries:
        raise ValueError(f"No Markdown knowledge-base entries found in {kb_dir}")
    return entries


def retrieve(
    question: str,
    kb_dir: str | Path = "kb",
    max_other_entries: int = 3,
) -> list[KBEntry]:
    """Return kb-003 and up to max_other_entries positive BM25 matches."""
    if max_other_entries < 0:
        raise ValueError("max_other_entries cannot be negative")

    entries = load_kb(kb_dir)
    health_entry = next(
        (entry for entry in entries if entry.id == _HEALTH_ENTRY_ID), None
    )
    if health_entry is None:
        raise ValueError(f"Required knowledge-base entry {_HEALTH_ENTRY_ID} not found")

    corpus = [_tokenize(f"{entry.topic} {entry.text}") for entry in entries]
    query_tokens = _expand_order_complaint_terms(_tokenize(question))
    scores = BM25Okapi(corpus).get_scores(query_tokens)

    health_index = entries.index(health_entry)
    always_returned = KBEntry(
        id=health_entry.id,
        topic=health_entry.topic,
        text=health_entry.text,
        score=float(scores[health_index]),
    )
    ranked = sorted(
        (
            (float(score), index, entry)
            for index, (score, entry) in enumerate(zip(scores, entries))
            if entry.id != _HEALTH_ENTRY_ID and score > 0
        ),
        key=lambda item: item[0],
        reverse=True,
    )

    matches = [
        KBEntry(entry.id, entry.topic, entry.text, score)
        for score, _, entry in ranked[:max_other_entries]
    ]
    return [always_returned, *matches]