# What accounts for a successful rewrite?

These are held-out results for the [unspaced experiment](README.md). The
[methods](methods.md) define every subset. Throughout, matching letters requires
equality over the entire projected alternative. Matching words additionally
requires every division to be right. Unless noted, all proposals use inferred
divisions. The program sees the complete source utterance, with no location hint
or list of alternatives.

## A misleading gain from four-letter units

| Training and application cuts | All direct / 20,391 | Only `that` / 12,808 | All other pairs / 8,915 | Correct words among all |
| ----------------------------- | ------------------: | -------------------: | ----------------------: | ----------------------: |
| Supplied                      |               3,624 |                    0 |                   3,624 |                   3,623 |
| Inferred                      |               3,957 |                  179 |                   3,778 |                   1,261 |
| Reversed lengths              |               2,354 |                2,083 |                     271 |                       8 |
| Three letters                 |               1,117 |                    1 |                   1,116 |                       2 |
| Four letters                  |               8,730 |                7,867 |                     863 |                       2 |
| Five letters                  |               1,431 |                   21 |                   1,410 |                       0 |

Of the four-letter hits, 90.1% amount to inserting or removing `that`. Adding
four letters leaves all later blocks aligned. A block straddling the original
cut can absorb the change, even though both sides of our exchange must be
nonempty. With supplied boundaries the minimal change has an empty side, which
this rule never offers. A source may have different references in both subsets.
See also the [separate study of optional intervals](../rephrase/methods.md).

## Which evidence matters?

The direct short exchanges number 6,988. The stricter `far` spelling subset has
1,543 direct sources. We also checked 4,178 indirect sources with the same
spelling restrictions. The last column uses pairs that share translations in two
or more languages without a direct link.

| Rule                                 | Short letters | Short words | Strict letters | Strict words | Strict indirect letters |
| ------------------------------------ | ------------: | ----------: | -------------: | -----------: | ----------------------: |
| Number of frames                     |           421 |         149 |              5 |            2 |                      86 |
| Proportion of shared positions       |         3,665 |       1,229 |            479 |           83 |                     510 |
| Require mutual top choice            |         3,597 |       1,179 |            484 |           87 |                     489 |
| Guard usually capitalized units      |         4,090 |       1,372 |            582 |          126 |                     587 |
| Guard capitals and similar spellings |         2,311 |         667 |            598 |          130 |                     684 |
| Allow either neighboring origin      |         3,873 |       1,294 |            638 |          172 |                     612 |
| Allow preceding origin               |         3,838 |       1,272 |            657 |          177 |                     568 |
| Allow following origin               |         3,724 |       1,248 |            511 |          112 |                     557 |
| Apply at any letter position         |         2,987 |       1,134 |            404 |           52 |                     198 |
| Require a left edge                  |         3,521 |       1,345 |            457 |           78 |                     367 |
| Require a right edge                 |         3,301 |       1,264 |            448 |           73 |                     353 |
| Require both edges, ignore inside    |         3,698 |       1,412 |            472 |           82 |                     506 |

Dropping interior requirements while keeping both edges helps word recovery on
short exchanges. A new interval can repair a bad internal cut. Of 3,838 correct
letter strings under the preceding-origin rule, only 1,235 had all the input
cuts right. Even in those, 152 answers broke at least one boundary. Conversely,
189 answers repaired all the errors of an initially misdivided input.

Under the preceding-origin rule, the less restrictive direct subset `distinct`,
which also removes contractions, complete spelling containment and shared
changed words, yielded 1,677 letter and 357 word matches out of 2,810. Across
all 12,346 indirect inputs we recovered 1,389 letter and 591 word matches. With
supplied cuts those counts were 1,389 and 1,380. Shared translations can hide
changes of person or other facts.

## How much comes from particular forms and contributors?

On the strict direct subset, allowing a preceding origin recovered 657/1,543
sources. Giving each of the 680 linked components equal weight yields 43.52%.
Scoring both directions of every eligible pair yields 657/1,622. Only 61 of the
317 distinct changes of letters were hit even once. Giving each change equal
weight yields 12.81%. For strict indirect links the corresponding figures are
568/4,178 sources, 13.44% per component and 4.93% per letter change.

| Strict direct subset                          | Sources | Inferred | Supplied | Inferred with preceding origin | Supplied with preceding origin |
| --------------------------------------------- | ------: | -------: | -------: | -----------------------------: | -----------------------------: |
| All                                           |   1,543 |      479 |      256 |                            657 |                            688 |
| Neither letter string seen whole in training  |   1,539 |      479 |      256 |                            657 |                            688 |
| Also exclude one-word matches                 |     628 |      194 |      114 |                            263 |                            284 |
| Neither source nor target includes `planning` |   1,331 |      284 |      238 |                            462 |                            496 |
| Both by CK                                    |     981 |      338 |      185 |                            490 |                            508 |
| Different known authors, neither CK           |     125 |       19 |       24 |                             23 |                             29 |

The 223-hit lead of the bare inferred rule over supplied cuts shrinks to 46 when
we exclude a single word, `planning`. The advantage with a preceding origin is
in the other direction. Exact letter duplication explains none of these strict
hits. Longer templates can persist after removing all one-word matches.

Relearning both stages after excluding CK also changes the answer. The
matched-size run uses exactly the same number of rows at every letter length as
the no-CK run. These are letter hits. The final four columns all use the
preceding origin.

| Training                 | Strict direct, bare / 1,543 | Short direct / 6,988 | Strict direct / 1,543 | Strict indirect / 4,178 | Different non-CK owners, strict indirect / 708 |
| ------------------------ | --------------------------: | -------------------: | --------------------: | ----------------------: | ---------------------------------------------: |
| All                      |                         479 |                3,838 |                   657 |                     568 |                                             73 |
| Without CK               |                         229 |                2,658 |                   457 |                     563 |                                             85 |
| Matched size and lengths |                         446 |                3,741 |                   602 |                     475 |                                             56 |

Excluding one prolific contributor hurts many direct matches, while the indirect
comparison against matched training goes the other way. Topic and style vary
with the contributor.

## Independent readings

Of 91,972 eligible unlinked inputs we chose 96 before considering their
proposals. A separate selective check took 64 from 6,104 candidates with a
preceding-origin score of at least one eighth and neither spelling contained in
the other. It favored that method by design. A reading check took 32 of 1,022
sources with direct strict alternatives. The eight AI readers agreed exactly on
390 of 402 distinct displays. Identical proposals for the same input share
grades. The readers had no method names or automatic segmentations. See the
[rubric](reading.md) and [display hashes with ratings](ratings.tsv).

| Sample and method                             | Trials | Both read English | Both see related meaning | Both grant full preservation | At least one grants it |
| --------------------------------------------- | -----: | ----------------: | -----------------------: | ---------------------------: | ---------------------: |
| Ordinary, shared count                        |     96 |                73 |                       16 |                            1 |                      2 |
| Ordinary, proportion                          |     96 |                76 |                       35 |                           22 |                     24 |
| Ordinary, preceding origin                    |     96 |                84 |                       38 |                           25 |                     28 |
| Ordinary, supplied cuts and preceding origin  |     96 |                84 |                       38 |                           25 |                     27 |
| Selective, shared count                       |     64 |                59 |                        3 |                            1 |                      1 |
| Selective, proportion                         |     64 |                60 |                       17 |                           13 |                     13 |
| Selective, preceding origin                   |     64 |                62 |                       25 |                           17 |                     17 |
| Selective, supplied cuts and preceding origin |     64 |                62 |                       27 |                           19 |                     19 |
| Directly linked reference                     |     32 |                32 |                       31 |                           30 |                     31 |

The selective sample offers little support for the idea that high overlap alone
guarantees preservation. The readers can supply knowledge of English missing
from the program, including restoring boundaries. They share model training and
can agree on a questionable reading.

## Which cuts should come back from the exchanges?

The first seven changes below operate on the same 203,203 inputs. They can add
at most one internal division per inferred unit.

| Rule                                            | Gap F1 | Word F1 | Exact rows | Gained |   Lost |
| ----------------------------------------------- | -----: | ------: | ---------: | -----: | -----: |
| Initial                                         |  90.20 |   77.34 |     65,179 |      0 |      0 |
| Any vote, no guards                             |  78.21 |   46.28 |      6,144 |  3,771 | 62,806 |
| Both parts at least as frequent as the old unit |  90.06 |   76.97 |     64,123 |  9,596 | 10,652 |
| Triple frequency, allow all single letters      |  90.57 |   78.11 |     68,660 | 12,665 |  9,184 |
| Triple frequency and single-letter check        |  90.58 |   78.34 |     69,975 |  7,734 |  2,938 |
| Same guards with reversed vote positions        |  90.28 |   77.58 |     66,399 |  1,628 |    408 |
| Same guards on all possible cuts                |  89.97 |   77.08 |     65,727 |  9,289 |  8,741 |
| Same guards and already adjacent three times    |  90.50 |   78.20 |     69,499 |  8,135 |  3,815 |

An incorrect cut can feed itself. In the inferred training text `being` and
`be coming` shared three frames. The proposed pieces `be` and `ing` appeared
separately 96,296 and 34,083 times, well over three times the 7,763 occurrences
of `being`. This made a frequent fragment look independent. In contrast, `doyou`
shared 63 frames with `do we` and 324 with `dont you`. Its two ends support the
same cut.

### A separate test of the two ends

The last observation prompted a follow-up. We took a new split **inside the
original training data**, withheld whole components and learned divisions and
exchanges again. The original experiment had included these inputs in training.
The new fit excluded all 161,209 inner development and 161,282 inner test rows.
We fixed the tests below before scoring either inner split. Requiring evidence
at both ends also requires at least two distinct exchanged pairs. A single pair
can support both ends.

All rules below keep the same fragment guards. Precision is the share of
inserted cuts at true boundaries. The final column is exact projected rewrites
among 5,443 short direct sources. We kept the original preceding-origin exchange
fixed and revised only the output cuts. Its 3,170 letter matches cannot change.

| Inner test                           | Added gaps | Precision | Word F1 | Exact rows | Exact rewrites |
| ------------------------------------ | ---------: | --------: | ------: | ---------: | -------------: |
| Initial                              |          0 |         — |   76.55 |     49,231 |          1,001 |
| Either end                           |     21,998 |    61.65% |   77.44 |     52,423 |          1,026 |
| Adjacent three times                 |     26,868 |    58.85% |   77.51 |     52,828 |          1,034 |
| Prefix                               |     17,415 |    68.56% |   77.53 |     52,812 |          1,043 |
| Suffix                               |     15,465 |    66.69% |   77.32 |     51,901 |          1,007 |
| Six total votes                      |     17,713 |    67.02% |   77.46 |     52,426 |          1,032 |
| Two distinct exchanges               |     15,524 |    72.88% |   77.57 |     52,779 |          1,045 |
| Two distinct exchanges and both ends |     10,882 |    79.88% |   77.42 |     52,297 |          1,024 |

Demanding evidence on both ends improves precision but misses many real
boundaries. With either end, the method recovered 13,561 of 105,212 omitted
gaps. With both ends it recovered 8,692.

### Transferring to longer Wikipedia rows

We tested the same decisions on the
[Structured corpus](../wordspaces/stream.md). Keep the existing divisions
inferred separately for each corpus. Use whole rows for exchange discovery with
a common budget of 52,047,800 letters. The first 194,201 Structured training
rows fit that budget. They gave 845 repeated exchanges including shared origins,
compared with 99,564 on Tatoeba. This comparison changes length, style, sampling
order and the amount of evidence available to the initial division. It cannot
isolate any one of them.

| Cut evidence                                             | Tatoeba word F1 | Structured word F1 |
| -------------------------------------------------------- | --------------: | -----------------: |
| Initial                                                  |           77.34 |              67.36 |
| Local, unguarded exchanges                               |           46.28 |              67.68 |
| Local, guarded exchanges                                 |           78.34 |              67.49 |
| Local, guarded frequency alone                           |           77.08 |              67.97 |
| Local, guarded adjacency                                 |           78.20 |              69.22 |
| Guarded exchanges from the other corpus                  |           77.34 |              67.02 |
| Other corpus's proposed positions, local fragment guards |           77.34 |              67.28 |
| Guarded adjacency from the other corpus                  |           76.00 |              66.85 |

Divisions useful in short conversational rows were actively harmful in the long
rows. On Structured, the 15 locally accepted exchange cuts recovered far less
than 9,091 decisions supported by local adjacency. This makes the scale of the
aligned Collection a real experimental choice. Complete paragraphs rarely repeat
with only a short interval changed.
