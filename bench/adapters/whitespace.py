"""Whitespace baseline: every run of non-space characters is a token.

This is the floor every other tokenizer has to beat, and it is the *correct* answer
for a language that writes with spaces when the gold agrees with the spaces.
"""

from __future__ import annotations

import re

WHITESPACE = re.compile(r"\S+")


class WhitespaceAdapter:
    name = "whitespace"

    def languages(self) -> tuple[str, ...]:
        return ("zh-Hans", "ja", "en", "th")

    def kind(self) -> str:
        return "rule"

    def licence(self) -> str:
        return "public-domain"

    def version(self) -> str:
        return "1"

    def spans(self, text: str) -> list[tuple[int, int]]:
        return [
            (len(text[: match.start()].encode("utf-8")), len(text[: match.end()].encode("utf-8")))
            for match in WHITESPACE.finditer(text)
        ]
