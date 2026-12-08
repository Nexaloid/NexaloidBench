"""attacut: a neural Thai segmenter (bi-LSTM + CRF over character features).

It is the strongest open Thai segmenter we could run, which is why the Thai language
repository uses it as its external baseline.
"""

from __future__ import annotations

from .base import align


class AttacutAdapter:
    name = "attacut"

    def languages(self) -> tuple[str, ...]:
        return ("th",)

    def kind(self) -> str:
        return "neural"

    def licence(self) -> str:
        return "mit"

    def version(self) -> str:
        import attacut

        return getattr(attacut, "__version__", "0")

    def spans(self, text: str) -> list[tuple[int, int]] | None:
        import attacut

        return align(text, attacut.tokenize(text))
