# Which occurrence made a difference?

In the
[2023 handball example](../../../../recurrence/interior/README.md#when-the-opening-occurs-again)
the writer supplied the right word even when an apparent clue was removed. Here
we ask whether changing one earlier occurrence can actually change what the
[Tie writer](../README.md) says, with the competing witnesses and their prior
votes all held fixed.

## Two development cases

The wording below is adapted from English Wikipedia contributors under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), with case
folding, tokenization, omitted passages and the indicated edits. Positions count
from zero.

At [Norwood High School](https://en.wikipedia.org/w/index.php?oldid=1346950458)
the prompt through `it is the` contains two instances of Ohio. The unaccounted
interval runs from positions 8 through 18.

```text
                    8         9 10   11    12  13   14    15        16 17  18
visible             norwood   , ohio which has been rated excellent by the ohio
donor      boardman township  , ohio
```

Align the two commas. One more position, the **first** Ohio, then agrees. Each
of two proposals has seven votes. This pair wins because both Masses line up at
a single displacement. The donor
[Boardman High School](https://en.wikipedia.org/w/index.php?oldid=1345531848)
proposes `only high school in the boardman`. Repeating the visible opening in
place of Boardman gives `only high school in the norwood`, exactly the author's
next six.

Replace the first Ohio at position 10 with a spelling absent from training. The
comma and Ohio still occur in both intervals, but their distances now differ.
The best alignment at the Boardman site falls from two matches to one. Both
original edge counts, zero on the left and one on the right, stay the same. A
[Holbrook](https://en.wikipedia.org/w/index.php?oldid=1339601429) site now
supplies `only high school under the jurisdiction`. The edit changes the fourth
position first. [Continuing the two branches](../live/README.md) also shows what
can happen after an initially correct reply.

The reverse outcome occurs at
[Aurantiporus](https://en.wikipedia.org/w/index.php?oldid=1271846897). Just
before the cut the author wrote `the generic`. An earlier agreement on
`the genus is` leads to
[Hapalopilus](https://en.wikipedia.org/w/index.php?oldid=1233862991) and
`name combines the ancient greek words`. Replace `genus` at position 43. The
best Hapalopilus count falls from three to two, leaving three at
[Hexagonia](https://en.wikipedia.org/w/index.php?oldid=1329288346). Here the
replacement **recovers** the original continuation
`name is derived from the latin`. An alignment can be real and misleading.

## Holding the evidence fixed

Change one position in J at a time, excluding the first five and using a fresh
symbol. The [plan](plan.md) explains why no earlier context choice, training
site, proposal or vote can change before comparing J. Four comparisons apply to
every site behind a leading proposal.

- M, how many Masses are shared with multiplicity.
- F and R, how many positions agree when the intervals share a left or right
  origin.
- S, the largest count at any one displacement.
- The last three again after reversing J′ during comparison.

A particularly informative change preserves M, F and R at **every site** and
reduces S at least once. Because the new symbol is absent, preserving M also
preserves exactly which words are shared, including their multiplicity. An
affected occurrence must have contributed at every best displacement at a site.
The strictest comparison also requires all the reversed scores to stay fixed.
Both examples above meet this last condition.

## Development counts

| Changes made one at a time                               |      Edits | Different replies | Openings affected | Different first positions |
| -------------------------------------------------------- | ---------: | ----------------: | ----------------: | ------------------------: |
| All editable positions                                   | 11,982,025 |           364,076 |           124,053 |                   289,342 |
| Original spelling absent in every leading donor interval |  6,157,584 |                 0 |                 0 |                         0 |
| M fixed throughout                                       |  7,977,808 |            46,906 |            24,297 |                    36,839 |
| M, F and R fixed and some S reduced                      |    210,707 |            29,878 |            16,726 |                    23,554 |
| Also all reversed counts fixed                           |    146,058 |            21,274 |            13,224 |                    16,736 |

The fourth row spans 68,456 openings. Among 191,253 such edits with six real
positions left the writer gained 23 exact sixes and lost 36 against the original
reference. Those gains and losses came from 13 and 20 distinct openings
respectively. Counting one uniformly chosen eligible edit per opening instead
gives expected gains of 8.17 and losses of 15.21. At the first eligible opening
per article the edit counts were six gains and eight losses. The 132,142
six-real edits in the strictest comparison gained 20 and lost 33. Restricting
that comparison to alphabetic spellings gave 15 gains and 13 losses. Neither
reversal nor either unpositioned control changed its reply in the strictest
comparison.

These are interventions on one decision procedure. The original reference does
not tell us how the author would have continued after the edit. Edited
positions, neighboring cuts and articles can repeat the same comparison. The
movement of a repeated spelling relative to other words demonstrably matters to
the decision. The small counts for exact continuation leave substantial
uncertainty about when it helps.

See the [counts](dev-measure.txt), [live check](dev-audit.txt) and
[reproduction details](reproduce.md). This command shows both development
examples with the winning positions before and after editing.

```bash
python3 -m ai.training.prose.opening.interior.sensitivity.explain dev 17426921:10 115311:43
```
