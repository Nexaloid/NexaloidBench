"""jieba: the de-facto Chinese dictionary segmenter (prefix dictionary + DAG + HMM).

Its default mode adds an HMM for words the dictionary does not know, which makes it a
hybrid: dictionary for known words, statistical for out-of-vocabulary runs.
"""

from __future__ import annotations

import logging

import jieba

from .base import align

jieba.setLogLevel(logging.ERROR)


class JiebaAdapter:
    name = "jieba"

    def languages(self) -> tuple[str, ...]:
        return ("zh-Hans",)

    def kind(self) -> str:
        return "dictionary"

    def licence(self) -> str:
        return "mit"

    def version(self) -> str:
        return jieba.__version__

    def spans(self, text: str) -> list[tuple[int, int]] | None:
        return align(text, list(jieba.cut(text)))
