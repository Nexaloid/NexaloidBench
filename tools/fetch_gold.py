#!/usr/bin/env python3
"""Build the frozen gold sets this benchmark scores against.

Three of the four languages reuse the exact gold their language repository publishes,
so a number here can be compared with the release gate's number. Chinese has no such
repository yet, so it is converted from UD_Chinese-GSD and frozen here.

    python tools/fetch_gold.py            # fetch/convert and rewrite the manifest
    python tools/fetch_gold.py --check    # verify hashes only

Every split is written as `{"text", "spans"}` lines with UTF-8 byte spans, and the
manifest records the source, the licence, the sentence count and the SHA-256.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from bench import gold  # noqa: E402

WORKSPACE = Path(os.environ.get("NEXALOID_WORKSPACE") or ROOT.parent)
GOLD_DIR = ROOT / "data" / "gold"
MANIFEST = GOLD_DIR / "manifest.json"
PROXY = os.environ.get("NEXALOID_PROXY")

UD_ZH = ("UD_Chinese-GSD", "zh_gsd", {"dev": "dev", "test": "test"})
REUSED = {
    "th": (WORKSPACE / "NexaloidThai" / "data" / "languages" / "th" / "gold", "UD_Thai-PUD", "CC-BY-SA-3.0"),
    "ja": (WORKSPACE / "NexaloidJapanese" / "data" / "languages" / "ja" / "gold", "UD_Japanese-GSD", "CC-BY-SA-4.0"),
    "en": (WORKSPACE / "Nexaloid" / "data" / "testdata" / "lang_en" / "gold", "UD_English-EWT", "CC-BY-SA-4.0"),
}


def fetch(url: str, target: Path) -> None:
    if target.is_file() and target.stat().st_size > 0:
        return
    target.parent.mkdir(parents=True, exist_ok=True)
    if PROXY:
        os.environ["HTTP_PROXY"] = PROXY
        os.environ["HTTPS_PROXY"] = PROXY
    request = urllib.request.Request(url, headers={"User-Agent": "nexaloid-bench/1.0"})
    with urllib.request.urlopen(request, timeout=180) as response:
        target.write_bytes(response.read())


def build_chinese(raw: Path) -> dict:
    repo, prefix, splits = UD_ZH
    entries = {}
    for split in splits:
        name = f"{prefix}-ud-{split}.conllu"
        url = f"https://raw.githubusercontent.com/UniversalDependencies/{repo}/master/{name}"
        source = raw / name
        fetch(url, source)
        sentences = gold.parse_conllu(source)
        digest = gold.write(sentences, GOLD_DIR / "zh" / f"{split}.jsonl")
        entries[split] = {
            "sentences": len(sentences),
            "sha256": digest,
            "source_file": name,
        }
    return {
        "language": "zh-Hans",
        "dir": "zh",
        "source": repo,
        "url": f"https://github.com/UniversalDependencies/{repo}",
        "licence": "CC-BY-SA-4.0",
        "splits": entries,
    }


def build_vietnamese(raw: Path) -> dict:
    repo, prefix = "UD_Vietnamese-VTB", "vi_vtb"
    entries = {}
    for split in ("dev", "test"):
        name = f"{prefix}-ud-{split}.conllu"
        url = f"https://raw.githubusercontent.com/UniversalDependencies/{repo}/master/{name}"
        source = raw / name
        fetch(url, source)
        sentences = gold.parse_conllu(source)
        digest = gold.write(sentences, GOLD_DIR / "vi" / f"{split}.jsonl")
        entries[split] = {
            "sentences": len(sentences),
            "sha256": digest,
            "source_file": name,
        }
    return {
        "language": "vi",
        "dir": "vi",
        "source": repo,
        "url": f"https://github.com/UniversalDependencies/{repo}",
        "licence": "CC-BY-SA-4.0",
        "splits": entries,
    }


def reuse(tag: str, directory: Path, source: str, licence: str) -> dict:
    entries = {}
    for split in ("dev", "test"):
        source_file = directory / f"{split}.jsonl"
        if not source_file.is_file():
            continue
        target = GOLD_DIR / tag / f"{split}.jsonl"
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.resolve() != source_file.resolve():
            shutil.copyfile(source_file, target)
        rows = gold.load(target)
        entries[split] = {"sentences": len(rows), "sha256": gold.sha256(target)}
    return {
        "language": tag,
        "dir": tag,
        "source": source,
        "licence": licence,
        "copied_from": str(directory.relative_to(WORKSPACE).as_posix()),
        "splits": entries,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--raw", type=Path, default=ROOT / "data" / "raw")
    parser.add_argument("--check", action="store_true", help="verify the recorded hashes")
    args = parser.parse_args(argv)

    if args.check:
        if not MANIFEST.is_file():
            print("FAIL: no manifest; run without --check", file=sys.stderr)
            return 1
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        failed = 0
        for entry in manifest["languages"]:
            tag = entry.get("dir", entry["language"])
            for split, record in entry["splits"].items():
                path = GOLD_DIR / tag / f"{split}.jsonl"
                actual = gold.sha256(path) if path.is_file() else "missing"
                if actual != record["sha256"]:
                    print(f"FAIL {tag}/{split}: {actual[:12]} != {record['sha256'][:12]}", file=sys.stderr)
                    failed += 1
        print("gold hashes " + ("PASS" if not failed else f"FAIL ({failed})"))
        return 1 if failed else 0

    languages = [build_chinese(args.raw), build_vietnamese(args.raw)]
    for tag, (directory, source, licence) in REUSED.items():
        languages.append(reuse(tag, directory, source, licence))

    manifest = {
        "schema": "nexaloid.bench.gold.v1",
        "note": (
            "Surface-token gold: a UD multi-word-token range replaces the words it expands to, "
            "so contractions stay one span. Spans are UTF-8 byte offsets over the original text."
        ),
        "languages": languages,
    }
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    for entry in languages:
        counts = ", ".join(f"{split} {record['sentences']}" for split, record in entry["splits"].items())
        print(f"{entry['language']:8} {counts}")
    return 0


if __name__ == "__main__":
    sys.exit(main())