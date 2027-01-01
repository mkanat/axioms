# What changes when positions must have occurred together?

**Keeping triples helped. A fourth position added very little.** In full Brown,
two candidate words each occupied all four requested positions individually in
49,729 comparisons. Requiring two positions around the _same occurrence_ broke
41,853 of these ties and favored the recorded word 38,814 times. On the main
Voynich reading only 52 comparisons met the same conditions. Triples broke 26
ties and favored the recorded word 17 times.

The gain depends on what we already kept about pairs. On full Brown, triples
added 7.29 percentage points to a comparison of position sets. When the pair
matrix also retained counts, triples added 1.76 points. On Voynich the smaller
gain changed sign under one reading and tie rule.

[Plan](plan.md) · [Matrix](matrix.py) · [Experiment](measure.py) ·
[Scores](scores.tsv) · [Coverage and storage](inventory.tsv) · [Work](work.tsv)

## A success and a mistake on the same two Masses

In the main reading, holding out group `s3`, the training count match happened
to put [`chedy` and `shedy`](../../similarity.md) together. Consider the four
origins at displacements −2, −1, +1 and +2 from a center. Both Masses had all
four individual relationships for each of these two cases. The held relationship
was with `chedy` in both. We selected these examples after scoring.

| Held folio | Origins from left to right           | Pairs of offsets jointly witnessed around `chedy` | Around `shedy`               |
| ---------- | ------------------------------------ | ------------------------------------------------- | ---------------------------- |
| f111       | `chey`, `qol`, `okain`, `chey`       | (−2, −1), (+1, +2)                                | none                         |
| f107       | `shedy`, `qokaiin`, `qokeedy`, `lol` | (−2, −1)                                          | (−2, +1), (−1, +1), (+1, +2) |

For f111, three occurrences of `chedy` had the two requested origins on the left
together. One had both on the right. Those give **two** supported subsets. For
f107 the same procedure favors `shedy` by three subsets to one. No three origins
align around either candidate together in training for these questions. Going
deeper keeps each decision.

## A matrix in each cell

In the
[paper's combined matrix](../../../../../symbols.md#4-combining-the-matrices),
the entry for A relative to B says which signed displacements occurred. Restrict
attention to four displacements and index the converse relation, so a cell for
center A and origin (offset h, Mass B) records each occurrence of A for which B
occurs h places away within that row. Occurrences are indexed separately even
within the same row.

Let $U_A$ be all sites of A, $C_A(q)$ the sites satisfying origin q and $S$ a
set of origins. The matrix attached to each cell answers the same question on a
smaller set of sites.

$$
W_A(\varnothing)=U_A,\qquad
W_A(S\cup\{q\})=W_A(S)\cap C_A(q).
$$

The child retains exactly those occurrences meeting every condition. Induction
from the empty set proves equivalence to a direct scan, including the
multiplicity of duplicate rows. Empty cells prune all descendants. Use
increasing offsets so each subset has one path. A cell can therefore stand for
an entire matrix without storing a separate copy. This is recursion on
observations. No inferred position is added to training.

### What does a shallower matrix lose?

Two nonempty cells can have empty intersection. Even **all** smaller projection
counts can coincide while the joint answer differs. Take all binary rows of
length d with an even number of ones as one collection and the odd rows as
another. Fix any k < d positions. For each assignment, choose all but one
remaining bit freely. The last bit is forced by parity, giving $2^{d-k-1}$
completions in either collection. This also gives identical counts after summing
over placements of any smaller shape. Only the even collection contains the
all-zero row. For d = 3, 4 or 5 we can center the query so all remaining
positions lie within two steps.

Discarding occurrence identities after counting pairs therefore loses
information that changing the origin cannot restore. The index keeps those
identities. It answers queries within this radius, without representing
arbitrary longer-distance constraints in the cells. Reducing the answers to the
number of supported subsets also discards _which_ subsets matched.

## What we compared

Use the [shared training and held documents](../corpus.py). Preserve the
supplied Masses and the sentence or transcription line boundaries. Train on
available offsets even at row edges. At test time use only centers with all four
origins visible. Keep their displacements fixed throughout.

Before consulting held text, pair adjacent Masses in descending order of
training count. Use a fixed hash to settle ties. Skip a Mass if it has more than
twice the next count. Each has at most one rival. This controls count
approximately and leaves many easy alternatives. Count each distinct center and
four origins once per held panel. Drop unfamiliar and unpaired centers and cases
with both candidates recorded there. Keep unfamiliar origins. The test asks
which relationship occurred in held text. Absence leaves the other
relationship's validity open. There is no construction or judgment of prose.

| Text                 | Distinct | Unfamiliar center | Unpaired | Both recorded | Eligible |
| -------------------- | -------: | ----------------: | -------: | ------------: | -------: |
| Five English samples |  134,481 |            23,030 |      853 |             0 |  110,598 |
| Full Brown           |  756,443 |            23,072 |        0 |            20 |  733,351 |
| EVA                  |   18,888 |             2,280 |        0 |             0 |   16,608 |
| Joined EVA           |   16,504 |             2,498 |        0 |             0 |   14,006 |

At depth d, prefer the candidate with more witnessed subsets of d − 1 origins.
There are 4, 6, 4 and 1 possible subsets at depths 2 through 5. A tie keeps the
preceding decision, initially abstention. Score one for the recorded answer,
zero for its rival and half for abstention. In the count check, equal support
first goes to the greater sum of witness counts at that depth. A single
occurrence may contribute to several subsets. Neither rule treats those as
independent observations.

## What changed?

These [paired comparisons](scores.tsv) use presence alone. New choices resolve
abstentions. Reversals correct a mistake or lose a previously correct answer.
Each row compares to the preceding depth. The first row for each text starts
with all questions unanswered.

| Text            | Depth | Newly right | Newly wrong | Corrected |  Lost | Still abstain |  Credit |
| --------------- | ----: | ----------: | ----------: | --------: | ----: | ------------: | ------: |
| English samples |     2 |      52,894 |       9,054 |         0 |     0 |        48,650 | 69.820% |
|                 |     3 |       3,259 |         722 |       293 |   221 |        44,669 | 71.032% |
|                 |     4 |           2 |           0 |         0 |     2 |        44,667 | 71.031% |
| Full Brown      |     2 |     385,872 |      58,587 |         0 |     0 |       288,892 | 72.314% |
|                 |     3 |     105,027 |      12,408 |    11,661 | 4,508 |       171,457 | 79.605% |
|                 |     4 |         678 |         322 |       197 |   228 |       170,457 | 79.625% |
| EVA             |     2 |       4,990 |       2,264 |         0 |     0 |         9,354 | 58.207% |
|                 |     3 |         140 |          77 |        36 |    20 |         9,137 | 58.493% |
| Joined EVA      |     2 |       3,708 |       1,822 |         0 |     0 |         8,476 | 56.733% |
|                 |     3 |          71 |          51 |        20 |    13 |         8,354 | 56.854% |

Depth 4 made no changes in either manuscript reading. Depth 5 changed nothing
anywhere under this rule. A complete witness already guarantees maximum support
at every smaller depth. It can only break a remaining tie against a rival with
every proper subset but no complete witness. In full Brown, excluding every
question where either candidate had a complete witness left 729,098 questions
and almost the same gain from triples (72.24% to 79.49%).

**How often did triples distinguish candidates with identical supported
positions?** Require at least two individually supported origins and exactly the
same set for both candidates. The last column narrows this to all four. The
three counts in each column give right, wrong and still tied.

| Text            | Same set of at least two |               All four |
| --------------- | -----------------------: | ---------------------: |
| English samples |      2,453 / 568 / 4,340 |           39 / 10 / 19 |
| Full Brown      | 92,601 / 10,751 / 53,375 | 38,814 / 3,039 / 7,876 |
| EVA             |           104 / 60 / 594 |            17 / 9 / 26 |
| Joined EVA      |            46 / 40 / 353 |            5 / 10 / 10 |

### If we also keep counts

| Text            |   Pairs | Triples |    Four |    Five |
| --------------- | ------: | ------: | ------: | ------: |
| English samples | 73.989% | 74.047% | 74.048% | 74.048% |
| Full Brown      | 80.883% | 82.642% | 82.624% | 82.624% |
| EVA             | 59.818% | 59.917% | 59.917% | 59.917% |
| Joined EVA      | 58.279% | 58.246% | 58.246% | 58.246% |

Full Brown triples now changed 41,217 choices. They resolved 437 ties correctly
and 250 incorrectly and reversed 26,665 mistakes at a cost of 13,865 previously
correct choices. Depth 4 corrected 341 and lost 471. Depth 5 corrected two and
lost one. In both readings of the manuscript depths 4 and 5 still left every
choice unchanged.

The **gain from triples** varied across the five disjoint sets of English
documents from +0.94 to +1.65 percentage points (−0.04 to +0.16 with counts).
Full Brown reuses those documents. Its five panel gains ranged from +7.14 to
+7.52 (+1.63 to +1.92 with counts). EVA ranged from +0.05 to +0.50 (−0.17 to
+0.23), joined EVA from −0.07 to +0.31 (−0.31 to +0.21). Training overlaps
across panels and both readings use the same manuscript. These are descriptive
ranges on previously studied texts. They do not isolate corpus size or establish
a general cutoff at triples.

## How many apparent combinations lack a common occurrence?

In an exploratory follow-up, inspect each queried subset at depth d ≥ 3. Keep
the center fixed and remove one origin at a time. If **every** smaller subset
has a witness in training, how often is the full subset missing? Count missing
checks over eligible checks. The same subset may be queried by several distinct
four-origin questions. These are instances of cell lookups, including those
whose answer can be deduced by pruning.

| Text            | Depth | Missing for the recorded center | Missing for the rival |
| --------------- | ----: | ------------------------------: | --------------------: |
| English samples |     3 |                 57,327 / 86,384 |       24,563 / 28,750 |
| Full Brown      |     3 |           1,016,942 / 1,785,306 |   849,917 / 1,028,014 |
|                 |     4 |                35,621 / 126,735 |         4,127 / 8,910 |
|                 |     5 |                      53 / 4,274 |                1 / 52 |
| EVA             |     3 |                   7,972 / 8,707 |         5,093 / 5,358 |
| Joined EVA      |     3 |                   4,804 / 5,235 |         3,011 / 3,146 |

Every missing combination for the recorded center occurred in held text by
construction. A hard requirement for a triple witness would exclude 7,972 of
these 8,707 positive EVA checks. The smaller fraction missing for the recorded
center than for its rival helps explain why using joint evidence as a preference
can still help. A rival can also have a held witness for the smaller query.

In [work.tsv](work.tsv), divide `held_missing` by its sum with `held_hits`. For
rivals use `rival_missing` and add `hits − held_hits` to obtain the denominator.
The missing counts apply only from depth 3.

## Cost and checks

For N training sites and r offsets, indexing takes at most rN entries in
addition to the site list. We build two candidate matrices at a time. A presence
matrix needs just one flag per occupied cell. Our joint index also stores a
reference for each occurrence in that cell. Summed over five full Brown fits
there were 6,356,572 occupied cells and 13,669,455 such references. EVA used
296,939 cells and 356,317 references. These totals accumulate across folds.

Without pruning there are $2^r-1$ nonempty subset queries per candidate. The
depth-first traversal intersects only on demand. In the following
[work counts](work.tsv) each probe is one attempted cell, including misses. The
smaller-set column sums the lesser input size of each intersection, a measure of
set membership work. Pairs use direct lookups.

| Text       | Depth |    Probes |  Nonempty | Smaller-set total |
| ---------- | ----: | --------: | --------: | ----------------: |
| Full Brown |     2 | 5,866,808 | 3,026,516 |                 0 |
|            |     3 | 4,548,071 |   946,461 |       111,650,853 |
|            |     4 |   699,366 |    95,897 |         2,428,962 |
|            |     5 |    31,486 |     4,272 |            45,233 |
| EVA        |     2 |   132,864 |    26,511 |                 0 |
|            |     3 |    39,811 |     1,000 |            25,233 |
|            |     4 |       832 |        13 |               442 |
|            |     5 |         2 |         0 |                 2 |

The program directly scanned training for both candidates of the first four
questions in deterministic traversal order per panel. All 4,800 subset counts
matched over 40 fits. [Tests](test_depth.py) also compare every four-origin
binary query on rows of lengths one through six, including repeated tokens and
duplicate rows, and check the parity example.

## Reproduction

Prepare the
[same Brown and manuscript inputs](../../english/README.md#reproduction) and run
from the repository root.

```sh
python3 -m unittest ai.training.voynich.construct.conditional.depth.test_depth
python3 -m ai.training.voynich.construct.conditional.depth.measure
```

In [scores.tsv](scores.tsv), choose one mode, group, baseline and depth before
summing. Baseline 1 means abstention. Baseline 2 also gives direct comparisons
to pairs without adding successive changes. Groups `all`, `partial`, `same` and
`four` respectively select the whole examination, neither complete witness,
identical supported sets of size at least two, and both supporting all four
individual positions. They overlap. Divide `right` plus half `abstain` by
`right + wrong + abstain`. Pool samples 0–4 by summing counts before division.
