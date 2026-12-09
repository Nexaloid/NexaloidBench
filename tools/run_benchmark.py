#!/usr/bin/env python3
"""Run the benchmark and write `results/results.json`.

    python tools/run_benchmark.py                      # every adapter, test split
    python tools/run_benchmark.py --split dev
    python tools/run_benchmark.py --languages zh --adapters nexaloid,jieba
    python tools/run_benchmark.py --list               # what is registered

Adapters whose dependency is missing are reported and skipped, so a partial
environment still produces a valid run instead of an error.
"""

from __future__ import annotations

import argparse
import datetime
import json
import platform
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from bench import adapters as registry  # noqa: E402
from bench import runner  # noqa: E402


def environment() -> dict:
    return {
        "python": platform.python_version(),
        "platform": platform.platform(),
        "machine": platform.machine(),
        "generated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--languages", default="zh,ja,en,th")
    parser.add_argument("--split", default="test")
    parser.add_argument("--adapters", default="all", help="comma list, or 'all'")
    parser.add_argument("--out", type=Path, default=ROOT / "results" / "results.json")
    parser.add_argument("--list", action="store_true")
    args = parser.parse_args(argv)

    if args.list:
        for name in registry.available():
            print(name)
        return 0

    languages = [item.strip() for item in args.languages.split(",") if item.strip()]
    names = None if args.adapters == "all" else [item.strip() for item in args.adapters.split(",") if item.strip()]

    rows = []
    skipped: list[str] = []
    aliases = {"zh": "zh-Hans", "th": "th", "ja": "ja", "en": "en", "vi": "vi"}
    for language in languages:
        for name in (names or ["nexaloid", *registry.available()]):
            if name == "nexaloid":
                continue
            try:
                adapter = registry.build(name)
            except Exception as exc:  # noqa: BLE001
                skipped.append(f"{name}: {type(exc).__name__}")
                continue
            if aliases.get(language, language) not in adapter.languages():
                continue
            close = getattr(adapter, "close", None)
            if callable(close):
                close()

    try:
        rows = runner.run(languages, args.split, names)
    except Exception as exc:  # noqa: BLE001
        print(f"run failed: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1

    payload = {
        "schema": "nexaloid.bench.results.v1",
        "split": args.split,
        "environment": environment(),
        "skipped_adapters": skipped,
        "rows": [row.as_dict() for row in rows],
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

    rows.sort(key=lambda row: (row.language, -row.f1))
    for row in rows:
        print(
            f"{row.language:8} {row.adapter:20} {row.kind:12} F1 {row.f1:.4f} "
            f"P {row.precision:.4f} R {row.recall:.4f} merges {row.merges:5d} splits {row.splits:5d} "
            f"{row.chars_per_second:>12,.0f} chars/s"
        )
    if skipped:
        print("skipped: " + ", ".join(sorted(set(skipped))), file=sys.stderr)
    print(f"\nwrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())