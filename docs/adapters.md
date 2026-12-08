# Adapters

Every tokenizer is wrapped by one adapter in `bench/adapters/`, and every adapter
declares the same four things: the languages it claims, its family, its licence, and a
`spans(text)` method. A tokenizer that is not in this table is not in the benchmark.

## Families

| family | what it means | why it is a separate class |
|---|---|---|
| `rule` | Unicode rules, punctuation rules, no learned or listed vocabulary | the floor; it shows what comes for free |
| `dictionary` | a word list plus a matching strategy (maxmatch, DAG, lattice with costs) | what most production tokenizers actually are |
| `statistical` | a trained model (CRF, structured perceptron) over character features | the classical learned approach |
| `neural` | a neural network | the modern approach |

The family is recorded in every result row because "best F1" means nothing without the
cost: a neural model that is 0.5 points better but 50× slower and 300 MB heavier is a
different engineering decision.

## Registered adapters

| name | language | family | licence | notes |
|---|---|---|---|---|
| `whitespace` | all | rule | public-domain | floor: split on spaces |
| `uax29` | all | rule | MIT | Unicode UAX #29 word boundaries (`uniseg`) |
| `nexaloid` | zh/ja/th/en | dictionary / rule | Apache-2.0 | this engine, without a language pack |
| `nexaloid+pack` | th/ja | dictionary | Apache-2.0 | this engine with the released pack |
| `jieba` | zh | dictionary | MIT | prefix dictionary + DAG + HMM for OOV |
| `pkuseg` | zh | statistical | MIT | trained model, no hand dictionary |
| `thulac` | zh | statistical | THULAC | structured perceptron + dictionary |
| `pythainlp-newmm` | th | dictionary | Apache-2.0 | maximal matching |
| `pythainlp-longest` | th | dictionary | Apache-2.0 | longest matching |
| `attacut` | th | neural | MIT | bi-LSTM + CRF |
| `sudachi-a` / `-b` / `-c` | ja | dictionary | Apache-2.0 | three split modes |
| `mecab-unidic` | ja | statistical | UniDic | CRF lattice over UniDic |
| `sacremoses-moses` | en | rule | LGPL-2.1 | the Moses tokenizer |

## Adding one

1. Write `bench/adapters/<name>.py` with a class exposing `name`, `languages()`,
   `kind()`, `licence()`, `version()`, `spans(text)`.
2. Return `None` from `spans` when the tokenizer cannot be aligned exactly; do not
   shift offsets to make it fit.
3. Register the spec in `bench/adapters/__init__.py` (`module`, `class`, kwargs).
4. Add the dependency to `requirements.txt`, run the benchmark, commit the row.

Adapters are imported lazily, so a missing dependency shows up as a skip rather than
breaking the run.
