"""MeCab through fugashi, with UniDic: the classic Japanese morphological analyser.

MeCab is a CRF-style lattice analyser over a dictionary; UniDic supplies the lexicon.
It is the historical reference every Japanese segmenter is compared against.
"""

from __future__ import annotations

from .base import align


class FugashiAdapter:
    name = "mecab-unidic"

    def languages(self) -> tuple[str, ...]:
        return ("ja",)

    def kind(self) -> str:
        return "statistical"

    def licence(self) -> str:
        return "unidic"

    def version(self) -> str:
        import fugashi

        return getattr(fugashi, "__version__", "0")

    def spans(self, text: str) -> list[tuple[int, int]] | None:
        import fugashi

        if not hasattr(self, "_tagger"):
            self._tagger = fugashi.Tagger()
        return align(text, [word.surface for word in self._tagger(text)])
