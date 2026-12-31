# What moved when the distance changed?

Suppose we see `dog ran`, `dog quickly ran` and `cat ran`. Does that suggest
`cat quickly ran`? On [Tatoeba](../../corpus/tatoeba.md), transferring such
changes found **1,200** new expansions confirmed in test. Simply counting where
the inserted words fit on each side found **1,334**. Transferring changes
rescued 202 pairs and spoiled 336.

## Find the changes

Use the [paper's](../../../symbols.md) alignment of Collections. For each
ordered pair of distinct alphabetic Masses, align all occurrences at distances
1, 2 and 3. Retain the exact intervening Masses in order, with one exterior
neighbor on each side. Fold case and keep punctuation in place. Thus these
invented rows agree on the pair, the left exterior and the right exterior.

| Left | First | Interior     | Second | Right | Distance |
| ---- | ----- | ------------ | ------ | ----- | -------: |
| the  | dog   |              | ran    | .     |        1 |
| the  | dog   | quickly      | ran    | .     |        2 |
| the  | dog   | very quickly | ran    | .     |        3 |

A distance set alone cannot say which words account for the extra places.
Independent interior columns could splice parts of different insertions. We scan
actual windows. For each adjacent pair we save the count and the first row and
position per exterior on each side. Each expanded occurrence checks these
indexes before its identity is discarded. This suffices for **either** exterior
agreeing. Requiring both on the same witness would need a joint index.

Consider the 128 most frequent alphabetic interiors of each width across all
qualifying expanded windows. Of 1,050,142 adjacent pairs, 201,634 also have a
listed expansion. These account for 3,513,465 of 5,938,586 expanded windows with
listed interiors. In 2,055,404 an adjacent witness shares at least one immediate
exterior, including a boundary. These are coincidences in writing. They needn't
be edits of one sentence or even uses with the same Meaning.

## Use the change as evidence

Take all 669,435 adjacent pairs A B **never observed at either greater
distance** in training, even across punctuation. For each, try every listed X
containing neither endpoint that occurs in both A X D and C X B elsewhere. For
example, `cat quickly ate` and `dog quickly ran` would suffice to propose
`cat quickly ran`. Count each side's expanded windows N. Direct multiplies the
two counts and divides by the total expanded windows containing X as the
interior. This gives a comparison with separate evidence at the two endpoints.

Now use each change of distance as an origin. Among rows for A X D count those
where A D also occurs adjacent. Do likewise for C X B and C B. Call each count
J. The change rule multiplies direct by (J + 1)/(N + 1) on each side, allowing
one fallback success. Raw uses J/N, reverting to direct on all-zero ties.
Exterior counts only changes sharing an exterior. Placebo swaps the unshared
endpoint with its neighbor by frequency rank in the adjacency check only. Both
use the same fallback as change. Frequency takes the commonest X. These are
experimental voting rules. They compare matrices through specific shared
changes, without requiring equality of all other rows.

## One proposal per pair

5,126,300 options cover 542,621 pairs. Only 12,585 pairs have any one- or
two-word alphabetic expansion in test. Just **3,078** have an eligible one.
Count one confirmation per pair if the exact proposal occurs. A miss leaves open
whether someone could write it.

| Rule      | Confirmed | Gains / losses vs direct | Short seen once | Repeated | Two-word hits |
| --------- | --------: | -----------------------: | --------------: | -------: | ------------: |
| Direct    |     1,334 |                          |             751 |      583 |            98 |
| Change    |     1,200 |                202 / 336 |             651 |      549 |            82 |
| Exterior  |     1,073 |                230 / 491 |             568 |      505 |            76 |
| Placebo   |     1,105 |                165 / 394 |             617 |      488 |            75 |
| Raw       |     1,151 |                205 / 388 |             617 |      534 |            63 |
| Frequency |       445 |              186 / 1,075 |             277 |      168 |             0 |

On the 298,154 pairs with some choice supported by actual changes on both sides,
raw confirmed 964 and direct 1,147. Of 466,045 pairs offering multiple options,
3,050 had an eligible answer. Direct recovered 1,306 and change 1,172. Among
256,552 pairs offering both widths, 2,446 had eligible answers, only 317 with an
eligible two-word answer. Direct chose a confirmed eligible width 2,148 times
and change 2,117. The frequent single width makes this an easy comparison even
when the words are hard to predict.

## Which 10,000 pairs should we try first?

Rank by the winning score. Short ranks by adjacency count and uses direct to
choose the insertion.

| Ranking   | Any expansion | Eligible | Exact | Exact gains / losses vs direct |
| --------- | ------------: | -------: | ----: | -----------------------------: |
| Direct    |           934 |      440 |   201 |                                |
| Change    |           966 |      423 |   160 |                        48 / 89 |
| Exterior  |           870 |      354 |   121 |                       57 / 137 |
| Placebo   |           964 |      402 |   140 |                        36 / 97 |
| Raw       |           964 |      419 |   163 |                        55 / 93 |
| Frequency |           643 |      287 |    84 |                       62 / 179 |
| Short     |           716 |      147 |    56 |                       47 / 192 |

The slight advantage for finding **any** expansion nearly recurs with the
placebo. In an exploratory check we crossed the rankings and insertions. On
direct's pairs, changing the insertion rule from direct to change moved 201 hits
to 198. On change's pairs the same switch moved 157 to 160. Here most of the gap
came from choosing different pairs. All comparisons reuse Masses and windows
extensively. None tests whether a change preserves sense.

## How many sources support this result?

In a second exploratory check we joined the unchanged proposals to test owners
and groups for evaluation only. Of 2,973 named contributors, **444** wrote at
least one eligible answer. Within each, count each eligible pair once and
calculate the fraction with an exact hit. Giving each contributor equal weight,
direct recovered 41.8% and change 37.0%. Change led for 43 contributors, direct
for 99, with 302 ties. Giving equal weight to each of 3,104 test groups with
eligible answers, including unnamed contributors, gave 43.0% and 38.7%.

The leading contributor by row count (74,209 of 203,203) went the other way. On
that contributor's 448 eligible pairs, change got 199 and direct 191. Keeping
only other named contributors gave 2,540 eligible pairs, change 970 and direct
1,110 (142 gains and 282 losses). The same pair can occur for multiple
contributors. Authors and groups can share sentence patterns and training
evidence. These counts describe the breadth of the checks, without establishing
independent trials. The comparison concerns frequent short insertions in these
English utterances. Longer changes, rarer words, other kinds of writing and
larger training sets could behave differently.

## Reproduce

Use the prepared English text, test owners and test groups linked above. Prior
studies used the same test split for other questions. The [plan](plan.md)
records development exposure. [Hashes](before.sha256) cover the plan, discovery,
scoring, training input and proposals before test. The final two commands add
the exploratory checks. [Counts](counts.txt) include all controls. Python 3.14
took about a minute for discovery and primary scoring with peak RSS about 1.1
GiB and 172 MiB scratch.

```sh
python3 -m unittest ai.training.allpairs.displacement.test_displacement
python3 -m ai.training.allpairs.displacement.discover
sha256sum -c ai/training/allpairs/displacement/before.sha256
python3 -m ai.training.allpairs.displacement.score
python3 -m ai.training.allpairs.displacement.cross
python3 -m ai.training.allpairs.displacement.owners
```
