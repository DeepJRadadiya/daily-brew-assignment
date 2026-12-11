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
    "banaye": "make",
    "ghar": "home",
    "kab": "when",
}
_HEALTH_ENTRY_ID = "kb-003"
_MAX_OTHER_ENTRIES = 3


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
        tokens.extend(_TOKEN_PATTERN.findall(mapped))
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
    max_other_entries: int = _MAX_OTHER_ENTRIES,
) -> list[KBEntry]:
    """Return kb-003 and up to three positive-scoring BM25 matches."""
    if max_other_entries < 0:
        raise ValueError("max_other_entries cannot be negative")

    entries = load_kb(kb_dir)
    health_entry = next(
        (entry for entry in entries if entry.id == _HEALTH_ENTRY_ID), None
    )
    if health_entry is None:
        raise ValueError(f"Required knowledge-base entry {_HEALTH_ENTRY_ID} not found")

    corpus = [_tokenize(f"{entry.topic} {entry.text}") for entry in entries]
    query_tokens = _tokenize(question)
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

    limit = min(max_other_entries, _MAX_OTHER_ENTRIES)
    matches = [
        KBEntry(entry.id, entry.topic, entry.text, score)
        for score, _, entry in ranked[:limit]
    ]
    return [always_returned, *matches]