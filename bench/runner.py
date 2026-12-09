"""Run adapters over frozen gold and record what happened.

Every row records the adapter's identity (name, family, licence, version), the gold
split it was scored on, boundary P/R/F1, merge/split counts, and throughput. A run is
reproducible because the gold is committed with hashes and the adapter versions are in
the row.
"""

from __future__ import annotations

import time
from dataclasses import asdict, dataclass, field
from pathlib import Path

from . import adapters as registry
from .gold import Sentence, load
from .metrics import Score, score

GOLD_DIR = Path(__file__).resolve().parents[1] / "data" / "gold"

# Gold directories are named by the short tag; adapters declare BCP-47 tags.
ALIASES = {"zh": "zh-Hans", "th": "th", "ja": "ja", "en": "en", "vi": "vi"}


@dataclass
class Row:
    language: str
    split: str
    adapter: str
    kind: str
    licence: str
    version: str
    sentences: int
    failed: int
    gold_tokens: int
    predicted_tokens: int
    precision: float
    recall: float
    f1: float
    merges: int
    splits: int
    chars_per_second: float
    seconds: float
    notes: str = ""
    errors: list[str] = field(default_factory=list)

    def as_dict(self) -> dict:
        return asdict(self)


def _rows_for(language: str, names: list[str]):
    """Build adapters for one language; `nexaloid` expands into engine and engine+pack."""
    built = []
    for name in names:
        if name == "nexaloid":
            from .adapters.nexaloid import for_language

            built.extend(for_language(language))
            continue
        adapter = registry.build(name)
        if ALIASES.get(language, language) in adapter.languages():
            built.append(adapter)
    return built


def run(
    languages: list[str],
    split: str,
    names: list[str] | None = None,
    gold_dir: Path = GOLD_DIR,
    warmup: int = 5,
) -> list[Row]:
    names = names or ["nexaloid", *registry.available()]
    rows: list[Row] = []
    for language in languages:
        gold_path = gold_dir / language / f"{split}.jsonl"
        if not gold_path.is_file():
            continue
        sentences = load(gold_path)
        for adapter in _rows_for(language, names):
            rows.append(_score(adapter, language, split, sentences, warmup))
    return rows


def _score(adapter, language: str, split: str, sentences: list[Sentence], warmup: int) -> Row:
    totals = Score()
    errors: list[str] = []

    # Warm up outside the timing window: the first calls pay model loading and cache
    # fills, which is a startup cost, not a throughput number.
    for sentence in sentences[:warmup]:
        try:
            adapter.spans(sentence.text)
        except Exception:  # noqa: BLE001
            break

    started = time.perf_counter()
    chars = 0
    for sentence in sentences:
        chars += len(sentence.text)
        try:
            predicted = adapter.spans(sentence.text)
        except Exception as exc:  # noqa: BLE001
            totals.failed += 1
            if len(errors) < 5:
                errors.append(f"{type(exc).__name__}: {exc}")
            continue
        if predicted is None:
            totals.failed += 1
            if len(errors) < 5:
                errors.append("could not align tokens to the text")
            continue
        true_positive, predicted_count, gold_count, merges, splits = score(sentence.spans, predicted)
        totals.true_positive += true_positive
        totals.predicted += predicted_count
        totals.gold += gold_count
        totals.merges += merges
        totals.splits += splits
        totals.sentences += 1
    elapsed = time.perf_counter() - started

    close = getattr(adapter, "close", None)
    if callable(close):
        close()

    return Row(
        language=language,
        split=split,
        adapter=getattr(adapter, "name", type(adapter).__name__),
        kind=adapter.kind(),
        licence=adapter.licence(),
        version=str(adapter.version()),
        sentences=totals.sentences,
        failed=totals.failed,
        gold_tokens=totals.gold,
        predicted_tokens=totals.predicted,
        precision=round(totals.precision, 4),
        recall=round(totals.recall, 4),
        f1=round(totals.f1, 4),
        merges=totals.merges,
        splits=totals.splits,
        chars_per_second=round(chars / elapsed, 1) if elapsed > 0 else 0.0,
        seconds=round(elapsed, 3),
        errors=errors,
    )