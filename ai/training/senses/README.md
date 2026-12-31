# One Mass, several uses

Can the same spelling have recognizably different Mobility in two uses? On
Brown, we could often distinguish the readings when they changed the form of a
phrase. On questions without shared nearby symbols, comparing the two sides
separately scored **66.00%** on those contrasts and **49.48%** on the others. A
tie is worth 50%. With billions of PG-19 tokens, the latter score was still
49.35%. Requiring each alternative to fit both sides raised it to **54.65%**.
These are judgments of relative Similarity between uses. The procedure never
assigns definitions.

We used [Similarity from Symbols](../../symbols.md), especially "Multiple
Meanings", "Alignment by Mobility" and "Combining the Matrices". The tests below
introduce ways to compare observed sets and select rows. We preserve case and
punctuation. All tests use Brown. The default evidence comes from Brown training
sentences. From the repository root, [prepare the corpus](../corpus/README.md)
and run the experiment and tests.

```sh
python3 -m ai.training.corpus.prepare
python3 -m ai.training.senses.run
python3 -m ai.training.senses.recenter
python3 -m unittest ai.training.senses.test_run
```

For the optional comparison of training corpora, prepare WikiText and PG-19 as
described in the [same instructions](../corpus/README.md). Each command reads
just one training file. The PG-19 run took about 13 minutes on one CPU core
here, with a peak of 1.95 GiB of memory after data preparation.

```sh
python3 -m ai.training.senses.scale brown
python3 -m ai.training.senses.scale wiki
python3 -m ai.training.senses.scale pg19
```

## Comparing three uses

Put one occurrence of a word $w$ at zero. Let $u_d$ be the Mass at signed
position $d$ in that sentence. Which **other** Masses have occupied the slot at
zero relative to this particular neighbor? For each side separately, read the
paper's matrix

$$
A_d(u)=\{x \ne w : d \in M(u_d,x)\},\qquad d\in\{-1,+1\}.
$$

Compare two sets by the size of their intersection divided by the size of their
union. Count an empty union as zero evidence. Average the two sides to compare
two uses. This keeps evidence from the left even when the right has no known
alternatives. The normalization and equal weight for each side are experimental
choices.

Take three uses of `present` in test sentences 1303, 2303 and 626. The first
shares no surrounding Mass within three positions with either of the others.

| Fragment             | Alternatives from left | From right | Similarity to first |
| -------------------- | ---------------------: | ---------: | ------------------: |
| `must present when`  |                    215 |        658 |                     |
| `shall present a`    |                     86 |      2,114 |              0.1081 |
| `the present series` |                 12,044 |         39 |              0.0079 |

The first two share 34 alternatives on the left and 226 on the right. Their
score is the mean of $34/267$ and $226/2546$. Here the two occurrences about
showing something align. A failure occurs in sentences 1338, 2992 and 2538. The
use in `a power source` scores 0.0008 with `radiated power ,` and 0.0996 with
`the power and influence`. The words `a` and `the` share 2,901 possible
followers besides `power`.

### Evaluation

We chose [16 spellings and two readings of each](labels.md) before inspecting
the test sample. For each sentence and spelling we took the first exact
lowercase occurrence that was neither the first nor the last token. Two AI
agents judged these uses independently from the full sentence with the same
written instructions. Their [judgments](judgments.tsv) include zero-based
sentence and token indices, a mark for any other reading and an uncertainty
option. They agreed on 659 of 666 judgments, including 543 agreements on one of
the two specified readings. Both agents used the same underlying model.
Agreement checks reproducibility and leaves possible shared errors. The
judgments never enter the matrices or predictions.

Ask whether occurrence A is more like B, with the same agreed reading, or C,
with the other reading. Enumerate all such ordered triples from three different
documents. Require triples in both directions for each spelling. This leaves 506
occurrences of 13 spellings. The test sample has one `bank`, and only one
document each for the financial reading of `interest` and the physical location
reading of `point`.

Score one for choosing B and half for a tie. Average within each spelling and
focal reading, then equally across readings and spellings. The scripts print
these averages as score/tie rate. Reusing sentences makes the 203,192 triples
dependent. For instance, `party` contributes only 14 triples from five agreed
readings and gets the same weight as `like` with 118,036 triples. The two groups
are rough distinctions made before scoring, without grammar tags. The six
contrasts that often change the form of a phrase provided 151,036 triples. The
other seven provided 52,156.

| Evidence for comparing uses                         | All 13 |   Ties | Phrase form (6) | Other (7) |
| --------------------------------------------------- | -----: | -----: | --------------: | --------: |
| Same pooled row for $w$                             | 50.00% |   100% |          50.00% |    50.00% |
| Shared Masses within three positions                | 56.84% | 48.39% |          59.55% |    54.51% |
| Matching Masses at identical signed positions       | 57.01% | 70.99% |          61.93% |    52.80% |
| Overlap of matching training rows                   | 59.31% |  6.82% |          68.02% |    51.84% |
| Intersect the two alternative sets before comparing | 64.20% | 15.56% |          67.66% |    61.24% |
| Compare alternatives separately on each side        | 64.25% |  0.71% |          72.47% |    57.19% |

The first two context comparisons count distinct common Masses and identical
signed columns respectively. A matching training row has $w$ at zero and at
least one other identical Mass at the same signed position within three places.
Intersecting the two alternative sets allows separate observations on each side.
This distinction matters for rare evidence. For `party`, intersecting scored
100% on just 14 comparisons.

The rules above were fixed after development checks, including trial judgments
of `left` and `long`. We chose to focus on comparing the sides separately. Using
each agent's labels separately gives 64.25% and 64.30%. Restricting to the
148,455 triples where neither alternative has a single matching signed position
gives 61.44%.

### What survived stricter checks

After seeing those results we excluded any triple in which A shares a nearby
Mass with B or C, even in **different** positions within three places. The
central word itself stays out of the comparison. This dropped `party`. We also
checked two controls. One compares only the sizes of the alternative sets,
smaller divided by larger. This gives the largest possible overlap at those
sizes, attained when the smaller set is contained in the larger. Two empty sets
still score zero. The other reads each neighbor's alternatives in the wrong
direction. Both average over the two sides.

| Disjoint contexts | Triples | Separate sides | Sizes alone | Reversed direction |
| ----------------- | ------: | -------------: | ----------: | -----------------: |
| Phrase form       |  64,017 |         66.00% |      60.46% |             56.43% |
| Other             |  22,867 |         49.48% |      49.46% |             49.56% |

The first group includes recurring constructions such as `take place`. The
64,017 comparisons use only 296 distinct occurrences. Of these, 264 appear as A,
including just two instances of `order` indicating purpose. The other group uses
205 occurrences of `light`, `long`, `power`, `right`, `since` and `state`, with
201 appearing as A. These checks leave little evidence for resolving those
distinctions from immediate Mobility alone. The groups are small and differ in
more than phrase form.

### More observations of the same origins

In an exploratory follow-up we kept exactly these 86,884 disjoint comparisons
and varied the training file. We recorded possibilities for the immediate
neighbors appearing in our 666 uses. This saves memory without consulting the
reading judgments. We read complete rows through the first million tokens, then
each power of ten, then the whole file. Larger samples contain the earlier ones.
Rows are sentences for Brown and paragraphs for WikiText and PG-19. Genre and
tokenization vary across sources.

For a use `L w R`, we compared three ways to find alternatives to `w`.

- **Separate** compares the sets from `L` and `R` individually as above.
- **Intersection** keeps each `x` observed after `L` and before `R`, allowing
  different observations of `x`.
- **Joint** requires a single observation of `L x R`. This retains a distinction
  [lost in pairwise counts](#why-keep-sentence-rows). Reversing direction
  requires `R x L` instead.

We omitted every training row matching a complete Brown test row byte for byte.
That removed 20 WikiText rows (20 tokens) and 1,186 PG-19 rows (2,387 tokens). A
separate [passage audit](../corpus/overlap.md) found only one sampled use in a
sentence touching a detected PG-19 passage, `light` in sentence 964. Both judges
marked it as a third reading, so it contributes no comparison. Shorter
undetected matches remain possible.

The last two columns control for size and direction in the **Other
intersection** comparison.

| Source   |        Tokens | Form separate | Form intersection | Other separate | Other intersection |  Sizes | Reversed |
| -------- | ------------: | ------------: | ----------------: | -------------: | -----------------: | -----: | -------: |
| Brown    |       919,318 |        66.00% |            64.92% |         49.48% |             51.37% | 50.46% |   51.39% |
| WikiText |     1,000,038 |        61.79% |            59.78% |         49.69% |             52.47% | 51.98% |   51.55% |
| WikiText |    10,000,259 |        64.34% |            66.27% |         49.77% |             54.21% | 53.32% |   52.76% |
| WikiText |    99,203,909 |        63.22% |            66.34% |         49.85% |             54.19% | 52.86% |   51.81% |
| PG-19    |     1,000,111 |        65.13% |            63.74% |         48.60% |             49.84% | 50.74% |   51.82% |
| PG-19    |    10,000,053 |        65.34% |            67.83% |         49.70% |             53.08% | 52.13% |   50.82% |
| PG-19    |   100,000,084 |        64.78% |            68.05% |         49.69% |             55.16% | 52.16% |   51.13% |
| PG-19    | 1,000,000,003 |        64.20% |            66.78% |         49.37% |             54.56% | 52.85% |   51.69% |
| PG-19    | 2,379,577,945 |        64.24% |            66.15% |         49.35% |             54.65% | 52.98% |   51.34% |

More text by itself never brings separate sides above 50% in the other group.
Requiring each alternative to fit **both** positions does better on the two
larger sources, with little change after 100 million PG-19 tokens. Dropping each
of the six spellings in turn leaves the full PG-19 intersection at 53.2–55.8%,
about 0.9–2.4 percentage points above sizes alone. On `light` the comparison
gives 60.48% against 54.76% for sizes. On `power` sizes alone win, 63.71%
against 61.89%. These are small differences on the same Brown questions
throughout.

### Does it help to require a shared row?

Imagine rows indexed by `(L,R)` and columns by `x`, marked where `L x R`
occurred. The [comparison of different Masses](../scale_meaning/README.md)
compares columns by asking which holes two words can fill. Here we compare rows
after removing the shared column `w`. What else can fill these two holes? The
two questions read the same type of evidence in opposite directions.

To measure whether joint evidence helps when it gives an answer, we also used
the intersection to break joint ties. Compare this with using the intersection
throughout. Only decisions with a strict joint preference can change. Here the
size and direction controls use the joint sets.

| Source           | Group | Intersection |  Joint | Joint ties |  Sizes | Reversed | Joint then intersection |
| ---------------- | ----- | -----------: | -----: | ---------: | -----: | -------: | ----------------------: |
| Brown            | Form  |       64.92% | 52.59% |     86.10% | 50.36% |   49.87% |                  64.65% |
| WikiText         | Form  |       66.34% | 59.11% |     30.84% | 47.26% |   52.41% |                  62.36% |
| PG-19 first 100M | Form  |       68.05% | 63.98% |     22.94% | 48.20% |   50.98% |                  66.35% |
| PG-19 full       | Form  |       66.15% | 67.16% |     10.00% | 49.14% |   58.76% |                  68.44% |
| Brown            | Other |       51.37% | 51.17% |     82.68% | 50.70% |   50.67% |                  50.59% |
| WikiText         | Other |       54.19% | 53.88% |     35.54% | 51.98% |   50.66% |                  54.31% |
| PG-19 first 100M | Other |       55.16% | 51.73% |     32.58% | 50.51% |   48.95% |                  53.46% |
| PG-19 full       | Other |       54.65% | 52.79% |     15.98% | 52.38% |   50.57% |                  52.97% |

Across the 543 uses with agreement on one of the specified readings, at least
one joint alternative exists for 355 with Brown and 492 with full PG-19. The
corresponding intersections are nonempty for 494 and 526. Even when all three
sets have members, A may share none with either B or C, giving a tie.

On full PG-19, giving priority to joint evidence adds 2.29 points on phrase
form. Nearly the whole gain comes from `present` (59.94% to 73.17%). Removing
that spelling leaves about 0.1 point. In the other group giving priority to
joint evidence costs 1.68 points. Keeping the joint observations makes more
questions answerable about what actually occurred. It gives little consistent
improvement in judging these uses.

## Recursive changes of origin

Could the next symbol tell us what could replace the immediate neighbor? In an
exploratory follow-up, take a fragment `w x y`. Find every alternative to `x`
seen after `w` and before `y`, allowing different rows. For each such
alternative, look up all Masses seen before it and remove `w`. Their union is
the new set of possibilities for the center. For `w x y z`, first find
alternatives for `y` between `x` and `z`, then for `x` between `w` and any of
those alternatives. Exclude the original Mass at each replacement. Apply this
procedure separately in both directions and compare the two sides as before.

Requiring all six surrounding positions leaves 387 uses of 12 spellings. Across
their 774 sides the median number of possible centers grows from 625 to 21,260
to 29,345 out of 49,362 training Masses. The number of empty sets also rises
from 29 to 60 to 113. A single common intermediate symbol can admit thousands of
possibilities. A missing link can erase them all.

For the 38,590 disjoint comparisons still available in both directions for 10
spellings, how should the newer possibilities interact with the older ones? The
final column intersects the direct matrix lookups at the observed offsets on
each side, skipping intermediate replacements.

| Depth | New set alone | Union so far | Intersection so far | Direct intersection |
| ----- | ------------: | -----------: | ------------------: | ------------------: |
| 1     |        55.01% |       55.01% |              55.01% |              55.01% |
| 2     |        49.89% |       49.29% |              56.98% |              56.44% |
| 3     |        49.86% |       50.90% |              59.82% |              51.76% |

At depth three the intersection scores 69.24% on phrase form and 50.39%
elsewhere. Its size-only and reversed-direction controls score 56.36% and 53.05%
overall. The gain is fragile. On the 257 comparisons of `second`, the score
jumps from 45.07% to 78.81%, with sizes alone reaching 77.77%. On **all** 97,090
full-context comparisons, intersecting through depth three reduces the score
from 63.29% to 61.51%. Preserving earlier evidence helps against unrestricted
expansion. These data offer little support for a general improvement in
identifying Meanings with depth.

## Filling an adjacent slot

Hide each alphabetic neighbor at $d=-1$ or $+1$ separately. Include every
reading, even disagreements. Of 1,161 slots, 25 contain Masses absent from
training. In training rows with $w$ at zero, count each observed alphabetic
filler at $d$ once per occurrence. Choose the highest count and split credit
equally among tied leaders. The pool uses all such rows. Each restriction falls
back to the pool when empty.

| Rows used                                       | Nonempty before fallback | Answer retained | Top ties | Exact credit |
| ----------------------------------------------- | -----------------------: | --------------: | -------: | -----------: |
| Pool                                            |                    1,161 |             781 |        0 |       20.84% |
| Any matching visible position within three      |                    1,144 |             586 |      245 |       25.33% |
| Same, excluding the nearest outside cue at $2d$ |                    1,118 |             526 |      273 |       22.81% |
| Only the cue at $2d$                            |                      650 |             639 |      191 |       25.50% |
| Only the opposite cue at $-d$                   |                      799 |             588 |      200 |       24.21% |
| Opposite cue with Mobility transfer             |                    1,131 |             392 |      249 |       21.39% |

The final three columns include fallback. The cue at $2d$ sits just beyond the
blank. Matching that cue alone does as well as allowing a match at any position.
More specific observations can improve the first choice while discarding valid
possibilities. In test sentence 4538, the pool favors `the` after `left` with 38
of 327 observations. Given `his left ___`, `hand` leads with 5 of 15 and matches
the source.

For transfer, when the opposite cue has no supporting row, compare its
alternative set to those of all observed opposite cues. Keep the rows of all
cues with the greatest positive overlap. On the 332 extra slots this covered,
credit **fell from 21.08% to 11.24%**. In test sentence 328,
`President left ___ White House`, the strongest substitute for `President` is
`strength` (overlap $14/95$). Its sole row gives `strength left her` and hence
the incorrect `her`. The original pool correctly gives `the`.

As an exploratory check, apply A's masked counts to the words at the same
position in B and C when all three are alphabetic. Does B's word get more
support than C's? The pool scores 50.13% and any matching position scores 55.13%
across 249,636 comparisons with the same balancing and half credit for ties. The
latter ties on 45.19%. When A's original word differs from **both** offers, the
scores are 49.44% and 53.52% across 215,210 comparisons. Again the gain
concentrates in the phrase-form group (47.67% to 56.81%, compared with 50.95% to
50.71% elsewhere). Being better at the first choice alone tells us little about
which reading was recovered.

## Why keep sentence rows

Consider two tiny corpora.

| First               | Second              |
| ------------------- | ------------------- |
| Jane left a book.   | Jane left the book. |
| Jane left the bag.  | Jane left a bag.    |
| John left a bag.    | John left the bag.  |
| John left the book. | John left a book.   |

Each corpus realizes each possible pair of choices for any two varying slots
exactly once. All other slots are fixed. Thus **every pairwise signed count** is
identical, including punctuation, Start and End. So are all the sets $M(A,B)$.
Yet `Jane left ___ book.` has only `a` observed in the first corpus and only
`the` in the second. No recursive operation whose entire input is that pairwise
matrix can reconstruct which joint observation occurred. The original sentence
rows retain it. This concerns observed evidence only. Both English sentences are
possible. The [test](test_run.py) checks all ordered pairs and the two
completions.

The same limitation applies if we keep joint counts for up to $k$ positions at a
time. Give each of $k+1$ varying slots a choice of two Masses. Put all rows with
an even number of second choices in one corpus and the odd rows in the other.
Each assignment to any $k$ slots occurs exactly once in each corpus, since the
final slot determines parity. Every smaller count agrees by summing over the
other choices. Yet filling the final slot to match an observed row requires
opposite answers. Retaining larger Collections can resolve a particular
ambiguity, with no fixed size sufficient in general.

Feeding a proposed sentence back into the matrix also has a limit. If every
ordered pair at its signed offset already occurs in the matrix, then adding the
sentence leaves all of $M$ unchanged. For example, add `Jane left the book.` to
the first corpus. The matrix gains no new positions, yet the counts change and
now both articles have a row matching `Jane` and `book`. Keep track of which
rows were observed and which were proposed.
