# NexaloidBench

A reproducible word-segmentation benchmark across tokenizer families: rule-based,
dictionary, statistical and neural, scored against frozen treebank gold with one
scorer.

The question this repository answers is narrow and honest: **on the same frozen gold,
with the same metric, how do the tokenizers we can actually run compare — in accuracy,
in failure mode, in speed, and in licence?**

## Results

Latest run: `test` split, sixteen languages, 37 rows. Full tables in
[`results/RESULTS.md`](results/RESULTS.md); raw data in `results/results.json`.

| language | best tokenizer | F1 | this engine |
|---|---|---|---|
| Chinese | `nexaloid` | **0.7931** | 0.7931 |
| Chinese (traditional) | `nexaloid` | **0.7930** | 0.7930 |
| Japanese | `mecab-unidic` | 0.9911 | 0.9471 (`nexaloid+pack`) |
| Thai | `nexaloid+pack` | **0.8480** | 0.8480 |
| English | `nexaloid` | **0.9782** | 0.9782 |
| Vietnamese | `nexaloid` | **0.7396** | 0.7396 |
| Korean | `nexaloid` | **0.9363** | 0.9363 |
| Arabic | `nexaloid` | **0.9574** | 0.9574 |
| German | `nexaloid` | **0.8759** | 0.8759 |
| Spanish | `nexaloid` | **0.9513** | 0.9513 |
| French | `nexaloid` | **0.8703** | 0.8703 |
| Russian | `nexaloid` | **0.8490** | 0.8490 |
| Hindi | `nexaloid` | **0.9957** | 0.9957 |
| Turkish | `nexaloid` | **0.8113** | 0.8113 |
| Hebrew | `nexaloid` | **0.8849** | 0.8849 |
| Greek | `nexaloid` | **0.9407** | 0.9407 |

Vietnamese is scored with the base dictionary only: UD words are multi-syllable while the
engine's `vi` profile splits at syllable boundaries (2,174 splits, 0 merges), so the row
measures the word-joining gap rather than a solved problem. A frequency lexicon built from
UD train lifted F1 to 0.800, still far below the 60 % error-reduction release gate; that
pack is not shipped.

Korean and Arabic are measured with the base dictionary only. Korean UD tokens are eojeol and the `ko` profile keeps them whole (48 merges, 406 splits); Arabic is space-delimited and the boundary profile contributes rules (658 merges, 0 splits). Indonesian was dropped from the run: the engine has no `id` profile, and a benchmark row for an unsupported tag would report a configuration error as a score.

German, Spanish, French and Russian also use the base dictionary only. Their errors are merge-heavy: German 919 merges and 340 splits, French 783 and 18, Russian 564 and 417, Spanish 366 and 7. Merges are places where the engine joined words the treebank keeps apart (compounds, contractions); splits are the opposite. A high F1 can hide either, which is why both columns stay next to it. Hindi is nearly solved by the rule layer (0 merges, 102 splits). Turkish is the opposite: 1,124 merges against 27 splits, because the engine joins suffix sequences the treebank keeps as separate words. Hebrew has 590 merges and no splits; Greek 380 and 23.

Traditional Chinese is the same UD test gold converted with OpenCC `s2t`; the conversion is one character to one character, so the word boundaries are inherited, not independently annotated. The 0.7930 measures the zh-Hant routing and dictionary on traditional script, not a second human annotation.

Two things must be read with the table:
- **Japanese is not a fair race.** MeCab + UniDic agrees with the UD treebank at 0.991
  because the treebank's word boundaries follow UniDic short-unit words. That is a
  shared convention, not a better analyser. Our 0.947 is measured against the same
  gold, so the comparison across tools is consistent, but the absolute number reflects
  that convention.
- **A number without its failure mode is half a number.** Every row records merges and
  splits: the same F1 can come from joining too much or cutting too much, and those are
  opposite engineering problems.

All 19 builtin profiles are accounted for in [`docs/coverage.md`](docs/coverage.md): 16 are
scored here on human gold, `km`/`lo`/`my` are scored in their own repositories against silver
references, and `und` is the routing fallback with a core test.

## What is measured

Boundary F1 over UTF-8 byte spans. Merges, splits, and characters per second are
recorded next to it. The metric, the gold convention and the threats to validity are in
[`docs/method.md`](docs/method.md); the adapter contract is in
[`docs/adapters.md`](docs/adapters.md).

## Gold

| language | source | test | dev |
|---|---|---|---|
| Chinese | UD_Chinese-GSD | 500 | 500 |
| Japanese | UD_Japanese-GSD | 543 | 507 |
| Thai | UD_Thai-PUD | 800 | 200 |
| English | UD_English-EWT | 2,077 | 2,001 |

Thai, Japanese and English are byte-identical to the gold their language repositories
publish, so a row here can be compared with a release gate there. Chinese is converted
from UD_Chinese-GSD by this repository. Every split is pinned by SHA-256 in
`data/gold/manifest.json`.

## Reproducing

```bash
pip install -r requirements.txt
python tools/fetch_gold.py --check     # gold unchanged?
python tools/run_benchmark.py          # every adapter, test split
python tools/render_results.py         # regenerate results/RESULTS.md
```

Useful flags:

```bash
python tools/run_benchmark.py --split dev
python tools/run_benchmark.py --languages zh --adapters nexaloid,jieba
python tools/run_benchmark.py --list
```

An adapter whose dependency is missing is reported as a skip, not a failure: "could not
install it" and "it scored badly" are different facts.

## Adapters

Rule: `whitespace`, `uax29` (Unicode), `sacremoses-moses` (Moses).
Dictionary: `jieba`, `nexaloid`, `nexaloid+pack`, `pythainlp-newmm`,
`pythainlp-longest`, `sudachi-a/b/c`.
Statistical: `pkuseg`, `thulac`, `mecab-unidic`.
Neural: `attacut`.

Adding one takes a file in `bench/adapters/` and one line in the registry; see
[`docs/adapters.md`](docs/adapters.md).

## Licence

Code: Apache-2.0 (see `LICENSE`). Gold: each treebank keeps its own licence, recorded
in `data/gold/manifest.json`. Adapter libraries keep theirs, recorded in every result
row.

---

[中文版](README.zh-CN.md)
