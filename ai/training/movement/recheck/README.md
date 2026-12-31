# Can we tell which way a word should move?

The [original experiment](../README.md) found a pattern in Mass by observing
Mobility. Nineteen of the 20 leading movers ended in `ly`. That ending helped
pick a word to move. Can the
[observed positions](../../../symbols.md#position-vs-mobility) of other words
also tell us **where to move it**?

Two checks on the surrounding words picked a successful direction **71 times in
124 sentences**. Choosing the neighbor that had exchanged places with more
distinct movers anywhere scored **72**. When we fixed the two words and the
direction of the move across different sentences, readers accepted **59 of 210**
edits that passed both checks. They accepted the same number among the 210 that
passed neither.

## First, remove a clue in the original reading order

The original selection and reading order used the same hash. The last 40 of 140
edits had 26 controls and no transfers. We have no evidence that the readers
used this clue. We shuffled the same edits twice with new hashes, showing only
sequential numbers and the two texts. Each packet of 35 went to a fresh AI
reader. In the last 40 positions the new orders each had 11 controls. One had 10
transfers, the other eight.

Success requires both readers to judge the edit acceptable and preserving
Meaning. The fresh readers agreed on 134/140 four-way judgments. The
[instructions](read.md) explicitly count new awkwardness as a rejection. Readers
also changed, so differences between rounds cannot be attributed to order alone.
The spelling itself remains visible.

| Method                                 | Edits | Original round | New round | Passed both rounds |
| -------------------------------------- | ----: | -------------: | --------: | -----------------: |
| Direct words                           |    40 |             32 |        31 |                 31 |
| Direct with a two-word Collection      |    20 |              2 |         3 |                  2 |
| Transfer to an `ly` word               |    40 |             25 |        19 |                 19 |
| Same pivot and direction, other ending |    40 |              3 |         3 |                  3 |

Of the 40 matched comparisons, 16 passed only for the transfer, none only for
the control, three for both and 21 for neither. Of 35 pairs with discovery
counts within a factor of two, 15 transfers and one control passed. Restricting
each method separately to words with no previously observed movement gave 12/31
and 1/35. These are different words in different sentences.

## Hold the moving word fixed

We fixed the [plan](plan.md) and [selection and displays](selection.sha256)
before the new judgments. Keep the same 21,918,642 discovery tokens. Call the
moving word A, its neighbor B, and the outside words X and Y. Exchange the
middle words of `X A B Y` or `X B A Y`. In every case A ends in `ly` and has no
observed movement in discovery. Even the proposed adjacent pair is absent there.
We require `X B` and `B Y` separately and at least two distinct `ly` words
observed moving around B somewhere. Sixty neighbors meet this last requirement.

Vary two further observations.

1. The **shorter form** `X B Y` occurs exactly once or never in discovery.
2. **Other movers** ending in `ly` that share X or Y number at least two or
   zero. Each must appear on both sides of B with its own outside words
   unchanged and the corresponding shorter form present. A word sharing both
   ends counts once.

We checked availability with the first 1,250 PG-19 training books and
development text, then sampled from the next 12,750 books (1,058,850,045
tokens). Each comparison uses its own moving word and separate books. The 964
original sentences come from 964 books. We cut at paragraph starts and `. ? !`,
keeping 6–36 tokens ending at a terminal mark. Abbreviations can produce
fragments.

Another 64 fresh AI readers each saw 34 edits. Each proposed text had two
readings, in separate orders, with no reader seeing another edit of the same
mover. They agreed on 1,018/1,088 four-way judgments. We count only two `r`
judgments as success, retaining all disputed and uncertain cases in the
denominators. The readers share a model and may share mistakes. They provide
judgments only. The position checks use no such model.

### Two directions in the very same sentence

We found 232 occurrences of 126 movers with both directions eligible and both
checks favoring exactly one side. Taking at most one per book and mover in fixed
hash order gave 124. Each side has its own B, X and Y.

| Evidence on other side | Sentences | Both checks' choice passed | Other choice passed | Only first | Only other |
| ---------------------- | --------: | -------------------------: | ------------------: | ---------: | ---------: |
| Neither                |        64 |                         28 |                  19 |         22 |         13 |
| Shorter form only      |        14 |                         10 |                   8 |          5 |          3 |
| Other movers only      |        46 |                         33 |                  29 |         16 |         12 |
| All                    |       124 |                         71 |                  56 |         43 |         28 |

Both moves passed in 28 sentences and neither passed in 25. The preferred move
went left 68 times (41 successes against 31 going right) and right 56 times (30
against 25 going left). Always moving left scored 66, always right 61, and
splitting ties equally gave 63.5 for uniform choice, 70 for the shorter form
alone, 69 for other movers alone and 50.5 for the larger product of the `X B`
and `B Y` counts.

The simpler rule that scored 72 counts distinct `ly` movers around each B
without requiring the same outside words. When the two rules made opposite
choices, **12 of 38** passed only for the two checks and **13** only for this
simpler rule. Eleven passed both ways and two failed both ways.

Two excerpts show why the same observations can lead to different outcomes.

| Source                             | With both checks                     | Other direction                      |
| ---------------------------------- | ------------------------------------ | ------------------------------------ |
| Kirby was mortally wounded shortly | Kirby was wounded mortally shortly ✓ | Kirby mortally was wounded shortly ✗ |
| Utah is undoubtedly a basin        | Utah is a undoubtedly basin ✗        | Utah undoubtedly is a basin ✓        |

For Kirby, discovery has `was wounded shortly`, and `seriously` and `slightly`
moved around `wounded` between `was` and `in`. For Utah, it has `is a basin`,
and `mostly` and `really` moved around `a` following `is`. Those observations
allow a proposal that badly disrupts the source. The sources are PG-19 `pg32111`
paragraph 393 and `pg41840` paragraph 589, counting from zero.

### The same exchange in four different sentences

We found 1,037 combinations of mover, neighbor and direction with all four
conditions available, involving 485 remaining movers. We took 210 sets in hash
order. Starting with the sparsest condition, we preferred matches with closer
counts of `X B` and `B Y` in powers-of-two bands, then closer lengths.

| Evidence          | Successes / 210 | Median `X B` count | Median `B Y` count | Median tokens |
| ----------------- | --------------: | -----------------: | -----------------: | ------------: |
| Neither           |              59 |            1,063.5 |                 22 |            23 |
| Shorter form only |              55 |              1,494 |                 35 |            23 |
| Other movers only |              60 |              7,767 |               13.5 |          22.5 |
| Both              |              59 |              9,061 |                 23 |            24 |

| Evidence added | Already required | Gains | Losses | Pairs within a factor of two on both counts | Gains there | Losses there |
| -------------- | ---------------- | ----: | -----: | ------------------------------------------: | ----------: | -----------: |
| Shorter form   | Neither          |    11 |     15 |                                          81 |           4 |            7 |
| Shorter form   | Other movers     |    11 |     12 |                                          98 |           5 |            4 |
| Other movers   | Neither          |    13 |     12 |                                          34 |           0 |            2 |
| Other movers   | Shorter form     |    15 |     11 |                                          24 |           1 |            3 |
| Both           | Neither          |    12 |     12 |                                          19 |           1 |            0 |

Each gain is a pair where only the edit with the added evidence passed. Each
loss is the converse. The words and direction match exactly. Frequencies often
differ greatly and the outside words can change the sense. In 129 sets all four
failed and in 36 all four passed. Every exchange of `had deliberately` to
`deliberately had` passed. Every exchange of `Sicily is` to `is Sicily` failed.
Even a place name can end in the discovered letters. These are selected
contrasts, so the rates apply only where the comparisons could be made.

## What does a further billion tokens tell us?

In the final 14,600 PG-19 training books (1,218,122,830 tokens), search for each
four-word order, the proposed middle pair and the shorter form. Counts below are
edits with at least one occurrence. Each column uses case folding and respects
paragraph boundaries.

| Edits               | Count | Original four | Proposed four | Proposed pair | Shorter form |
| ------------------- | ----: | ------------: | ------------: | ------------: | -----------: |
| Preferred direction |   124 |            26 |             1 |           105 |          123 |
| Other direction     |   124 |            15 |             1 |            95 |          103 |
| Neither check       |   210 |            45 |             2 |           169 |          188 |
| Shorter form only   |   210 |            71 |             1 |           169 |          207 |
| Other movers only   |   210 |            56 |             0 |           169 |          206 |
| Both checks         |   210 |            76 |             1 |           169 |          210 |

The pair result must be identical within each set of four. Only six proposed
four-word orders recur, including `must rigorously be observed`. Three of these
six also occurred in earlier PG-19 books. Readers accepted all six and another
354 proposals without such a recurrence. Literal recurrence misses much of what
the readers allow.

Different books can [repeat passages](../../corpus/overlap.md). Checking the
entire displayed sentence after scoring found 42 sources repeated in the last
books, 20 elsewhere in the sample block and four in the first books, all four
from the sets of four. No complete proposed sentence occurred anywhere in the
prepared PG-19 training books. Other experiments also used these books.

## Two checks suggested by the results

**Keep both neighbors fixed.** Ten ordered pairs of neighbors were used in
sentences where the checks sometimes favored moving left and sometimes right.
Among these 51 choices, 33 passed. Randomly reassigning the favored directions
within each neighbor pair while keeping the number of left choices fixed would
give 31.92 on average. Little separates these results.

**Check the mover's new neighbor.** Moving right from `X A B Y` puts A next to
Y. Moving left from `X B A Y` puts X next to A. Neither previous check asks
whether this new adjacency ever occurred. Choose the more often observed new
adjacency, splitting credit equally among tied choices. Compare it with
reversing that pair, keeping its original distance of two, or replacing A only
in the lookup with each other `ly` mover from the same test and averaging. In
sets of four the task is to choose the sentence where the exchange works.

| Evidence text and task             | New adjacency | Reversed | Distance two | Another mover | Uniform |
| ---------------------------------- | ------------: | -------: | -----------: | ------------: | ------: |
| Discovery, direction / 124         |            67 |     63.5 |           63 |         64.59 |    63.5 |
| First 1,250 books, direction / 124 |            72 |     66.5 |           68 |         67.07 |    63.5 |
| Discovery, sentence / 210          |         60.17 |    58.25 |        56.42 |         59.17 |   58.25 |
| First 1,250 books, sentence / 210  |         62.75 |       59 |         60.5 |         60.08 |   58.25 |

Discovery gave a unique direction only 32 times. The first books (102,607,457
tokens) gave one 70 times. Both the genre and the amount of text changed. We had
already used these books to check supply. These small differences are
exploratory. Both checks in this section reuse the same judgments after seeing
results.

## Reproduce

Prepare [Brown, Books, Wiki and PG-19](../../corpus/README.md) and the
[PG-19 position index](../../completion/README.md). From the repository root,
use Python 3.12 or newer.

```sh
python3 -m ai.training.movement.recheck.test_review
python3 -m ai.training.movement.run
python3 -m ai.training.movement.recheck.review
python3 -m ai.training.movement.recheck.find
python3 -m ai.training.movement.recheck.panels
sha256sum -c ai/training/movement/recheck/selection.sha256
python3 -m ai.training.movement.recheck.repeat_text
python3 -m ai.training.movement.recheck.score
python3 -m ai.training.movement.recheck.edges
```

The [repeat](repeat.tsv) and [new judgments](contrast.tsv) each store the first
16 hex digits of SHA-256 of the two displayed texts separated by a tab, then the
two codes. The scripts verify unique displays and exact coverage. Run
`python3 -m ai.training.movement.recheck.read contrast --prepare` or substitute
`repeat` to reconstruct numbered packets under `tmp/symbols/movement/recheck/`.
The sibling `ledger.tsv` gives group, book, zero-based paragraph, sentence
start, left index of the exchange within the sentence, source, signed direction,
shorter count, other movers, both edge counts and prior movement flag. The cache
also holds the recurrence counts.
