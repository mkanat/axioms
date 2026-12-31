# Does four still help with equal numbers of questions?

The [size comparison](README.md) changes two things at once. A larger Collection
makes each observation more specific, and can change the number of observations
available. This [control](balanced.md) asks exactly four questions at each size.
We use the same saved development evidence.

Fix two positions whose signed relationship was observed for every choice.
Number the four remaining positions 1, 2, 3 and 4 in order. Add either each one,
each triple, or four pairs that use all four positions equally often. There are
three ways to choose the four pairs. From all six possible pairs, omit 12 and 34
for A, 13 and 24 for B, or 14 and 23 for C. Every question keeps the two fixed
positions and the exact spacings of all tested Masses. The four-position
comparisons share many observations. None are independent replications.

## Same fixed ends, different interior

Require the first and last position in every question. This keeps span constant
at five steps. Every set of three, four or five positions in this control
therefore has at least one gap. Use the same candidate arrangements within each
row, dividing credit among tied winners.

| Orders retained                 | Openings | Neutral |  Three | Four A | Four B | Four C |   Five |
| ------------------------------- | -------: | ------: | -----: | -----: | -----: | -----: | -----: |
| All eligible orders             |   15,584 |  10.70% | 24.77% | 45.67% | 52.37% | 50.28% | 44.33% |
| All alphabetic                  |    5,475 |  10.78% | 26.70% | 45.83% | 52.74% | 51.12% | 41.43% |
| Every endpoint triple witnessed |    6,687 |  18.27% | 18.27% | 60.41% | 69.03% | 67.29% | 65.36% |
| Every endpoint four witnessed   |      168 |  41.39% | 41.39% | 41.39% | 41.39% | 41.39% | 70.88% |

The last two rows require the author and at least one alternative to meet all
the indicated observations. In the last row that means all **six** possible
four-position observations containing both fixed ends. Each four-position layout
exceeds the triples and fives on the full group, but the comparison changes with
the evidence already available. When every smaller question gives the same
positive answer, asking about a larger Collection can still recover information.

## Same last words, different proposed first Masses

Fix the position of the first proposed Mass and that of the closest visible Mass
that differs between the two openings. Each comparison uses four questions per
opening, so each assignment has eight chances to match. Give a point if the
original assignment has more witnesses and half a point for a tie. These are the
earlier lexical exchanges, with alphabetic shared endings, different alphabetic
preceding Masses and different alphabetic first answers.

| Shared ending | Exchanges |  Three | Four A | Four B | Four C |   Five |
| ------------: | --------: | -----: | -----: | -----: | -----: | -----: |
|             1 |     2,737 | 75.36% | 81.90% | 83.63% | 82.90% | 79.36% |
|             2 |     1,903 | 69.65% | 76.04% | 76.51% | 75.72% | 74.80% |
|             3 |       656 | 65.09% | 69.66% | 68.90% | 69.74% | 69.59% |
|             4 |       153 | 62.42% | 62.75% | 62.75% | 64.38% | 61.44% |

The three four-position layouts all exceed the triples. Their advantage over
five positions depends on the group. To see where the comparison changes, take
all exchanges, lift the lexical restriction and require four endpoint triples
observed at **both openings in both assignments**. On these trials the triples
must tie.

| Shared ending | Exchanges | Four A | Four B | Four C |   Five |
| ------------: | --------: | -----: | -----: | -----: | -----: |
|             1 |     1,219 | 67.92% | 67.60% | 66.94% | 70.14% |
|             2 |     1,355 | 63.03% | 61.48% | 61.70% | 65.50% |
|             3 |       848 | 57.43% | 56.60% | 57.78% | 58.43% |
|             4 |       273 | 50.92% | 52.01% | 51.10% | 51.65% |

With one through three shared positions the fives now exceed all balanced fours.
With four shared positions little is left to distinguish these choices. This is
a reason to test extensions where earlier questions supply no distinction. It
gives no general instruction to always prefer a particular size. These panels
overlap. In particular, their changes cannot be used as independent estimates of
gains in free writing.

## Reproduce

The [complete counts](results/dev-balanced.txt) include wins, ties, losses,
all-six-pairs and whole-six controls. The latter reproduced the original
whole-six decisions for the shared panels. This [readout](balanced.py) needs
only the earlier group and cell tables. It never reads training passages.

```bash
sha256sum --quiet -c ai/training/prose/overlap/depth/balanced.sha256
python3 -m unittest ai.training.prose.overlap.depth.test_balanced
python3 -m ai.training.prose.overlap.depth.balanced dev
```
