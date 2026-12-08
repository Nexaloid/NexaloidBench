"""Unicode UAX #29 word boundaries, the standard rule-based baseline.

`uniseg` implements the algorithm from the Unicode standard: no dictionary, no model,
no language knowledge. It is what a tokenizer gets for free before any per-language
work, so it is the second floor to beat.

`word_boundaries` yields boundary *indices*, not segments; the segment between two
consecutive indices is one word.
"""

from __future__ import annotations

from uniseg import wordbreak


class UnisegAdapter:
    name = "uax29"

    def languages(self) -> tuple[str, ...]:
        return ("zh-Hans", "ja", "en", "th")

    def kind(self) -> str:
        return "rule"

    def licence(self) -> str:
        return "mit"

    def version(self) -> str:
        import uniseg

        return getattr(uniseg, "__version__", "0")

    def spans(self, text: str) -> list[tuple[int, int]]:
        boundaries = list(wordbreak.word_boundaries(text))
        spans: list[tuple[int, int]] = []
        for start, end in zip(boundaries, boundaries[1:]):
            if not text[start:end].strip():
                continue
            spans.append((len(text[:start].encode("utf-8")), len(text[:end].encode("utf-8"))))
        return spans