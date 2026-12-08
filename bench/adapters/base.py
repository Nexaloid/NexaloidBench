"""Adapter contract.

An adapter is one tokenizer, wrapped so the harness can run it the same way as every
other. The contract is deliberately small and span-based:

- `languages()` — ISO/BCP-47 tags this adapter claims.
- `kind()` — which family it belongs to (`rule`, `dictionary`, `statistical`,
  `neural`), because "best F1" means nothing without the cost and the licence.
- `spans(text)` — the token boundaries over `text`, as UTF-8 byte offsets.

Adapters that return token strings must map them back to spans. If a tokenizer cannot
be aligned exactly (it normalises, drops or inserts characters), the adapter returns
`None` for that sentence and the harness counts it as a failure — silently shifting
offsets is how a benchmark lies.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol


class Adapter(Protocol):
    name: str

    def languages(self) -> tuple[str, ...]: ...

    def kind(self) -> str: ...

    def licence(self) -> str: ...

    def version(self) -> str: ...

    def spans(self, text: str) -> list[tuple[int, int]] | None: ...


@dataclass
class Info:
    """Static description recorded in every result row."""

    name: str
    languages: tuple[str, ...]
    kind: str
    licence: str
    version: str
    notes: str = ""
    requires: tuple[str, ...] = field(default_factory=tuple)


def align(text: str, tokens: list[str]) -> list[tuple[int, int]] | None:
    """Map token strings onto byte spans, or return None when they do not tile `text`.

    The tokens must appear in order and may only be separated by characters the
    tokenizer chose to drop (whitespace). Anything else means the adapter's output is
    not a segmentation of this text and must not be scored.
    """
    spans: list[tuple[int, int]] = []
    cursor = 0
    for token in tokens:
        # Whitespace is not a token for any tokenizer in this benchmark: the gold has
        # none, so emitting one would only depress precision.
        if not token.strip():
            continue
        found = text.find(token, cursor)
        if found < 0:
            return None
        # Only whitespace may be skipped between tokens.
        if text[cursor:found].strip():
            return None
        spans.append((len(text[:found].encode("utf-8")), len(text[: found + len(token)].encode("utf-8"))))
        cursor = found + len(token)
    if text[cursor:].strip():
        return None
    return spans