"""Frozen gold sets: CoNLL-U in, byte spans out.

The benchmark compares *boundaries*, not token strings, so every gold sentence is a
list of UTF-8 byte spans over the original `# text` line. That makes the metric
independent of how an adapter represents whitespace.

Multi-word tokens are handled at the surface layer: a UD range line (`1-2 don't`)
replaces the syntactic words it expands to, so `don't` is one span. This is the
convention a tokenizer emits; the syntactic split (`do` + `n't`) lives one layer
below and is not what this benchmark measures.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Sentence:
    text: str
    spans: list[tuple[int, int]]

    def to_json(self) -> dict:
        return {"text": self.text, "spans": [list(span) for span in self.spans]}


def parse_conllu(path: Path) -> list[Sentence]:
    """Read a CoNLL-U file into surface-span sentences.

    A sentence whose surface tokens cannot be located sequentially in its `# text`
    line is skipped rather than shifted: an offset that is off by one would silently
    invalidate every number downstream.
    """
    sentences: list[Sentence] = []
    text: str | None = None
    multi: dict[int, tuple[int, int, str]] = {}
    words: list[tuple[int, str]] = []

    def flush() -> None:
        nonlocal text, multi, words
        if text is None or not words:
            text, multi, words = None, {}, []
            return
        spans = _surface_spans(text, multi, words)
        if spans is not None:
            sentences.append(Sentence(text=text, spans=spans))
        text, multi, words = None, {}, []

    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.rstrip("\n")
        if line.startswith("# text ="):
            text = line[len("# text ="):]
            if text.startswith(" "):
                text = text[1:]
            continue
        if not line.strip():
            flush()
            continue
        if line.startswith("#"):
            continue
        columns = line.split("\t")
        if len(columns) < 2:
            continue
        identifier = columns[0]
        if "-" in identifier:
            start, end = identifier.split("-")
            multi[int(start)] = (int(start), int(end), columns[1])
        elif "." in identifier:
            continue
        else:
            words.append((int(identifier), columns[1]))
    flush()
    return sentences


def _surface_spans(
    text: str,
    multi: dict[int, tuple[int, int, str]],
    words: list[tuple[int, str]],
) -> list[tuple[int, int]] | None:
    spans: list[tuple[int, int]] = []
    cursor = 0
    index = 0
    while index < len(words):
        identifier, form = words[index]
        if identifier in multi:
            _, end, whole = multi[identifier]
            token = whole
            while index < len(words) and words[index][0] <= end:
                index += 1
        else:
            token = form
            index += 1
        found = text.find(token, cursor)
        if found < 0:
            return None
        start_byte = len(text[:found].encode("utf-8"))
        end_byte = len(text[: found + len(token)].encode("utf-8"))
        spans.append((start_byte, end_byte))
        cursor = found + len(token)
    return spans


def load(path: Path) -> list[Sentence]:
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        data = json.loads(line)
        rows.append(Sentence(text=data["text"], spans=[tuple(span) for span in data["spans"]]))
    return rows


def write(sentences: list[Sentence], path: Path) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        for sentence in sentences:
            handle.write(json.dumps(sentence.to_json(), ensure_ascii=False) + "\n")
    return sha256(path)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()