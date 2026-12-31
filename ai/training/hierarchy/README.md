# Where does a whole paragraph belong?

Take a paragraph out of a WikiText article and close the gap. Given the
paragraph and the remaining article, recover the insertion point. Every
alternative is in the same article. Asking which relationships would be lost
when moving paragraphs apart raised exact placement from **10.27% to 16.69%** on
1,955 held-out trials. Uniform choice would give 2.97%.

## Two scales of position

[Similarity from Symbols](../../symbols.md) aligns rows by Mass, counts occupied
positions, and considers how inserting symbols changes the separation of a
Collection's members. This experiment repeats that operation one level up.

1. Each paragraph supplies a set of case-folded token Masses, including
   punctuation. A separate experiment uses Collections of two adjacent Masses,
   retaining their direction from Start. Repetition within a paragraph counts
   once.
2. An article supplies a sequence of these sets. If a symbol occurs in two
   paragraphs, record the distance between those paragraphs. The symbol can be a
   Mass or a whole Collection.
3. Align every six-paragraph training window on its first paragraph, then
   separately on its last, looking inward. Count the distinct symbols shared
   with the origin at each distance. Pool the counts across all windows. Each
   distance has 1,437,598 origins. The result is symmetric under reversal.

| Unit         |          1 |          2 |          3 |          4 |          5 |
| ------------ | ---------: | ---------: | ---------: | ---------: | ---------: |
| Mass         | 25,359,737 | 23,795,535 | 22,754,126 | 22,229,193 | 21,712,368 |
| Ordered pair |  9,273,160 |  8,098,223 |  7,423,020 |  7,095,807 |  6,823,564 |

These five counts per unit are all the training evidence kept for ranking. A
separate membership check identifies which pairs never appeared in training. It
has no role in computing the counts.

## Insertion changes existing relationships

Let $C_d$ be a count in the table. Give each recurrence at distance $d$ the
support $C_d-C_5$ for $1 \le d < 5$ and zero beyond that. Sum over all pairs of
paragraphs and their shared symbols. The five-position limit, pooling across
symbols, choice of reference and additive support are experimental choices.

Placing $X$ between $L$ and $R$ gains support from new recurrences involving
$X$. It also pushes $L$ and $R$ apart, along with every other pair straddling
the insertion. Each shared symbol originally at distance $d$ across that gap
loses $C_d-C_{d+1}$ for $d<5$. Subtracting those losses gives the exact change
in support for the article. With the simpler rule that counts immediate
neighbors only, this becomes

$$
|L \cap X| + |X \cap R| - |L \cap R|.
$$

Thus a gap can look attractive to $X$ while separating two paragraphs that
already share much of their evidence. The [tests](test_run.py) compare the
change at every gap with directly rescoring the whole article.

## Scoring

Remove each internal paragraph in turn from each article of at least four
paragraphs. An article of $n$ paragraphs gives $n-2$ trials with $n-2$ possible
internal gaps apiece. The supplied paragraph is complete. The question is its
position. The remaining paragraphs keep their relative order. Positions are in
the [prepared files](../corpus/README.md), after removing headings and
cross-split duplicate paragraphs.

- **Exact** gives $1/k$ credit if the true gap is among $k$ tied best gaps.
- **Pairwise** compares the true gap with every rival, giving half credit for
  ties. **Near** limits the rivals to moving one place left or right.
- Average each measure over trials. Trials in an article share evidence.

Development used 1,706 omissions from 60 articles. I explored several units and
distance ranges there, including halves and quarters of each paragraph. Keeping
those internal positions gave no clear improvement on a preliminary two-choice
task. I chose the five-offset Mass counts for the primary test. On development,
scoring gains alone gave 9.85% exact and 68.84% pairwise. Accounting for the
lost support gave 15.29% exact and 80.17% pairwise. I fixed the rule and
controls before evaluating test articles.

### Why a good local fit can be the wrong gap

Number paragraphs and possible restored positions from one. Remove paragraph 2
from the lobster article `dev00001`. With just adjacent paragraphs, the gains
favor position 9. The paragraphs on either side there also share 25 Masses,
including `eggs` and `carapace`. Moving them apart costs enough support to
change the winner.

| Restored position | Shared left | Shared right | Lost | Net |
| ----------------- | ----------: | -----------: | ---: | --: |
| 9                 |          22 |           23 |   25 |  20 |
| 2 (actual)        |          31 |           13 |   13 |  31 |

The correction can also go wrong. In `dev00006`, paragraph 27 describes a ship
running aground. Both neighbors share `lifeboat`, `crew`, `rescue` and other
symbols. Its actual gap gains 38 and loses 33. Position 26 gains 26 and loses
only 7. This moves the paragraph one place too early. The full five-offset rule
also makes both of these decisions.

## Held-out articles

WikiText test gave 1,955 placements in 58 eligible articles. They offered
between 3 and 139 gaps. One additional article had only three paragraphs. All
three score columns are percentages. A top tie means that two or more gaps
shared the highest score, whether or not they included the answer.

| Evidence                                         | Top ties |     Exact |  Pairwise |      Near |
| ------------------------------------------------ | -------: | --------: | --------: | --------: |
| Uniform choice                                   |    1,955 |      2.97 |     50.00 |     50.00 |
| Adjacent gains                                   |      402 |      9.93 |     70.05 |     56.50 |
| Adjacent gains less losses                       |      487 |     15.43 |     80.57 |     64.99 |
| Mass gains                                       |       77 |     10.27 |     69.42 |     54.58 |
| Least lost support alone                         |      278 |      3.57 |     52.87 |     57.29 |
| **Mass gains less losses**                       |   **95** | **16.69** | **82.66** | **63.90** |
| Same rule on shuffled paragraphs                 |       77 |      2.15 |     48.00 |     48.06 |
| Same rule on redistributed tokens                |       51 |      3.93 |     61.15 |     52.15 |
| Ordered pairs                                    |      140 |     14.32 |     79.90 |     61.60 |
| Pairs made after shuffling within each paragraph |      195 |      6.95 |     67.15 |     54.85 |
| Only new pairs of known tokens                   |    1,586 |      5.79 |     59.09 |     53.91 |

Charging the losses improved mean pairwise placement in 53 of 58 articles, by
12.08 percentage points on average when each article gets equal weight. The gain
also occurred away from boundaries. Requiring four neighbors on each side of
both the true and rival gaps left 1,613 trials. Exact placement rose from 11.51%
to 19.61% and pairwise placement from 71.81% to 84.90%.

Three cautions matter.

- Most exact placements still failed. The immediate-neighbor rule narrowly beat
  the five-offset rule against rivals one place away. Reversing an entire
  article leaves its support unchanged, so the rule is unable to recover reading
  direction on its own.
- Redistributing tokens within each article preserves paragraph lengths, article
  vocabulary and token counts. Its 61.15% pairwise result shows that position
  can be partly recovered without intact content. The shuffles use one fixed
  permutation per item.
- Of 111,532 distinct ordered pairs, 14,517 were absent from training with both
  constituents seen. In 843 trials the omitted paragraph shared at least one
  such pair with another paragraph in the article. Using only those new pairs
  gave 65.56% pairwise there, with 482 top ties and just 9.20% exact. The
  experiment needs repeated symbols in the new document. This is evidence about
  placement and does not establish that a Meaning was inferred.

## Exploratory transfer between units

After the WikiText experiment, I changed the task to placing an entire Brown
sentence among the sentences of its document. I kept the rule fixed. What if we
supplied the five recurrence counts learned from Wikipedia paragraphs?

It helps to divide each $C_d-C_5$ by $C_1-C_5$, which leaves rankings unchanged.
The endpoints are then 1 and 0 by construction. The three intermediate values
turned out to be close even across units.

| Training source and unit |      2 |      3 |      4 |
| ------------------------ | -----: | -----: | -----: |
| WikiText paragraphs      | 0.5711 | 0.2856 | 0.1417 |
| Brown sentences          | 0.5823 | 0.2762 | 0.1477 |
| Gutenberg sentences      | 0.5545 | 0.2603 | 0.1030 |

The Brown test documents gave 5,671 sentence omissions in 52 documents. All
rules in this table account for both gains and losses unless specified. Scores
are percentages.

| Source of support               | Exact | Pairwise |  Near |
| ------------------------------- | ----: | -------: | ----: |
| Uniform choice                  |  0.92 |    50.00 | 50.00 |
| Brown sentences, gains alone    |  3.57 |    66.40 | 52.39 |
| Brown sentences                 |  5.61 |    71.67 | 56.69 |
| WikiText paragraphs             |  5.62 |    71.74 | 56.94 |
| Gutenberg sentences             |  5.60 |    71.67 | 56.98 |
| Immediate neighbors only        |  5.54 |    67.05 | 56.63 |
| Equal decreases (4, 3, 2, 1, 0) |  5.08 |    71.70 | 56.29 |

The five WikiText counts transferred to a different unit and source. A simple
linear decrease also did about as well on the pairwise test. The data give
little reason to prefer one particular curve there. The more consistent finding
across scales was the value of including relationships displaced by insertion.
With Brown counts that helped pairwise placement in 49 of 52 documents. Exact
placement remained difficult.

## Does the gain survive a check on length?

Long paragraphs can share more symbols simply because they have more room. In an
exploratory [recalculation](length.py) after seeing both tests, keep the
original WikiText distance counts on **both** sources. Vary only the number
assigned to each pair of paragraphs or sentences. For sets of distinct Masses
$A,B$, compare $|A \cap B|$ with $|A \cap B|/(|A|+|B|)$. The latter gives less
weight to a match between two large sets. Both measures use the actual shared
words and punctuation.

The next three controls use just sizes. Give every pair the length of its
shorter row, the smaller of its two distinct Mass counts, or the product of
those counts. The last control repeats the original redistribution of tokens
within each document and counts shared Masses. Every cell shows **gains only →
gains less losses**, in percent, on the same 1,955 WikiText and 5,671 Brown
trials.

| Evidence                                 | WikiText exact | WikiText pairwise | Brown exact | Brown pairwise |
| ---------------------------------------- | -------------: | ----------------: | ----------: | -------------: |
| Shared Masses                            |  10.27 → 16.69 |     69.42 → 82.66 | 3.70 → 5.62 |  66.41 → 71.74 |
| Shared Masses divided by total set sizes |  12.71 → 16.75 |     75.75 → 82.86 | 4.41 → 5.81 |  68.48 → 71.65 |
| Shorter row                              |    3.49 → 4.53 |     52.92 → 62.59 | 1.05 → 0.93 |  50.20 → 51.65 |
| Smaller distinct count                   |    3.59 → 4.79 |     52.93 → 62.76 | 1.07 → 0.91 |  50.27 → 51.99 |
| Product of distinct counts               |    3.12 → 4.43 |     50.14 → 62.06 | 0.92 → 1.06 |  49.87 → 51.96 |
| Redistributed tokens                     |    3.48 → 3.93 |     50.76 → 61.15 | 0.76 → 0.91 |  49.80 → 50.75 |

Length alone carries information about paragraph placement. Adjusting for set
sizes narrowed the advantage of charging losses on both sources. With this
adjustment, charging losses improved exact credit on 250 WikiText trials and
hurt on 164, with a net gain in 37 of 58 articles. In Brown it helped on 241
trials, hurt on 169 and gained in 31 of 52 documents. These comparisons reuse
the original texts.

## Reproduce

Run both [corpus preparation commands](../corpus/README.md), then run from the
repository root with Python 3.12 or newer.

```sh
python3 -m unittest ai.training.hierarchy.test_run ai.training.hierarchy.test_length
python3 -m ai.training.hierarchy.run dev --transfer
python3 -m ai.training.hierarchy.run test --transfer
python3 -m ai.training.hierarchy.length --verify
```

Omit `--transfer` to use only WikiText. The [script](run.py) reads training
articles one at a time and recomputes the counts on every run. In the output,
`gains` counts new support, `breaks` prefers the smallest loss, and `net`
subtracts the losses from the gains. The Brown section labels its own sentence
counts `token`.

The length check computes gains from exact distances independently and keeps
ties exact by using a common denominator per document. Omit `--verify` to use
the five published training counts without rescanning WikiText training.
