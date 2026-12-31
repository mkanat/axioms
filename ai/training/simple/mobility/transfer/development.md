# What we learned while designing the checks

The two development partitions have separate [calibration](results/calibrate/)
and [development](results/dev/) tables. Both informed the later work, so the
figures below describe how the procedure was developed. The
[table guide](tables.md) covers all controls, including both title cohorts and
both directions. Unless specified otherwise, these numbers refer to calibration
on Simple English in the same-title cohort.

## What happened under the first plan?

The [original questions](plan.md) concern open writing and the narrower problem
of assigning two offered words. We fixed the thresholds for those questions
before reading the training introductions. Training used the same 154,231
article pairs throughout.

### Open writing

For each nonempty opening, take all training sites with the longest matching
ending. Let them vote on how to continue. Call this Literal. A proposed exchange
preserves at least as many surrounding positions while substituting X for Y. The
main writer requires a strict majority for the next Mass and at least two donor
articles. All other openings keep Literal.

| Partition and target | Openings | Literal correct | First round | Through second | Through third |
| -------------------- | -------: | --------------: | ----------: | -------------: | ------------: |
| Calibration Simple   |  387,337 |         139,654 |     139,610 |        139,515 |       139,507 |
| Calibration ordinary |  560,179 |         183,322 |     183,281 |        183,158 |       183,144 |
| Development Simple   |   81,149 |          29,021 |      29,018 |         28,997 |        28,988 |
| Development ordinary |  116,821 |          38,080 |      38,076 |         38,054 |        38,044 |

The [calibration writer](results/calibrate/writer.tsv) nominated 26,200
exchanges through round three, accepted 2,922 and changed 1,680 next words. Of
these changes, 265 gained a correct next word and 412 lost one. The remaining
1,003 exchanged one error for another. Counting within each article gave a net
improvement on 226 and a net loss on 368. Observing either edition at the
literal ending helped compared with Simple alone, which got 138,111 next
positions right.

- The specific X gave 94 gains and 38 losses against accepting any alphabetic
  phrase of X's width at those same gaps. Both fell short of Literal. Removing
  the majority and page requirement widened the loss against Literal from 147 to
  2,714.
- The direct proposals already lost 44. The second round then gained 56 and lost
  151 relative to the first. The third gained 10 and lost 18 relative to the
  second. On the 334,643 cuts with six real tokens available, Literal recovered
  13,857 entire continuations and three rounds recovered 13,844.
- When the true following word had never occurred after the observed Y and R,
  accepting the change yielded 53 gains and 16 losses. **The hidden answer
  determines membership in this group.** The test available to the writer is
  whether its proposed word is new in that position. That group had the same 53
  gains and 116 losses.

### Assigning two words

Each question supplied two different Y phrases and two words in the same band of
training frequency. None of the four possible placements had appeared at the
required signed distance in either training edition. A position at X can then
supply missing evidence. Credit is one for a correct assignment, half for a tie
and zero for a wrong assignment.

| Partition and target at +1 | Questions |  First | Second |  Third | Reversed | Y nearby |
| -------------------------- | --------: | -----: | -----: | -----: | -------: | -------: |
| Calibration Simple         |     3,178 | 57.54% | 59.31% | 59.39% |   49.29% |   59.66% |
| Calibration ordinary       |     5,335 | 57.99% | 59.82% | 59.94% |   49.23% |   59.63% |
| Development Simple         |       687 | 57.86% | 61.06% | 61.21% |   48.76% |   58.81% |
| Development ordinary       |     1,072 | 57.46% | 58.35% | 58.49% |   48.83% |   59.79% |

At +1 the third round gave 973 wins, 1,829 ties and 376 losses. Of 2,063
original ties, [three rounds](results/calibrate/transitions.tsv) converted 277
to wins and 138 to losses. Other questions also changed, including 105 original
wins that became ties. The total margin over round two was just five half
credits. Accuracy dropped to 57.01% at +2 and 54.78% at +3 on different
questions. Measuring at -1 on the **same** +1 questions gave the reversed
control above.

[The position controls](results/calibrate/positions.tsv) complicate the
interpretation. Inspecting nearby placements of Y itself worked about as well as
transferring +1 from X. Admitting direct partners with only two witnesses gave
922 wins and 352 losses. Allowing discovery to step past an unmatched neighbor
gave 940 wins and 372 losses. The weaker publication threshold across all rounds
gave 1,044 wins and 374 losses. The evidence supported a position effect, with
several plausible routes to additional observations.

## What we asked after the pilot

### Can two origins supply different evidence?

We [gave Y priority](joint.md) on the same offered choices. If other positions
near Y tied, the signed position at X could decide. Of 1,700 such ties, X
through three rounds settled 513 correctly and 193 incorrectly, leaving 994
unresolved. Even among 870 questions with zero observed placements nearby at Y,
X gave 232 wins to 71 losses. The [combined result](results/calibrate/joint.tsv)
reached 64.69%, up from 59.66% using Y alone. Using the reversed position at X
gave 59.08%, displacement by one position 61.56% and rotated partners 59.99%.

Round one already yielded 64.07% in that order. Round two reached 64.71%.
Allowing discovery to step past a mismatch yielded 64.68%. Direct partners with
two witnesses reached 64.62%. After excluding every X donor whose corresponding
training introduction contained Y anywhere, the three-round result was 64.40%.
The [development comparison](results/dev/joint.tsv) on 687 Simple questions went
from 58.81% to 64.26%.

The margin held up when dropping repeated pages from questions and removing any
introductions with twelve-token training overlap. The +1 questions included 997
distinct Y and 3,299 articles. The eleven most repeated Y, including ties at
tenth place, appeared 760 times among 6,356 participating origins. They
accounted for 44 of the 640 net favorable appearances on Y ties. This
[participation count](results/calibrate/influence.tsv) counts each question on
both sides. It suggests that the most common origins alone do not explain the
effect. Templates and related subjects may still recur.

### Can we restrict open writing to better places?

[The refinements](refine.md) kept the initial questions intact. Among the
accepted exchanges, the balance was worst when the next word directly followed
Y, with 104 gains and 255 losses. With one unchanged position in between, the
balance was 107 to 107, and with two it was 54 to 50. Nominating proposals
afresh while requiring two unchanged positions gave seven more correct next
words overall than Literal. Using mutual strongest links across all positions
still lost 20 or 14 depending on the counting rule.

Restricting changes to **ties among observed continuations** was more useful.
This occurred with an eligible Y on 28,096 openings. A witness at X gave
[137 additional correct words](results/calibrate/refine.tsv) for the first round
and 103 for all three. Counting observations after Y itself gained 1,152.
Counting after a shorter literal ending gained 998. X supplied another 24
correct words on balance after the shorter ending, and lost one after Y.

### Can several earlier positions constrain a full response?

[Repeated construction](construct.md) makes a fresh decision after each
generated word. The first choice is the same literal tie for every method. Among
28,096 eligible openings, 25,147 had six actual following tokens.

| Method                                  | Right next | Consecutive correct non-End positions | Entire six right | New six |
| --------------------------------------- | ---------: | ------------------------------------: | ---------------: | ------: |
| Literal                                 |      2,877 |                                 5,274 |              163 |       0 |
| Repeat with literal order               |      2,877 |                                 5,059 |              121 |   9,062 |
| Repeat with counts after Y              |      4,029 |                                 6,467 |              107 |   5,649 |
| Also check four earlier origins         |      4,015 |                                 6,476 |              113 |   5,803 |
| Also allow partners through round three |      4,011 |                                 6,478 |              113 |   5,824 |

Counting positions immediately after Y accounts for essentially the entire
first-word improvement. A good first word could be followed by a topic change or
wrong attribution, as the [step-by-step traces](traces.md) illustrate. None of
the 5,824 new six-token continuations matched the authors in full. On a
[small blinded reading](panel/README.md) of 48 of them, 18 passed local form and
sense by majority, compared with 23 original literal suggestions, 47 authors'
continuations and one unrelated ending. No reading informed the writer or any
exchange.
