# Which letter groups should stay together?

The program first read `working` and `doyou` as complete units. It had also seen
`work`, `ing`, `do` and `you` on their own. Which units should it divide? Put
the origin at the end of a unit. In one Tatoeba training collection, for every
100 copies of `ing` as a whole unit, there were 684 at the end of other longer
units. For `you` there was less than one. In 337 held-out occurrences of
`working`, none needed the proposed cut. All 2,178 occurrences of `doyou` did.

[Similarity from Symbols](../../symbols.md) lets us compare **Mass** twice. At
the larger scale, the system has already read `ing` as a complete unit in some
places. At the smaller scale, the same letters can sit at one edge inside many
longer Collections. We tested whether that second observation helps correct the
first. The ratios and decision rules here are experimental choices. None require
a list of English endings.

## What led us to try it?

This is a **post hoc** investigation of the [original test](README.md). The
exchange rule and the simpler requirement of previously observed adjacency
usually made the same decision.

| What the two rules did               | Exchange cuts | Correct | Adjacency cuts | Correct |
| ------------------------------------ | ------------: | ------: | -------------: | ------: |
| Same division                        |        23,400 |  15,789 |         23,400 |  15,789 |
| Only one proposed a division         |         3,774 |   1,777 |         11,166 |   3,965 |
| Different divisions of the same unit |            43 |      43 |             43 |       0 |

Among all exchange cuts in units ending in `ing`, only 40 of 1,644 were real
boundaries. With adjacency, 72 of 3,301 were. Undo every division of any unit
with those last three letters and whole-word F1 changes as follows.

| Original Tatoeba rows | Exchanges | Adjacency | Exchanges skipping `ing` | Adjacency skipping `ing` |
| --------------------- | --------: | --------: | -----------------------: | -----------------------: |
| Development           |   78.3712 |   78.2565 |                  78.5041 |                  78.5167 |
| Test                  |   78.3360 |   78.1986 |                  78.4710 |                  78.4665 |

The small advantage of exchange evidence almost disappears. Some direct
disagreements still favor exchanges. We wanted to know whether the system could
catch the broader error using only the letter groups it had found.

## A comparison fixed before two more panels

We tried several choices on the original development rows. Then we
[fixed the comparison](edge_plan.md), set aside two sets of linked components
from **earlier training data** and relearned everything from the remaining
1,054,972 Tatoeba utterances. These two panels use the same training evidence.
They share no components with that training or each other. Both contributors and
phrases can recur.

Begin with the [inferred divisions](../wordspaces/stream.md) of unspaced
letters. For any proposed cut `AB` → `A B`, count appearances of `A` and `B` as
complete inferred units. Each must occur at least three times as often as `AB`.
A one-letter part also needs to occur as a whole training row. Try three
existing ways of picking at most one cut per unit.

- **Frequency** keeps the division with the most observations of its rarer
  piece.
- **Adjacency** requires three observations of `A` immediately before `B`.
- **Exchange** uses the divisions witnessed in
  [exchanges of larger Collections](methods.md).

Now decide whether to keep the chosen division. The rule using **both edges**
adds two counts, how often `A` starts a longer inferred unit and how often `B`
ends one. Omit every occurrence of `AB` itself from those counts. Keep the cut
if this sum is at most three times the sum of the two whole counts. No true word
boundaries enter this decision.

| Proposed cut | Whole count sum | Inside other units | Both edges | Correct gaps / trials in panel B |
| ------------ | --------------: | -----------------: | ---------- | -------------------------------: |
| `do you`     |         200,722 |             92,451 | Keep       |                    2,178 / 2,178 |
| `work ing`   |          38,279 |            194,569 | Decline    |                          0 / 337 |
| `be ing`     |          89,784 |            266,600 | Keep       |                          0 / 633 |

The large whole count for `be` can hide the evidence against `ing`. The rule
also makes one decision per spelling. It cannot distinguish `apart` from
`a part` by context.

### Results on the new panels

Whole-word F1 counts a word only when both ends match and no extra gap occurs
inside. It is twice the number of matches divided by all proposed plus all
reference words, pooled over rows, shown here as a percentage. We score the
original tokenization after retaining just ASCII letters. A correct new gap
alone may leave a word wrong at the other end.

| Proposals    | Initial |    All | Skip `ing` | Whole sum | Opposite | Pooled | Both edges |
| ------------ | ------: | -----: | ---------: | --------: | -------: | -----: | ---------: |
| A, frequency |  76.510 | 76.178 |     76.793 |    76.441 |   76.465 | 77.474 | **77.755** |
| A, adjacency |  76.510 | 77.367 |     77.620 |    77.421 |   77.396 | 77.707 |     77.709 |
| A, exchange  |  76.510 | 77.443 |     77.659 |    77.229 |   77.385 | 77.637 |     77.618 |
| B, frequency |  76.521 | 76.145 |     76.763 |    76.420 |   76.427 | 77.477 | **77.781** |
| B, adjacency |  76.521 | 77.353 |     77.613 |    77.410 |   77.372 | 77.695 |     77.711 |
| B, exchange  |  76.521 | 77.415 |     77.639 |    77.213 |   77.354 | 77.624 |     77.626 |

**All** accepts every proposal. The **whole sum** control keeps the same number
of distinct divisions as the combined rule, preferring the most frequent pieces
by sum. **Opposite** looks for `A` at endings and `B` at beginnings. **Pooled**
averages the two orientations. The comparisons reuse the same proposed
positions.

Checking both edges helped the most permissive frequency rule, even when every
rule had to skip `ing` (77.868 against 76.763 on B). For exchanges, simply
skipping `ing` did slightly better than checking both edges on each panel. There
is no consistent additional benefit here from requiring evidence of an exchange.

| Frequency proposals with both edges | Changes | Correct gaps | Exact rows initially | Exact rows after |
| ----------------------------------- | ------: | -----------: | -------------------: | ---------------: |
| A, 129,068 rows                     |  17,234 |       11,941 |               39,649 |           43,032 |
| B, 129,099 rows                     |  16,966 |       11,869 |               39,732 |           43,178 |

## Does the right piece carry the result?

**Exploratory.** Keeping the same number of distinct divisions still allowed the
whole sum control to add 37,031 spaces on B, more than twice as many as the
combined rule. We compared training rankings at the same number of **actual
changes**, using the frequency proposals above. The combined rule sets the count
for each panel. At a tie use the expected score under uniform selection. This
diagnostic uses the panel's input distribution. The next section removes that
dependence.

For **Right** divide the number of times `B` ends other longer units by its
whole count. Prefer smaller ratios. **Left** makes the corresponding comparison
for `A` as a beginning. We repeated the comparison with separate training on
[PG-19](../corpus/README.md), scoring only
[books without extensive overlapping passages](../corpus/overlap.md).

| How we choose among the same proposed cuts | Panel B correct / 16,966 | Panel B word F1 | PG-19 test correct / 55,060 | PG-19 word F1 |
| ------------------------------------------ | -----------------------: | --------------: | --------------------------: | ------------: |
| Uniform                                    |                 6,562.40 |          76.363 |                   14,458.92 |        77.820 |
| Whole sum                                  |                    9,549 |          77.131 |                   11,949.40 |        77.497 |
| Whole counts relative to `AB`              |                    8,369 |          76.901 |                      20,092 |        78.210 |
| Opposite                                   |                    4,608 |          75.695 |                   14,405.13 |        77.746 |
| Pooled                                     |                   11,253 |          77.579 |                   22,648.63 |        78.359 |
| Both edges                                 |                   11,869 |          77.781 |                      24,636 |        78.505 |
| Left                                       |                    5,890 |          76.067 |                       5,186 |        76.958 |
| `B` whole count alone                      |                 8,061.48 |          76.722 |                    3,024.75 |        76.757 |
| `B` whole count relative to `AB`           |                 7,195.25 |          76.569 |                      10,858 |        77.514 |
| `B` at beginnings                          |                 4,235.77 |          75.625 |                   20,230.58 |        78.133 |
| **Right**                                  |               **12,083** |      **77.860** |                  **44,074** |    **79.940** |

The right piece beat the left on both other panels too. Could this difference
come from the divider's left-to-right scan? Reverse all the letters within every
row before learning. The advantage changes sides.

| Training and evaluation direction | New spaces | Left F1 | Right F1 |
| --------------------------------- | ---------: | ------: | -------: |
| Tatoeba B forward                 |     16,966 |  76.067 |   77.860 |
| Tatoeba B reversed                |     17,073 |  77.779 |   76.065 |
| PG-19 test forward                |     55,060 |  76.958 |   79.940 |
| PG-19 test reversed               |     54,945 |  79.893 |   76.923 |

The useful position follows the **original English ending**. That weakens the
scan-order explanation. These comparisons cannot decide how much comes from
English word formation, the original tokenization or the divider's errors.

## A decision we can use on a new row

Set the cutoff using only training. Count how many divisions the combined rule
adds to its own training rows. Use the closest count achievable in order of
Right's ratios, keeping ties together. The cutoff now varies by corpus. Every
decision is fixed before the next row arrives.

After seeing Tatoeba and PG-19 we [fixed a further check](right_plan.md) on
WikiText-103. The original letter divider was developed partly on WikiText. We
already knew those results. These runs use its streaming version, whose first
alignment stops at 400 million letters. This changes the initial WikiText test
F1 a little from the [earlier 79.23%](../wordspaces/README.md).

| Source               | Initial |    All | Both edges |  Right | Correct gaps / added by Right | Exact rows initially → after |
| -------------------- | ------: | -----: | ---------: | -----: | ----------------------------: | ---------------------------: |
| Tatoeba A            |  76.510 | 76.178 |     77.755 | 77.876 |               12,217 / 16,959 |              39,649 → 43,429 |
| Tatoeba B            |  76.521 | 76.145 |     77.781 | 77.881 |               12,065 / 16,733 |              39,732 → 43,406 |
| PG-19 development    |  79.656 | 75.807 |     79.611 | 81.064 |               17,738 / 22,447 |                3,457 → 3,927 |
| PG-19 test           |  78.470 | 74.382 |     78.505 | 79.962 |               45,923 / 58,611 |              10,177 → 11,573 |
| WikiText development |  80.174 | 76.139 |     80.170 | 81.044 |                 1,994 / 3,085 |                      60 → 66 |
| WikiText test        |  79.276 | 74.677 |     79.139 | 80.091 |                 2,226 / 3,561 |                      88 → 88 |

Right improved word F1 over the initial divisions in **all 32 development and 59
test books**. Checking both edges improved 17 and 31. The initial cuts are
important. Accepting every candidate on PG-19 test cost over four points. In
WikiText, Right improved 57 of 60 development articles and 53 of 59 test
articles. The number of exactly divided test paragraphs stayed at 88 out of
2,074.

Some of the gains come from very frequent pieces. Disable every division ending
in the ten most common proposed right pieces by training occurrence count.
Tatoeba B falls to 77.006 and PG-19 test to 79.708. All 59 test books still
improve over the initial divisions.

The most useful check in this experiment was to count how often a proposed word
is also the **ending** of a larger unit. Seeing a form take different positions
lets us question an earlier decision about its extent. Whether this helps choose
what comes next is [a separate test](edge_next.md).

See [data, scoring and reproduction](edge_methods.md) for the counts, choices
and commands.
