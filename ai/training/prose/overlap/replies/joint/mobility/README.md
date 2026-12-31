# What else can move when two origins stay fixed?

The [paper](../../../../../../symbols.md) compares sets of observed positions.
Two proposals can satisfy exactly the same requirements at the cut with
different sets of **other** possible positions. The
[earlier check](../README.md) only tested whether three Masses were observed
together at the requested offsets. This [follow-up](plan.md) uses all ten offset
choices already recorded for those same ordered triples.

## Change the origins while preserving order

Take X and Y from the visible opening and C as the proposed next Mass. In each
test X comes before Y, and Y before C. Keep the three Masses in one paragraph
and their outer span at most five.

| Hold still | Observe the positions of | Question                                                        |
| ---------- | ------------------------ | --------------------------------------------------------------- |
| X, Y       | C                        | Where else does this proposal occur after the same two origins? |
| X, C       | Y                        | Where else does the interior Mass occur between these ends?     |
| Y, C       | X                        | Where else does the earlier Mass occur before these two?        |

For example, with coordinates 0, 2 and 4, keeping X and Y still allows C at 3 or
5 as well. Keeping X and C still allows Y at 1 or 3 instead of 2. Keeping Y and
C still allows X at −1 or 1 instead of 0. Each alternative requires its own
joint witness. Every change is a different placement of the same Collection of
Masses. Reading it in the other direction uses exactly the same observations.

Only compare these possibilities on visible pairs for which **both** proposals
have an observation at the requested offsets. A difference in how many
opportunities exist can otherwise be mistaken for a difference in occupancy.
With ten pairs available, each of these tests has 20 other opportunities. The
shared subset may change that number. The issued answer and its rival always
face the same geometric possibilities within a test. The number of training
sites providing each possibility can differ.

## What would individual positions already explain?

First compare all five full signed position sets of each proposal. Two
candidates can agree about the five requested positions while having different
sets of other positions. In particular a very common Mass may occur almost
everywhere.

The strict comparison keeps only pairs of candidates whose **full signed sets
coincide at each visible origin**, including negative displacements. It also
requires identical yes or no for every requested triple. A distinction in other
joint positions now cannot be read directly from an individual pair. The
[occurrence check](frequency.md) distinguishes identical sets where every signed
position occurs from identical incomplete sets. It separately asks whether the
candidate with more observed positions is simply the more frequent word.

## Read the counts

Each row keeps the earlier samples and writer identities. `shared` in the sample
column requires at least one common requested triple. The `same` panel requires
identical occupancy of the ten requested triples, and `all` requires ten
positive answers. The `strict` panel is described above. `shared_equal` and
`all_equal` also require identical individual signed sets. `strict_tight`
requires the single uninterrupted triple to occur, `strict_lexical` retains
alphabetic proposals, origins and reference, and `strict_short` requires the
literal alignment to have width below five. `strict_sparse` keeps the earlier
one-per-article subset.

Within each row the column `correct` identifies which answer agrees with the
author. `all` retains the full panel. `n` counts openings and the next column
counts shared triples over those openings. Read the following columns in groups
for moving C, Y and X respectively.

- **Coverage** gives the number of other possible positions, then the number
  occupied for the issued proposal and for its rival.
- **More** counts openings where the first alternative has more occupied
  positions, where the counts tie and where the rival has more.
- **Fixed** counts the same outcomes for the number of shared triples with no
  alternative position observed. A span with no room to move contributes equally
  to both.
- **Sets** counts strict subset, equality, strict superset and incomparable sets
  for the issued proposal relative to the rival. The identity of the visible
  pair and the tested offsets are part of each set element. A tie in size can
  still involve different sets.

## Development findings

The most useful distinction appeared when **moving the earlier visible Mass X
while keeping Y and the proposed C together**. In the strict opening sample,
every individual position set was identical across the two answers. Every
requested triple also gave the same yes or no. Among the 6,665 such comparisons,
6,424 already had all ten requested triples in both candidates. At the original
offsets, none of these observations separated the proposals.

Look at the [full counts](results/dev.txt). In each strict group, the
percentages below consider only the cases where exactly one writer got the next
Mass right. `Issued` always prefers the listed answer. C, Y and X give credit to
the correct answer for having more other positions of that Mass, with half
credit on ties. `Gained` and `Lost` count actual changes in correct first
answers if a strict preference for the rival on X overrides the issued answer. A
tie keeps the issued answer for these last two columns.

| Writer           | Strict | One right | Issued |      C |      Y |      X | Gained | Lost |
| ---------------- | -----: | --------: | -----: | -----: | -----: | -----: | -----: | ---: |
| Return           |    872 |       374 | 63.64% | 55.21% | 57.89% | 54.01% |     49 |   65 |
| History          |  2,931 |     1,406 | 77.95% | 49.86% | 50.18% | 50.68% |    139 |  376 |
| Opening          |  6,665 |     2,362 | 54.78% | 55.80% | 56.86% | 60.69% |    460 |  283 |
| Selective whole  |  2,296 |     1,134 | 77.43% | 53.66% | 55.20% | 55.11% |     91 |  236 |
| Selective column |  1,141 |       482 | 85.68% | 48.86% | 45.64% | 49.59% |     26 |  130 |

For opening, 1,294 issued answers and 1,068 rivals were right. The other 4,303
comparisons had **neither** right. More X positions gave 61.90% credit when the
issued answer was correct and 59.22% when its rival was correct. Giving
[each direction](../directions.md) equal weight gives 60.56%. Keeping the issued
proposal on ties would have increased first-position matches from 1,294 to
1,471, or 19.41% to 22.07% of the entire strict opening sample. Choosing the
candidate with more triples that permit **no** other X position gave 44.48%
half-tie credit, gaining 112 and losing 284.

Several restrictions preserve the X observation in the opening sample.

| Further restriction         | One right | Issued | More X | Gained | Lost |
| --------------------------- | --------: | -----: | -----: | -----: | ---: |
| Ten shared triples          |     2,288 | 54.37% | 60.73% |    453 |  271 |
| Alphabetic                  |       397 | 50.88% | 64.86% |     95 |   43 |
| One per article             |       895 | 54.97% | 59.66% |    182 |  117 |
| Alignment shorter than five |       215 | 59.53% | 62.09% |     40 |   31 |

The restrictions overlap. The gain concerns next-position choices offered by
these writers. When one option uses a successful article recurrence, switching
it in favor of an answer that supports more other positions can be expensive.

### What could word frequency explain?

In the [frequency counts](results/dev-frequency.txt), 6,221 of the strict
opening comparisons had **all ten signed displacements** for every individual
origin in both candidates. Among the 444 where the identical sets were
incomplete, exactly one answer was correct only 110 times. The change on X
gained 21 and lost 19 in this smaller group. Most of the evidence concerns
frequently observed words.

Simply choosing the more frequent C would have been right 1,372 times in the
2,362 decisive comparisons, or 58.09%. When that choice and the strict
preference for more X positions disagreed, the latter was correct 228 times, the
more frequent C 131 times and neither 564 times. This includes 91 versus 65 when
the issued answer was more frequent and 137 versus 66 when the rival was more
frequent. More movement is clearly related to how often a word occurs. The two
choices sometimes favor different words even where only one answer agrees with
the author.

The number of opportunities for the **fixed pair** to occur also varies. The
[equal-opportunity follow-up](equal/README.md) asks whether these distinctions
remain when the two answers have the same number of available training sites at
each alternative displacement.

## Reproduce

After the [joint observations](../README.md) and both corresponding ledger
batches are ready, run these commands. No further training scan is needed.

```bash
p=ai/training/prose/overlap/replies/joint/mobility
sha256sum --quiet -c "$p/before.sha256"
sha256sum --quiet -c "$p/frequency.sha256"
python3 -m unittest ai.training.prose.overlap.replies.joint.mobility.test_mobility ai.training.prose.overlap.replies.joint.mobility.test_frequency
python3 -m ai.training.prose.overlap.replies.joint.mobility.report dev
python3 -m ai.training.prose.overlap.replies.joint.mobility.frequency dev
```

The [placement check](report.py) verifies every requested triple and both
required individual positions for each observation, including alternative
offsets. The [geometry tests](test_mobility.py) move one coordinate directly on
the number line and compare to the three possible projections. The
[frequency tests](test_frequency.py) vary the individual masks and word counts
independently of the triple observations.
