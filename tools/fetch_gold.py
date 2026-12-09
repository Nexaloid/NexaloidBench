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


UD_TREES = [
    ("UD_Chinese-GSD", "zh_gsd", "zh-Hans", "zh"),
    ("UD_Vietnamese-VTB", "vi_vtb", "vi", "vi"),
    ("UD_Korean-GSD", "ko_gsd", "ko", "ko"),
    ("UD_Arabic-PADT", "ar_padt", "ar", "ar"),
    ("UD_German-GSD", "de_gsd", "de", "de"),
    ("UD_Spanish-GSD", "es_gsd", "es", "es"),
    ("UD_French-GSD", "fr_gsd", "fr", "fr"),
    ("UD_Russian-GSD", "ru_gsd", "ru", "ru"),
    ("UD_Hindi-HDTB", "hi_hdtb", "hi", "hi"),
    ("UD_Turkish-IMST", "tr_imst", "tr", "tr"),
    ("UD_Hebrew-HTB", "he_htb", "he", "he"),
    ("UD_Greek-GDT", "el_gdt", "el", "el"),
]


def build_ud(raw: Path, repo: str, prefix: str, language: str, directory: str) -> dict:
    entries = {}
    for split in ("dev", "test"):
        name = f"{prefix}-ud-{split}.conllu"
        url = f"https://raw.githubusercontent.com/UniversalDependencies/{repo}/master/{name}"
        source = raw / name
        fetch(url, source)
        sentences = gold.parse_conllu(source)
        digest = gold.write(sentences, GOLD_DIR / directory / f"{split}.jsonl")
        entries[split] = {
            "sentences": len(sentences),
            "sha256": digest,
            "source_file": name,
        }
    return {
        "language": language,
        "dir": directory,
        "source": repo,
        "url": f"https://github.com/UniversalDependencies/{repo}",
        "licence": "CC-BY-SA-4.0",
        "splits": entries,
    }


def build_zh_hant(raw: Path) -> dict:
    """Convert the Chinese test gold to traditional script with OpenCC.

    The conversion is one character to one character, so the word spans are unchanged;
    the measurement therefore tests the zh-Hant routing and dictionary on the same
    boundaries, not an independently annotated traditional corpus.
    """
    target = GOLD_DIR / "zh-Hant" / "test.jsonl"
    source = GOLD_DIR / "zh" / "test.jsonl"
    converted = False
    try:
        from opencc import OpenCC  # noqa: PLC0415
    except ImportError:
        if not target.is_file():
            raise SystemExit("OpenCC is required to build the zh-Hant gold")
    else:
        cc = OpenCC("s2t")
        rows = []
        for line in source.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            row = json.loads(line)
            text = row["text"]
            traditional = cc.convert(text)
            if len(traditional) != len(text):
                continue
            old = text.encode("utf-8")
            spans = []
            for start, end in row["spans"]:
                start_char = len(old[:start].decode("utf-8"))
                end_char = len(old[:end].decode("utf-8"))
                spans.append(
                    [
                        len(traditional[:start_char].encode("utf-8")),
                        len(traditional[:end_char].encode("utf-8")),
                    ]
                )
            rows.append({"text": traditional, "spans": spans})
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("w", encoding="utf-8", newline="\n") as handle:
            for row in rows:
                handle.write(json.dumps(row, ensure_ascii=False) + "\n")
        converted = True
    rows = gold.load(target)
    return {
        "language": "zh-Hant",
        "dir": "zh-Hant",
        "source": "UD_Chinese-GSD (OpenCC s2t)",
        "url": "https://github.com/UniversalDependencies/UD_Chinese-GSD",
        "licence": "CC-BY-SA-4.0",
        "note": (
            "script-converted from the Chinese test gold; word boundaries are inherited, "
            "not independently annotated in traditional Chinese"
            + ("" if converted else "; regenerated with OpenCC installed")
        ),
        "splits": {"test": {"sentences": len(rows), "sha256": gold.sha256(target)}},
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

    languages = [build_ud(args.raw, *spec) for spec in UD_TREES]
    languages.append(build_zh_hant(args.raw))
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