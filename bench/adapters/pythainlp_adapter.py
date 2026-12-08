"""PyThaiNLP dictionary segmenters: `newmm` and `longest`.

`newmm` is a maximal-matching variant built for Thai's lack of spaces; `longest` is
plain longest-match. Both are dictionary-only, so they are the fair comparison for a
lexicon-based pack.
"""

from __future__ import annotations

from pythainlp.tokenize import word_tokenize

from .base import align


class ThaiNLPAdapter:
    def __init__(self, engine: str) -> None:
        self._engine = engine
        self.name = f"pythainlp-{engine}"

    def languages(self) -> tuple[str, ...]:
        return ("th",)

    def kind(self) -> str:
        return "dictionary"

    def licence(self) -> str:
        return "apache-2.0"

    def version(self) -> str:
        import pythainlp

        return getattr(pythainlp, "__version__", "0")

    def spans(self, text: str) -> list[tuple[int, int]] | None:
        return align(text, word_tokenize(text, engine=self._engine))
