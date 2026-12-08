"""pkuseg: a Chinese segmenter with a trained CRF/structured-perceptron model.

Unlike jieba it has no hand-built dictionary at run time; the model is the vocabulary,
which makes it the statistical comparison for Chinese.
"""

from __future__ import annotations

from .base import align


class PkusegAdapter:
    name = "pkuseg"

    def languages(self) -> tuple[str, ...]:
        return ("zh-Hans",)

    def kind(self) -> str:
        return "statistical"

    def licence(self) -> str:
        return "mit"

    def version(self) -> str:
        import pkuseg

        return getattr(pkuseg, "__version__", "0")

    def spans(self, text: str) -> list[tuple[int, int]] | None:
        import pkuseg

        if not hasattr(self, "_segmenter"):
            # Default domain is a news-trained model; no post-processing, so the
            # comparison is the model's own segmentation.
            self._segmenter = pkuseg.pkuseg()
        return align(text, self._segmenter.cut(text))
