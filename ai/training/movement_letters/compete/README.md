# Can the next word change the question?

[Hybrid's statement](https://tatoeba.org/en/sentences/show/2217666) reached the
writer as `shehasaheartofgold.` Its first divisions were

```text
s he has aheart of gold
```

The [earlier exchanges](../README.md) let us join `she`. The writer then
produced `has she aheart of gold ?` What could we learn by treating `has` as the
origin and looking again?

- After a known opening and `has` at Start, we saw `aheart` 14 times across
  three different openings. We saw `a` **1,718** times across **11** openings.
  At the next position we saw `heart` 25 times. Somewhere in the training rows,
  `a` and `heart` occurred as adjacent units six times.
- With those grounds to divide `aheart`, the [writer](../../questions/README.md)
  could now use **37** exchanges of the form `B has a … .` and
  `does B have a … ?` Here B can span several units. It had seen none before
  `aheart`.

```text
does she have a heart of gold ?
```

All these counts came from [the same training letters](../methods.md) without
spaces. Moving an opening helped us find a Mass. Then we used the Mass to choose
**which** change to make. An exact match here measures agreement with the
readers. `Has she a heart of gold?` can also make sense.

## Two ways to change the cuts

Following [Similarity from Symbols](../../../symbols.md), we tried aligning
Collections at different origins. Here A is a known opening, H a movable form,
and X a [shorter ending of H](../shorter/README.md). U is the next inferred
unit. The [plan](plan.md) gives the search limits, choices seen in development
and controls. The program tries these two operations in order.

1. **Move X to the right.** After an apparent AX, try joining X to U, possibly
   including one further unit. Require the result to occur more often than U as
   a unit and after at least two different A at Start. Return the new divisions
   to the writer. For
   [CK's `itsmellsliketom.`](https://tatoeba.org/en/sentences/show/2262207),
   `smells` occurred 373 times, after 11 different A at Start. We had only 15
   occurrences of `mells`. This replaced `is it mells like tom ?` with
   **`does it smell like tom ?`**
2. **Divide U relative to H.** Try this where we have accepted a shorter H, or
   found the full form in `A H U … .` or `H A U … ?` Take a previously witnessed
   division `V W` of U. Each part must appear separately at least as often as U.
   At the position after H in openings `A H …`, V must have more occurrences and
   more distinct A than U. W must occur at the second position after H
   somewhere. The witnesses at the two positions can be in different rows. Use
   the new divisions for writing. Where we inferred H from X, choose H again
   using V.

There is one restriction left implicit in the [plan](plan.md). The frozen
program counted adjacent V W only where U itself also occurred as a training
unit. [Restoring the missing pairs](replay.md) would add eight more changes
across the full test split. We keep the original implementation throughout.

## Does this help find whole words?

Compare with the hidden spaces on **199,484** nonempty test rows ending in a
period or question mark. Start with AX intact when recognized, even when the
writer had left it unexpanded. Otherwise start with the earlier Nested
divisions. The first study used more end marks and different starting divisions.
Word F1 counts a word only when its two edges are right with no intervening cut.
Exact rows require every word right. Additions and removals show correct changes
divided by all such changes.

| Procedure                                              |    Added cuts | Removed cuts | Exact rows gained / lost | Word F1 |
| ------------------------------------------------------ | ------------: | -----------: | -----------------------: | ------: |
| Before changes                                         |             — |            — |                        — |  81.168 |
| Move X, frequency alone                                |     153 / 156 |    158 / 161 |                   69 / 0 |  81.188 |
| Move X, positions alone                                |     268 / 407 |    297 / 436 |                 129 / 58 |  81.188 |
| Move X, both checks                                    |     149 / 152 |    154 / 157 |                   67 / 0 |  81.187 |
| Divide U, adjacent pieces with enough uses             | 2,871 / 7,488 |            — |            1,808 / 2,634 |  81.053 |
| Also require more occurrences after H                  | 2,634 / 3,689 |            — |              1,650 / 526 |  81.339 |
| Also require more different A                          | 2,399 / 3,134 |            — |              1,502 / 331 |  81.343 |
| Also check W at the next position                      | 2,242 / 2,889 |            — |              1,404 / 285 |  81.335 |
| Same check pooling all H                               | 2,758 / 4,709 |            — |            1,761 / 1,086 |  81.275 |
| Move X first, else divide U using both positions for H | 2,388 / 2,983 |    154 / 157 |              1,471 / 285 |  81.355 |

Our combined procedure improved complete rows from **81,973 to 83,159** and
recovered 4,041 additional word intervals. It left 196,501 rows untouched. The
counts favor looking after the **particular H** when dividing U. Checking W
avoided some mistakes at the cost of other correct divisions. For the 9,326
question openings `H A U`, the extra check gave 309 correct cuts of 335, gaining
208 complete rows and losing 14. Without it we gained 222 and lost 32. Moving X
benefited little from the two-opening requirement. Frequency alone worked at
least as well here.

## What changed in writing?

We obtained two new [blind readings](../../questions/guidelines.txt) for each of
960 statements from separate translation groups, deliberately seeking the cases
where the procedures differ. Twenty-four fresh agent sessions saw only their
assigned English statements and instructions. They shared a model and could make
similar errors. They agreed on **950** questions, declined eight together and
disagreed twice. The writer offered all 960, including all eight joint declines.

For each agreed question we require all letters and End exactly. The second
number in each cell also requires **every space**. We compare the previous
writer, adding just the extra space to the surviving tail **after** writing,
running both changes before writing, and using the previous writer with supplied
spaces. Only the last control sees actual input divisions.

| Where the procedure acts | Asked | Agreed | Previous | Add space after writing |  Revise first | Supplied spaces |
| ------------------------ | ----: | -----: | -------: | ----------------------: | ------------: | --------------: |
| Move X                   |   104 |    104 |    8 / 0 |                   8 / 0 |   **72 / 40** |         71 / 71 |
| Divide U after shorter H |   191 |    189 | 184 / 27 |                184 / 85 |  **184 / 85** |       186 / 186 |
| Divide U after full H    |   200 |    200 | 169 / 16 |                169 / 94 | **190 / 105** |       189 / 189 |
| Decline to move X        |   145 |    144 |  74 / 35 |                 74 / 35 |       74 / 35 |         94 / 94 |
| Decline to divide U      |   160 |    160 | 141 / 77 |                141 / 77 |      141 / 77 |       146 / 146 |
| Other unchanged openings |    80 |     80 |  75 / 44 |                 75 / 44 |       75 / 44 |         77 / 77 |
| All other inputs         |    80 |     73 |  43 / 16 |                 43 / 16 |       43 / 16 |         49 / 49 |

- **Move X.** We gained 67 letter matches and lost three. Of the gains, 65 moved
  `s` and 23 recovered `saw`. All three losses also produced `saw`. In
  [CM's statement](https://tatoeba.org/en/sentences/show/5740713)
  `It's a whole new ballgame.`, the writer changed `its aw` to `it saw` and
  asked `did it see hole new ball game ?` Across the 144 agreed cases rejected
  by frequency, taking positions alone got just 19 letter matches and ten
  complete word sequences. The frequency check gained 72 and lost 17 letter
  matches there.
- **Shorter H.** The entire gain could be achieved with one additional space
  after writing. This gained 85 complete questions and lost 27. In all 960
  requests choosing H again gave precisely the same proposals as sticking with
  the first H.
- **Full H.** Revising before writing gained 21 letter matches and lost none.
  All 21 changed `has` to `does … have` or `have` to `do … have` (15 and six
  respectively). Only 18 of the 21 added the right cut. In
  [CH's statement](https://tatoeba.org/en/sentences/show/7409615) `nobody`
  became `no body`, changing the apparent Meaning while getting the letters
  right. Requiring all spaces gained 105 and lost 16 against the previous
  writer, or gained 11 and lost none against adding a space afterwards.
- **Rejected splits.** Using adjacency and sufficient uses alone gave **149**
  letter matches instead of 141, ten gains and two losses. Four gains and both
  losses came from wrong cuts. With spaces it gave **16** instead of 77. A
  useful clue to how the letters move can be bad evidence for a word.

We also checked for [literal reuse](replay.md) after scoring. Excluding an input
or agreed answer found anywhere in a training row still left **6 → 69** letter
matches on 100 reassignments and **155 → 176** on 185 splits after full H. On
173 shorter forms we still got 168 letter matches either way and **25 → 74**
with spaces.

## How often could this matter?

Only **1,951 of 126,229** available statements underwent a revision. Restoring
each condition's share of the available statements, we estimate **70.97% →
71.15%** exact letters and **32.75% → 33.43%** with all spaces among agreed
requests. Adding a space after writing already gave **33.33%**. With supplied
spaces the previous writer got **77.31%** on either measure. These are rough
estimates. The last row alone represents 83,807 inputs with just 80 readings.
[Paired estimates](replay.md) of the gains are more precise since the methods
agree on almost all inputs.

The clearest effects came from moving X to the next unit and from improved
divisions after a particular full H. Choosing H again changed just **four** of
the 199,484 test rows. All four were in our
[earlier sample](../shorter/checks.md). Two changed wrong `has` to right `is`,
including the very [example used in development](plan.md). Only one of the two
also got all the spaces right. In the other two,
[CH](https://tatoeba.org/en/sentences/show/7390913) and
[CK](https://tatoeba.org/en/sentences/show/9159148) wrote `sits`. The writer
mistook that for an attached `s` followed by `its`. Reconsidering H did nothing
to rescue them. There is little independent evidence here for that last step.

[Replay, earlier panels and controls](replay.md) · [Plan](plan.md) ·
[Previous experiment](../shorter/README.md)

The linked Tatoeba examples are by the credited authors under
[CC BY 2.0 FR](https://creativecommons.org/licenses/by/2.0/fr/). We removed
case, internal punctuation and spaces for the experiments and show our own
proposed changes.
