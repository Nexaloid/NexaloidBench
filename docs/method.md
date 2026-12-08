# Method

This document is the contract: what is measured, on what data, and what the number does
and does not mean. Everything below is implemented in `bench/` and reproducible with
`tools/`.

## 1. What is measured

**Boundary F1 over UTF-8 byte spans.** For each gold sentence, the gold has a set of
spans and the tokenizer produces a set of spans; precision and recall are set
intersections over those spans. This is the standard word-segmentation measure
(CoNLL-style), not a token-string comparison, so two tokenizers that disagree about
whitespace are still comparable.

Alongside F1 the harness records:

- **merges** — predicted tokens that contain more than one gold token (we joined what
  the annotator split);
- **splits** — gold tokens that contain more than one predicted token (we cut what the
  annotator kept);
- **throughput** — characters per second on the same sentences, single-threaded, after
  a warm-up.

Merges and splits matter because the same F1 can come from opposite failure modes. A
tokenizer that over-merges is fine for indexing and bad for grammar; one that
over-splits is the reverse.

## 2. What the gold is

Four frozen sets under `data/gold/`, each a list of `{"text", "spans"}` lines:

| language | source | test | dev |
|---|---|---|---|
| Chinese | UD_Chinese-GSD | 500 sentences | 500 |
| Japanese | UD_Japanese-GSD | 543 | 507 |
| Thai | UD_Thai-PUD | 800 | 200 |
| English | UD_English-EWT | 2,077 | 2,001 |

Three of them are byte-identical copies of the gold the language repositories publish,
so a benchmark number can be compared directly with that repository's release gate.
Chinese is converted here from UD_Chinese-GSD.

**Surface convention.** A UD multi-word-token range (`1-2 don't`) replaces the
syntactic words it expands to, so `don't` is one span. This is the layer a tokenizer
emits; the syntactic split (`do` + `n't`) is a different layer and is out of scope.

**Hashes.** `data/gold/manifest.json` pins the SHA-256 of every split.
`python tools/fetch_gold.py --check` fails when a file changes, because a changed gold
silently invalidates every number in `results/`.

## 3. How an adapter is scored

An adapter returns spans directly, or token strings that `bench.adapters.base.align`
maps back to spans. `align` refuses the sentence when:

- a token cannot be found after the previous one, or
- more than whitespace would have to be skipped, or
- text remains at the end.

A refused sentence is counted in `failed` and excluded from the score, and the row says
so. This is deliberate: a tokenizer that normalises or drops characters cannot be
scored on this gold without shifting offsets, and a shifted offset is how a benchmark
lies.

## 4. Throughput

Measured in-process over the same sentences as the quality score:

1. warm up on the first 5 sentences (model loading, cache fills),
2. time the whole split,
3. divide characters by seconds.

It is a comparison of `tokenize()` calls, not of library internals, and it is
single-threaded. Treat the numbers as an order of magnitude, not a benchmark.

## 5. Reproducing

```bash
python tools/fetch_gold.py --check     # gold is unchanged
python tools/run_benchmark.py          # all adapters, test split
python tools/render_results.py         # results/results.json -> results/RESULTS.md
```

Adapter versions are recorded in every row, and `requirements.txt` pins the libraries.
A row you cannot reproduce with those two facts is a bug in this repository.

## 6. Known threats to validity

1. **Annotation convention can look like quality.** MeCab + UniDic scores 0.991 on the
   Japanese gold, ~4.5 points above the next tool. A gap that size is a shared
   convention, not a better analyser: UD Japanese word boundaries follow UniDic
   short-unit words. The benchmark reports it and says so rather than ranking it first
   without comment.
2. **Treebank style is one style.** A tool tuned for web text may lose here and win in
   production. F1 on a treebank is necessary evidence, not sufficient evidence.
3. **Domain.** These gold sets are news/encyclopaedic prose. Medical, legal or
   conversational text is not covered.
4. **One gold per language.** A tool that overfits to one treebank's conventions will
   look better than it is. The language repositories keep their own frozen gold for the
   same reason.
