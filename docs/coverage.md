# Profile coverage

The engine has **19 builtin profiles** (`Nexaloid/core/src/lang/profile.zig`). This page records
where each one is measured and what kind of gold backs the number. A tag without a number is a
gap; a number without its gold kind hides one.

## Human gold, scored in this benchmark

`results/results.json`, `test` split, boundary F1. `ja` and `th` rows use the released language
pack (`nexaloid+pack`); the rest use the base dictionary.

| tag | gold | F1 |
|---|---|---:|
| zh-Hans | UD_Chinese-GSD | 0.7931 |
| zh-Hant | UD_Chinese-GSD converted with OpenCC s2t | 0.7930 |
| ja | UD_Japanese-GSD | 0.9471 |
| ko | UD_Korean-GSD | 0.9363 |
| th | UD_Thai-PUD | 0.8480 |
| en | UD_English-EWT | 0.9782 |
| de | UD_German-GSD | 0.8759 |
| fr | UD_French-GSD | 0.8703 |
| es | UD_Spanish-GSD | 0.9513 |
| vi | UD_Vietnamese-VTB | 0.7396 |
| tr | UD_Turkish-IMST | 0.8113 |
| ru | UD_Russian-GSD | 0.8490 |
| el | UD_Greek-GDT | 0.9407 |
| ar | UD_Arabic-PADT | 0.9574 |
| he | UD_Hebrew-HTB | 0.8849 |
| hi | UD_Hindi-HDTB | 0.9957 |

## Silver gold, measured in the language repositories

These three have no human treebank. The number is agreement with a published segmenter on a
frozen split; it is a pilot, not a human gold standard, and the language repositories say so.

| tag | repository | gold | F1 |
|---|---|---|---:|
| km | `NexaloidKhmer` | khmercut 0.2.0 labels (197 test) | 0.765 |
| lo | `NexaloidLao` | laonlp 1.3.0 labels (119 test) | 0.713 |
| my | `NexaloidMyanmar` | pyidaungsu 0.1.4 labels (54 test) | 0.936 |

## Fallback and fold fixtures

`und` is **not** a builtin profile; it is the fallback returned when no profile owns a script
(`profile.fallback`). The core test `profiles own their scripts` routes Cherokee to `und`, which
is a routing guarantee rather than a segmentation score.

`xx-plain` and `xx-turkic` are constructed inside the fold tests to check dotted/dotless `i`
handling; they are not builtin profiles and are not routed to.
