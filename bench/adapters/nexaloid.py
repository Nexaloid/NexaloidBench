"""Nexaloid: the engine this benchmark exists to measure.

The adapter loads the shared library from the sibling checkout (`../Nexaloid`) and,
when the language has a released pack, loads it too. A run without the pack is
recorded as a separate row: the pack is the whole point of the language repositories,
so the benchmark must show both.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

CORE = Path(os.environ.get("NEXALOID_CORE_DIR") or (Path(__file__).resolve().parents[3] / "Nexaloid"))
if str(CORE / "bindings" / "python" / "src") not in sys.path:
    sys.path.insert(0, str(CORE / "bindings" / "python" / "src"))

PACKS = {
    "th": Path(os.environ.get("NEXALOID_PACK_TH") or (CORE.parent / "NexaloidThai" / "releases" / "pack-th")),
    "ja": Path(os.environ.get("NEXALOID_PACK_JA") or (CORE.parent / "NexaloidJapanese" / "releases" / "pack-ja")),
}


class NexaloidAdapter:
    name = "nexaloid"

    def __init__(self, tag: str, pack: Path | None = None) -> None:
        from nexaloid import Tokenizer

        self._tag = tag
        self._pack = pack
        self._tokenizer = Tokenizer(language=tag, preserve_whitespace=True)
        if pack is not None and (pack / "pack.json").is_file():
            self._tokenizer.load_language_pack(pack)
        self.name = "nexaloid" if pack is None else "nexaloid+pack"

    def languages(self) -> tuple[str, ...]:
        return (self._tag,)

    def kind(self) -> str:
        # English is written with spaces, so the engine contributes rules rather than a
        # lexicon; the other three are dictionary-driven lattices.
        return "rule" if self._tag == "en" else "dictionary"

    def licence(self) -> str:
        return "apache-2.0"

    def version(self) -> str:
        from nexaloid import runtime_version

        return runtime_version()

    def spans(self, text: str) -> list[tuple[int, int]]:
        return [
            (token.start_byte, token.end_byte)
            for token in self._tokenizer.tokenize(text)
            if token.text.strip()
        ]

    def close(self) -> None:
        self._tokenizer.close()


def for_language(tag: str) -> list[NexaloidAdapter]:
    """Both rows: the engine alone, and the engine with the shipped pack."""
    rows = [NexaloidAdapter(tag)]
    pack = PACKS.get(tag)
    if pack is not None and (pack / "pack.json").is_file():
        rows.append(NexaloidAdapter(tag, pack))
    return rows
