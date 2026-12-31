# Keep the words and rearrange the positions

[Using a pair of words anywhere nearby](../README.md) often worked about as well
as requiring their exact signed positions. But the anywhere rule can accept
**any** one of many arrangements. We can give the same words the same number of
opportunities by keeping every visible slot fixed and asking how much support we
would expect under a rearrangement.

In the earlier example of `cross`, using `angry` as the origin supported 8/10
pairs of nearby positions in the angry exchange and 9/28 in the other use. The
difference is **+0.479**. Over all word orders in the two sets of visible slots,
the mean difference is **−0.042**. Which word goes where matters a great deal
for this example.

## What does the actual order add?

First score each assignment by adding the fractions of jointly supported pairs
in the two examples. Subtract the score of the opposite assignment. Call the
result the margin. For the one-partner questions, take that partner's score on
the listed usage minus its score on the other. A positive margin favors the
named answer.

Then compute the exact mean of that margin over **all permutations of the words
among their visible positions in each example**, without moving x or closing
gaps for punctuation. Ask whether the actual margin exceeds this mean. The last
three columns count spellings. Each is used once per row.

| Partners and texts              | Actual mean margin | Mean after rearrangement | Greater | Equal | Smaller |
| ------------------------------- | -----------------: | -----------------------: | ------: | ----: | ------: |
| Two supplied, usage examples    |            +0.0977 |                  +0.0250 | **250** |     7 |     125 |
| Two supplied, quotations        |            +0.0372 |                  +0.0091 | **289** |     9 |     185 |
| Two supplied, new mixed sources |            +0.1084 |                  +0.0245 |  **35** |     1 |      11 |
| One discovered, usage examples  |            +0.0774 |                  +0.0073 |  **80** |     0 |      40 |
| One discovered, quotations      |            +0.0481 |                  +0.0129 |  **48** |     0 |      33 |

A larger margin can reinforce an already correct answer, or make a reversal less
decisive. It need not produce a new correct answer. Compare the sign of the
actual margin to the **sign of the mean margin** across permutations. Each tie
receives half credit.

| Comparison                      | Actual order | Use the mean support | Actual better | Actual worse |
| ------------------------------- | -----------: | -------------------: | ------------: | -----------: |
| Two supplied, usage examples    |       67.54% |               65.05% |            56 |           49 |
| Two supplied, quotations        |       59.21% |               54.14% |            84 |           60 |
| Two supplied, new mixed sources |       71.28% |               69.15% |             7 |            6 |
| One discovered, usage examples  |       62.92% |               47.50% |            23 |            3 |
| One discovered, quotations      |       59.88% |               49.38% |            13 |            3 |

Requiring exact order helps most clearly here when asking **which usage one
previously discovered partner favors**. For two positive choices the words alone
already give considerable information. On the stricter subset of 147 usage
comparisons with no four-word overlap covering the head, actual order even
scores slightly lower, 61.22% versus 62.59%. The real order still adds more
support to the listed assignment on 85 spellings and less on 58, tying on four.
These are different tests.

With two partners supplied on the 382 usage comparisons, the advantage in margin
persists when we change only part of the order.

- Keep each word on its own side of x and rearrange within each side. The actual
  order has a larger margin in 238, a smaller margin in 135 and an equal one in
  nine.
- Keep each word at its absolute distance. When both corresponding positions are
  occupied, they can exchange signs. At least one such exchange changes the
  words in 359 comparisons. On these, the actual margin is greater in 216,
  smaller in 100 and equal in 43.

## How the mean is exact

Suppose a particular example supplies n visible alphabetic tokens. For each pair
of slots, examine all n(n−1) ordered assignments of two different token
occurrences to those slots. Count the assignments supported by a single book
observation at the proposed origin. Each of those ordered assignments occurs
equally often in all permutations. The mean of the resulting fractions over slot
pairs is the exact expected fraction of pairs supported.

For the restricted exchanges, count only assignments within the permitted
blocks. Two slots sharing a block require two distinct token occurrences. Slots
from different blocks allow the product of their respective numbers of choices.
The [counter](arrange.cpp) represents all fractions in units of 1/12! before
averaging over pairs. We checked against
[4,358 enumerated permutations](tables/audit.txt) on 24 actual queries up
through six visible positions. An independent reconstruction also required
agreement with every original decision before reporting the contrasts.

## Interpretation

These are exploratory tests on previously evaluated material. The
[additional plan](plan.md) specified a check on new spellings too. In the new
mixed-source panel each head is absent from all three previous sets of tested
heads. One example is unreferenced and one is an attributed quotation. Both have
different exclusive partners, lie under different senses of a single entry and
meet the same repetition checks. Candidate texts sharing six alphabetic words
with the old example inventory were withheld. The
[remaining 47 comparisons](tables/questions.txt) differ in source, sentence
length and potentially period. They are useful as a separate check. Their sample
is small.

[Full results](tables/results.txt) distinguish joint and single position
support. `any`, `side` and `distance` identify the permitted exchanges.
`possible` requires a rearrangement to be able to change the words of at least
one example and `both` requires this for each. `same_size` holds the number of
visible alphabetic slots equal in both examples. `same_band` requires the two
supplied partners' book counts to be in the same power-of-two band. The
`difference` rows score the actual margin minus the mean under permutation. This
column tests additional positional support after accounting for the particular
word inventories. It does not estimate how often a random permutation would
recover the answer.

See the [joint reproduction steps](../further.md) for source screening and the
separate [open continuation test](../augment/README.md).
