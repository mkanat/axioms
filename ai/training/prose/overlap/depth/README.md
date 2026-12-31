# Extending the same observation to four, five and six positions

The [third position](../collections/README.md) distinguished arrangements with
all pair observations present. Can we keep extending a Collection as an origin?
This [comparison](plan.md) repeats that operation in the
[paper](../../../../symbols.md) using all sets of four, five and six positions.
Each observation requires the specified Masses with their exact displacements at
**one training site**. Gaps can contain any Mass. All candidate choices were
fixed in the earlier study.

## The same 232,850 orders

Keep the ends of the author's new six fixed and compare interior orders that
satisfy every signed pair. There were 15,584 openings, one per article, with the
author and at least one other order still eligible. Give equal shares to orders
tied for the largest count. Tying all orders would give the author 10.70%
credit. Each row uses the same openings and candidates.

| Positions per observation | Contiguous only | Gaps only |        All | Contiguous first, then gaps | Smaller sets first |
| ------------------------: | --------------: | --------: | ---------: | --------------------------: | -----------------: |
|                         3 |          56.78% |    69.08% |     78.37% |                      77.80% |             78.37% |
|                         4 |          71.84% |    77.27% | **84.46%** |                      83.26% |             84.43% |
|                         5 |          48.76% |    44.33% |     62.03% |                      62.48% |             84.55% |
|                         6 |          10.66% |         — |     10.66% |                      10.66% |             84.55% |

**Smaller sets first** compares total triples, then total fours on ties, then
total fives on remaining ties, stopping at the stated size. Each new stage
changes only unresolved choices. The first four columns instead apply just the
indicated size. The six-position observation checks a selection effect. The
author's six is absent by construction, but 69 alternative orders occur whole. A
whole match in that comparison can only favor the alternative. There is no
six-position observation with a gap inside a span of five.

At four positions the three contiguous sets gave 71.84%. Including the twelve
noncontiguous sets raised credit on 4,120 openings and lowered it on 1,227.
Requiring **all fifteen sets** would reject most original orders. The author had
complete support at four positions in 317 cases, alone in 301. With five
positions, only 17 authors had complete support.

### Where smaller observations agree

Retain only alternatives with every three-position set observed. Also require
all twenty such observations for the author. Even after this restriction, 754
openings admitted a choice, with 2,665 qualifying orders. The neutral credit
here was 37.66%. Contiguous fours gave 70.20% and all fours 81.17%. This is a
direct gain from requiring four Masses observed together where every smaller
observation already agrees.

A different restriction holds every contiguous four-position observation
present. It left 899 openings. Neutral and contiguous credit both came to
45.83%. The remaining fours gave 76.89%. When all contiguous evidence through
five positions was present, only 88 cases remained. Neutral credit was 49.62%,
all fours gave 52.27% and all fives 49.43%. There were just 16 cases where every
four-position set, including the ones with gaps, was observed for multiple
orders including the author. The small final comparisons give little reason to
expect improvement from insisting on larger and larger observations.

## Exchange two real replies after the same visible ending

The earlier assignment test exchanges genuine continuations between different
articles. It retains only cases where every signed pair crossing either cut is
observed under both assignments. The choices below have different alphabetic
first answers, alphabetic shared endings and alphabetic Masses just before those
endings.

Use two, three, four or five visible Masses together with the first proposed
Mass. Count only positions within five steps. There are 10, 10, 5 and 1 such
opportunities at each opening. The corresponding contiguous control always has
one. Compare support pooled across both placements. Each entry is **original
wins / ties / exchange wins**.

| Shared ending | Trials |       3 positions |       4 positions |       5 positions |      6 positions |
| ------------: | -----: | ----------------: | ----------------: | ----------------: | ---------------: |
|             1 |  2,737 | 1,948 / 419 / 370 | 2,228 / 214 / 295 | 1,838 / 676 / 223 | 891 / 1,781 / 65 |
|             2 |  1,903 | 1,195 / 398 / 310 | 1,403 / 215 / 285 | 1,196 / 463 / 244 | 634 / 1,176 / 93 |
|             3 |    656 |   336 / 206 / 114 |   397 / 135 / 124 |   371 / 178 / 107 |   227 / 372 / 57 |
|             4 |    153 |      62 / 67 / 24 |      72 / 51 / 30 |      62 / 64 / 27 |     36 / 99 / 18 |

With three shared positions, the contiguous comparison must tie for observations
of size three and four. Even restricting to 264 exchanges with every contiguous
crossing four witnessed, the four-position comparison on just the first answer
Mass gave 166 / 56 / 42. Including all crossing sets of size four through five
steps gave 191 / 29 / 44 on those same exchanges. The latter comparison uses
more than the first answer Mass.

The gaps can be helpful where contiguous evidence cannot discriminate. The
number of available position sets, specificity and the proportion witnessed all
change with size. The apparent peak at four here is conditional on those
choices, the size of this corpus and the earlier selection. This experiment
supplies the competing texts and cannot measure open writing.

The [four-question control](equal.md) holds the number of tests constant. It
shows where the relative advantage of four and five positions changes as smaller
observations are exhausted.

## Reproduce

Use the [recorded candidates](../collections/README.md) and the one-site widths
from the [pair study](../pairs/README.md). The four run, audit and report
commands also accept `--pilot`.

```bash
sha256sum --quiet -c ai/training/prose/overlap/depth/before.sha256
python3 -m unittest ai.training.prose.overlap.depth.test_depth
python3 -m ai.training.prose.overlap.depth.run dev
sha256sum --quiet -c ai/training/prose/overlap/depth/results/dev.sha256
python3 -m ai.training.prose.overlap.depth.audit dev
python3 -m ai.training.prose.overlap.depth.audit dev --literal
python3 -m ai.training.prose.overlap.depth.report dev
```

The [scan](observe.cpp) took just over ten minutes on one CPU with peak resident
size below 700 MiB. It saved the first training position, or zero for absence,
for each of 22 sets per order and 74 per crossing placement. The files `orders`
and `cross` are little-endian four-byte records in
`tmp/symbols/prose/overlap/depth/dev/`. Sets increase by size and then
lexicographically by position. The [audit](audit.py) verified all 2,465,555
positive witnesses and their subobservations. It compared 599,728 contiguous
decisions with independent widths and every pilot question with an independent
search. See the [counts](results/dev.txt) and [digests](results/dev.sha256).
