"""Boundary metrics over UTF-8 byte spans.

Everything is span-based: two tokenizers that disagree about whitespace still get the
same score, and a tokenizer that returns strings has to map them back to spans before
it can be scored (see `bench.adapters.base`).
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Score:
    true_positive: int = 0
    predicted: int = 0
    gold: int = 0
    merges: int = 0
    splits: int = 0
    sentences: int = 0
    failed: int = 0
    errors: list[str] = field(default_factory=list)

    @property
    def precision(self) -> float:
        return self.true_positive / self.predicted if self.predicted else 0.0

    @property
    def recall(self) -> float:
        return self.true_positive / self.gold if self.gold else 0.0

    @property
    def f1(self) -> float:
        precision, recall = self.precision, self.recall
        return 2 * precision * recall / (precision + recall) if precision + recall else 0.0

    def as_dict(self) -> dict:
        return {
            "sentences": self.sentences,
            "failed": self.failed,
            "gold_tokens": self.gold,
            "predicted_tokens": self.predicted,
            "true_positive": self.true_positive,
            "precision": round(self.precision, 4),
            "recall": round(self.recall, 4),
            "f1": round(self.f1, 4),
            "merges": self.merges,
            "splits": self.splits,
            "errors": self.errors[:5],
        }


def score(gold: list[tuple[int, int]], predicted: list[tuple[int, int]]) -> tuple[int, int, int, int, int]:
    """Return (true positives, predicted, gold, merges, splits) for one sentence."""
    gold_set = set(gold)
    predicted_set = set(predicted)
    true_positive = len(gold_set & predicted_set)
    merges = sum(
        1
        for start, end in predicted_set
        if sum(1 for gs, ge in gold_set if gs < end and start < ge) > 1
    )
    splits = sum(
        1
        for gs, ge in gold_set
        if sum(1 for start, end in predicted_set if gs < end and start < ge) > 1
    )
    return true_positive, len(predicted_set), len(gold_set), merges, splits