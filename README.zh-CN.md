# NexaloidBench

一个可复现的分词基准测评仓库：把规则、词典、统计、神经四类分词器放在同一份冻结
树库 gold 上，用同一个打分器比较。

这个仓库只回答一个窄问题：**同一份 gold、同一个指标下，我们真能跑起来的分词器，
在准确率、错误形态、速度和许可上分别是什么样？**

## 结果

最近一次运行：`test` 划分、十六种语言、37 行。完整表格见
[`results/RESULTS.md`](results/RESULTS.md)，原始数据在 `results/results.json`。

| 语言 | 最好成绩 | F1 | 本引擎 |
|---|---|---|---|
| 中文 | `nexaloid` | **0.7931** | 0.7931 |
| 繁体中文 | `nexaloid` | **0.7930** | 0.7930 |
| 日文 | `mecab-unidic` | 0.9911 | 0.9471（`nexaloid+pack`） |
| 泰文 | `nexaloid+pack` | **0.8480** | 0.8480 |
| 英文 | `nexaloid` | **0.9782** | 0.9782 |
| 越南语 | `nexaloid` | **0.7396** | 0.7396 |
| 韩语 | `nexaloid` | **0.9363** | 0.9363 |
| 阿拉伯语 | `nexaloid` | **0.9574** | 0.9574 |
| 德语 | `nexaloid` | **0.8759** | 0.8759 |
| 西班牙语 | `nexaloid` | **0.9513** | 0.9513 |
| 法语 | `nexaloid` | **0.8703** | 0.8703 |
| 俄语 | `nexaloid` | **0.8490** | 0.8490 |
| 印地语 | `nexaloid` | **0.9957** | 0.9957 |
| 土耳其语 | `nexaloid` | **0.8113** | 0.8113 |
| 希伯来语 | `nexaloid` | **0.8849** | 0.8849 |
| 希腊语 | `nexaloid` | **0.9407** | 0.9407 |

越南语只用基础词典评分：UD 的词是多音节，而 `vi` 策略按音节切分（2,174 次 split、0 次 merge），所以这一行量的是“词合并”缺口，不是已解决的问题。用 UD train 构建的频次词表能把 F1 提到 0.800，仍远低于发布门要求的 60% 错误下降，因此该语言包没有发布。

韩语与阿拉伯语只用基础词典评分。韩语 UD 词是 eojeol，`ko` 策略整体保留（48 merges、406 splits）；阿拉伯语以空格分隔，边界策略贡献规则（658 merges、0 splits）。印尼语从运行中移除：引擎没有 `id` profile，给不支持的标签出一行会把配置错误当成分数。

德语、西班牙语、法语、俄语同样只用基础词典。错误以合并为主：德语 919 merges / 340 splits，法语 783 / 18，俄语 564 / 417，西班牙语 366 / 7。merge 是引擎把树库分开的词合在一起（复合词、缩合），split 相反；高 F1 可能掩盖任一种，所以两列始终与分数并列。印地语几乎被规则层解决（0 merges、102 splits）。土耳其语相反：1,124 merges、27 splits，引擎把树库分开的后缀序列合在一起。希伯来语 590 merges、0 splits；希腊语 380 / 23。

繁体中文是同一份 UD 测试金标经 OpenCC `s2t` 转换而来，逐字符一一对应，词边界是继承的，不是独立标注。0.7930 量的是 `zh-Hant` 路由与词典在繁体字面上的表现，不是第二份人工金标。

这张表有两件事必须一起读：

- **日文不是公平竞赛。** MeCab + UniDic 与 UD 树库的一致率 0.991，因为树库的词边界
  本来就采用 UniDic 短单位词。这是**标注约定相同**，不是分析器更强。我们的 0.947
  是同一份 gold 上测的，跨工具比较仍然一致，但绝对数字反映的是那套约定。
- **只给 F1 不给错误形态，等于只给一半。** 每行都记录 merges（我们合、金标分）和
  splits（我们分、金标合）——同样的 F1 可能来自过度合并，也可能来自过度切分，这是
  两个相反的工程问题。

全部 19 个内置 profile 的去向记录在 [`docs/coverage.md`](docs/coverage.md)：16 个在这里用人工金标评分，`km`/`lo`/`my` 在各自仓库用 silver 参考评分，`und` 是路由兜底并有核心测试。

## 测什么

基于 UTF-8 字节跨度的边界 F1，同时记录合并数、切分数和每秒字符数。指标定义、gold
约定和效度威胁写在 [`docs/method.md`](docs/method.md)，适配器契约写在
[`docs/adapters.md`](docs/adapters.md)。

## Gold

| 语言 | 来源 | test | dev |
|---|---|---|---|
| 中文 | UD_Chinese-GSD | 500 | 500 |
| 日文 | UD_Japanese-GSD | 543 | 507 |
| 泰文 | UD_Thai-PUD | 800 | 200 |
| 英文 | UD_English-EWT | 2,077 | 2,001 |

泰文、日文、英文与各自语言仓库发布的 gold **逐字节一致**，所以这里的数字可以和那边
的发布门禁直接对照。中文由本仓库从 UD_Chinese-GSD 转换。每个划分的 SHA-256 钉在
`data/gold/manifest.json`。

## 复现

```bash
pip install -r requirements.txt
python tools/fetch_gold.py --check     # 确认 gold 没变
python tools/run_benchmark.py          # 全部适配器，test 划分
python tools/render_results.py         # 重新生成 results/RESULTS.md
```

常用参数：

```bash
python tools/run_benchmark.py --split dev
python tools/run_benchmark.py --languages zh --adapters nexaloid,jieba
python tools/run_benchmark.py --list
```

依赖缺失的适配器记为 **skip**，不算失败：「装不上」和「跑分低」是两件不同的事实。

## 适配器

规则类：`whitespace`、`uax29`（Unicode）、`sacremoses-moses`（Moses）。
词典类：`jieba`、`nexaloid`、`nexaloid+pack`、`pythainlp-newmm`、
`pythainlp-longest`、`sudachi-a/b/c`。
统计类：`pkuseg`、`thulac`、`mecab-unidic`。
神经类：`attacut`。

新增一个适配器 = `bench/adapters/` 下一个文件 + 注册表一行，见
[`docs/adapters.md`](docs/adapters.md)。

## 许可

代码 Apache-2.0（见 `LICENSE`）。Gold 沿用各树库自己的许可，记录在
`data/gold/manifest.json`；适配器库的许可记录在每一行结果里。

---

[English version](README.md)
