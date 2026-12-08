"""SudachiPy: Japanese dictionary segmentation with a cost model (Apache-2.0).

C mode is the long-unit mode; A/B are shorter. C is what a search index usually wants
and what the language repository uses as its external baseline.
"""

from __future__ import annotations

from sudachipy import dictionary, tokenizer as sudachi_tokenizer

from .base import align


class SudachiAdapter:
    def __init__(self, mode: str = "C") -> None:
        self._mode = mode
        self._tokenizer = dictionary.Dictionary(dict="core").create()
        self.name = f"sudachi-{mode.lower()}"

    def languages(self) -> tuple[str, ...]:
        return ("ja",)

    def kind(self) -> str:
        return "dictionary"

    def licence(self) -> str:
        return "apache-2.0"

    def version(self) -> str:
        import sudachipy

        return getattr(sudachipy, "__version__", "0")

    def spans(self, text: str) -> list[tuple[int, int]] | None:
        mode = {
            "A": sudachi_tokenizer.Tokenizer.SplitMode.A,
            "B": sudachi_tokenizer.Tokenizer.SplitMode.B,
            "C": sudachi_tokenizer.Tokenizer.SplitMode.C,
        }[self._mode]
        return align(text, [morpheme.surface() for morpheme in self._tokenizer.tokenize(text, mode)])
