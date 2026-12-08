"""THULAC: Tsinghua's Chinese lexical analyser (structured perceptron + dictionary)."""

from __future__ import annotations

from .base import align


class ThulacAdapter:
    name = "thulac"

    def languages(self) -> tuple[str, ...]:
        return ("zh-Hans",)

    def kind(self) -> str:
        return "statistical"

    def licence(self) -> str:
        return "thulac"

    def version(self) -> str:
        import thulac

        return getattr(thulac, "__version__", "0")

    def spans(self, text: str) -> list[tuple[int, int]] | None:
        import thulac

        if not hasattr(self, "_tagger"):
            self._tagger = thulac.thulac(seg_only=True, T2S=False)
        # THULAC returns [word, pos] pairs; with seg_only the pos is empty.
        pairs = self._tagger.cut(text, text=False)
        return align(text, [pair[0] if isinstance(pair, (list, tuple)) else str(pair) for pair in pairs])
