"""Adapter registry.

Adapters are imported lazily. A tokenizer whose dependency is missing must not stop the
run — it must show up as a skip, because "we could not install it" and "it scored
badly" are different facts and a benchmark has to keep them apart.

Each spec is `(module, class, kwargs)`. `available()` imports every module to report
what this environment can actually run.
"""

from __future__ import annotations

import importlib
from typing import Any, Callable

SPECS: dict[str, tuple[str, str, dict[str, Any]]] = {
    "whitespace": ("whitespace", "WhitespaceAdapter", {}),
    "uax29": ("uniseg_uax29", "UnisegAdapter", {}),
    "jieba": ("jieba_adapter", "JiebaAdapter", {}),
    "pkuseg": ("pkuseg_adapter", "PkusegAdapter", {}),
    "thulac": ("thulac_adapter", "ThulacAdapter", {}),
    "pythainlp-newmm": ("pythainlp_adapter", "ThaiNLPAdapter", {"engine": "newmm"}),
    "pythainlp-longest": ("pythainlp_adapter", "ThaiNLPAdapter", {"engine": "longest"}),
    "attacut": ("attacut_adapter", "AttacutAdapter", {}),
    "sudachi-a": ("sudachi_adapter", "SudachiAdapter", {"mode": "A"}),
    "sudachi-b": ("sudachi_adapter", "SudachiAdapter", {"mode": "B"}),
    "sudachi-c": ("sudachi_adapter", "SudachiAdapter", {"mode": "C"}),
    "mecab-unidic": ("fugashi_adapter", "FugashiAdapter", {}),
    "sacremoses-moses": ("sacremoses_adapter", "SacremosesAdapter", {}),
}


def _load(name: str) -> Callable[[], object]:
    module_name, attribute, kwargs = SPECS[name]
    module = importlib.import_module(f"{__name__}.{module_name}")
    factory = getattr(module, attribute)
    return lambda: factory(**kwargs)


def build(name: str):
    if name not in SPECS:
        raise KeyError(f"unknown adapter {name!r}; known: {', '.join(sorted(SPECS))}")
    return _load(name)()


def available() -> list[str]:
    """Adapters whose dependency imports in this interpreter."""
    ready = []
    for name in sorted(SPECS):
        try:
            _load(name)
        except Exception:  # noqa: BLE001 - a missing dependency is a skip, not a crash
            continue
        ready.append(name)
    return ready


def unavailable() -> dict[str, str]:
    missing = {}
    for name in sorted(SPECS):
        try:
            _load(name)
        except Exception as exc:  # noqa: BLE001
            missing[name] = type(exc).__name__
    return missing