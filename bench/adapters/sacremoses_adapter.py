"""Sacremoses: the Moses tokenizer, a rule-based Western-script tokenizer.

It is the reference implementation for the punctuation-splitting conventions that
machine-translation pipelines use, and the closest rule-based peer to the English
policy in the Nexaloid core.
"""

from __future__ import annotations

import sacremoses

from .base import align


class SacremosesAdapter:
    name = "sacremoses-moses"

    def languages(self) -> tuple[str, ...]:
        return ("en",)

    def kind(self) -> str:
        return "rule"

    def licence(self) -> str:
        return "lgpl-2.1"

    def version(self) -> str:
        return getattr(sacremoses, "__version__", "0")

    def spans(self, text: str) -> list[tuple[int, int]] | None:
        if not hasattr(self, "_tokenizer"):
            self._tokenizer = sacremoses.MosesTokenizer(lang="en")
        return align(text, self._tokenizer.tokenize(text))
