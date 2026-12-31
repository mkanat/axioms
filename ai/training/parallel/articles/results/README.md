# Comparisons for the paragraph study

These are test counts for the [continuation study](../README.md). Its
[plan](../PLAN.md) was recorded before opening this test split for the study.
See the [method names and scoring conventions](../REPRODUCE.md#method-columns)
for the exact roles of the controls. Both splits are available in the
[counts](counts.tsv) and [paired comparisons](pairs.tsv). No outcome is used in
choosing what to write.

## What survived the overlap screen?

The test articles provided 22,626,278 cuts after positions 4 through 64. Of
these, 1,652,797 shared at least their final three exact Masses with a cut in
the prior 16 paragraphs. The recurrence and ordered alignment requirements
retained 32,005. One article alone,
[the UK parliamentary list](https://en.wikipedia.org/?curid=3907024),
contributed 2,588 of these. We evaluated after excluding training overlap for
the target and **every** competing donor. We also checked the original donor
alone and excluded short rows embedded in longer training paragraphs. These
screens use the target after prediction and therefore change the population
being described.

The first cut is the first qualifying cut per target paragraph **if** that cut
passed the overlap screen. The five-word and twelve-word groups require at least
that many lowercase words and at least half or two thirds of the opening
alphabetic, respectively. Both can still contain lists. Each result counts exact
author recoveries through six positions or End, including punctuation and
numbers, ignoring case. Groups overlap.

| Group                           | Requests | Pages | Single | Agreement | Whole 12 | Combined |
| ------------------------------- | -------: | ----: | -----: | --------: | -------: | -------: |
| All selected                    |   32,005 | 4,542 |  6,773 |     7,027 |    4,037 |    8,056 |
| Target and original donor clear |   28,118 | 3,848 |  5,649 |     5,873 |    2,131 |    6,178 |
| All competing donors clear      |   26,900 | 3,797 |  5,401 |     5,591 |    1,934 |    5,877 |
| Check short inclusions too      |   26,690 | 3,769 |  5,333 |     5,518 |    1,884 |    5,802 |
| First selected cut              |   11,322 | 3,783 |  1,821 |     1,887 |      889 |    2,017 |
| At least five lowercase words   |   10,079 | 1,918 |  2,149 |     2,229 |      393 |    2,282 |
| At least twelve lowercase words |    2,728 |   648 |    638 |       647 |      104 |      664 |
| Multiple donors                 |   17,200 | 1,999 |  3,672 |     3,862 |    1,409 |    4,019 |
| End within six                  |    7,291 | 1,654 |  2,112 |     2,188 |    1,275 |    2,387 |
| Six text tokens                 |   19,609 | 3,029 |  3,289 |     3,403 |      659 |    3,490 |
| At least two words              |   23,393 | 3,504 |  4,340 |     4,457 |    1,136 |    4,666 |
| New, at least four words        |    7,463 | 1,894 |    500 |       507 |        0 |      491 |
| New, six text tokens            |    8,432 | 1,911 |    529 |       541 |        0 |      523 |

The strongest training-only answer lost more apparent recoveries to the screen
than the original transfer. The controls' totals before and after screening
therefore need separate denominators. Excluding embedded short paragraphs in
addition removed 210 more requests. The combined rule still gained 284 over
agreement on that screen. It gained 130 on first selected cuts and 17 on the
strongest visible lowercase restriction.

## What did each choice add?

These counts share the main screen. Six text tokens means that all six were
present before End. A new sequence means two or more alphabetic words absent as
a contiguous run from the entire training corpus and all visible article text
after discarding the other tokens.

| Method     | Through six or End | Six text tokens | New sequence |
| ---------- | -----------------: | --------------: | -----------: |
| requests   |             26,900 |          19,609 |        9,147 |
| copy       |              2,860 |           2,146 |            0 |
| columns    |              1,554 |             829 |          497 |
| reuse      |              4,205 |           2,734 |          636 |
| split      |              3,988 |           2,553 |          671 |
| direct     |              3,956 |           2,524 |          666 |
| left       |              3,089 |           1,873 |          626 |
| right      |              3,017 |           1,846 |          597 |
| whole      |              2,702 |           1,550 |          649 |
| projected  |              3,840 |           2,482 |          560 |
| unmoved    |              3,837 |           2,479 |          560 |
| reverse    |              3,367 |           2,153 |          551 |
| single     |              5,401 |           3,289 |          594 |
| literal    |              4,021 |           2,605 |            0 |
| transfer   |              5,524 |           3,347 |          598 |
| count      |              5,586 |           3,400 |          610 |
| agreement  |              5,591 |           3,403 |          611 |
| frequent   |              5,276 |           3,147 |          413 |
| majority   |              5,493 |           3,319 |          540 |
| mutual     |              5,631 |           3,428 |          611 |
| two        |              5,628 |           3,425 |          611 |
| sole       |              5,605 |           3,414 |          610 |
| origin_two |              4,258 |           2,768 |          638 |
| once       |              5,598 |           3,407 |          593 |
| attested   |              5,615 |           3,411 |          599 |
| length     |              5,487 |           3,282 |          552 |
| confirmed  |              5,848 |           3,474 |          588 |
| together   |              5,877 |           3,490 |          588 |

- Transferring the entire changed interval gave 4,205. Adding the internal
  positions of equal-width intervals gave only 3,988, but led on new sequences
  with 671. The [component breakdown](COMPONENTS.md) shows where and how this
  happened.
- Choosing the strongest earlier paragraph gave 1,196 more hits than
  transferring from the original. The best three-position match often extended
  farther in another paragraph. Giving all matching paragraphs a vote gained
  another 190. Of those, only five came from preferring diversity among the
  original endings in addition to support counts.
- Re-ranking ambiguous replacements using projected neighboring positions
  changed 4,096 answers relative to whole-interval reuse, with just 35 wins and
  400 losses. Against old neighbors the improvement of three came entirely from
  a single article. Reversal did much worse.
- Using a second origin in training helped on the original donor alone, with 57
  wins and four losses. Starting from agreement gave the stronger overall
  answer. Replacing a nearby word with the most frequent alternative lost 315.
  Requiring an observed majority on both sides and neither crossed observation
  gained 40. A second old witness reduced this gain to 37.
  [Keeping each revision fixed](../reciprocal/README.md) separates those
  requirements from the selection of alternatives.
- A switch among existing earlier-row proposals after the same suffix gained
  seven with a one-page minimum and 24 with a two-page minimum. Using a strictly
  longer suffix in training helped only under the extra confirmation conditions.
  Confirmation gained 418 and lost 161. Compared with confirmed switching alone,
  also attempting the second substitution gained 33 and lost four.
- On 9,147 unfamiliar targets the combined procedure gained two and lost 25
  against agreement. Confirmed switching accounted for 23 losses. The second
  substitution gained and lost two. Those two wins came from
  [one article](https://en.wikipedia.org/?curid=25576177). In one of them,
  `Fairbanks Ice Dogs , junior ice` led to `hockey team in Fairbanks , Alaska`.
  The five alphabetic words in that suggestion had never appeared together in
  the training or visible text.

## Do two transfers contribute?

For the original paragraph, require that undoing either of two changes alters
the visible alphabetic answer after ignoring case, and that two different old
intervals contribute different new words absent from that earlier opening. For
the selected donor apply the same check to the agreement answer. The two novel
subsets use the author's words. These are prediction-dependent groups. In the
final row, a second substitution introduces an alphabetic word absent from the
original proposal, the current opening and **every** preceding paragraph in that
article.

| Group                  | Requests | Pages | Transfer | Agreement | Two-page revision | Combined |
| ---------------------- | -------: | ----: | -------: | --------: | ----------------: | -------: |
| two_origins            |      234 |    51 |       53 |        60 |                60 |       61 |
| novel_two_origins      |       91 |    27 |       24 |        18 |                18 |       17 |
| selected_two_origins   |      172 |    49 |       44 |        45 |                45 |       44 |
| novel_selected_origins |       68 |    25 |       17 |        17 |                17 |       16 |
| outside                |       46 |    18 |        3 |         3 |                24 |       23 |

The 17 new exact six-position outcomes with two necessary substitutions in the
agreement answer came from just six articles. One example in
[test article 32247984](https://en.wikipedia.org/?curid=32247984), row 728553
after position 21, changes `Ashtanga` to `Shashthanga` and `eight` to `six` in
the opening. The continuation becomes `Shashthanga Dandavat " : following six`,
exactly the author's six positions. The corresponding word sequence
`shashthanga dandavat following six` is absent from training and the earlier
article. Beyond those six positions the full transfer kept listing items from
the earlier paragraph and missed the actual list. This establishes two changes
within one earlier remainder. The separate
[study of words from different paragraphs](../history/synthesis/README.md) uses
a stricter requirement with a different selection of openings.

In the final row the reciprocal procedure recovered 24 of 46 after adding an
unavailable word. The original earlier paragraph answer was right on three of
these before the change. The reciprocal answer therefore loses three in that
comparison. The combined method's 23 can include answers chosen by confirmation
before attempting any substitution.

## Pair the predictions at each cut

Wins and losses count cases where only one procedure recovered the whole
reference. If both missed, the pair has zero effect even if the proposals
differed. Better and worse count articles with positive or negative net effects.
The final columns give the net difference after dropping the ten articles with
the most cuts, or the one contributing the greatest gain. The last six rows
compare complete remainders. All other rows compare the six-position answers
through an earlier End.

| Method versus control       |  Wins | Losses |   Net | Better | Worse | Drop ten | Drop best |
| --------------------------- | ----: | -----: | ----: | -----: | ----: | -------: | --------: |
| reuse vs copy               | 1,959 |    614 | 1,345 |    311 |    82 |    1,047 |     1,200 |
| projected vs reuse          |    35 |    400 |  -365 |     17 |    84 |     -307 |      -371 |
| projected vs unmoved        |     3 |      0 |     3 |      1 |     0 |        3 |         0 |
| projected vs reverse        |   530 |     57 |   473 |    156 |    19 |      448 |       433 |
| single vs reuse             | 1,503 |    307 | 1,196 |    234 |    69 |      821 |       925 |
| agreement vs single         |   395 |    205 |   190 |     97 |    38 |      183 |       159 |
| agreement vs literal        | 1,856 |    286 | 1,570 |    306 |    65 |    1,266 |     1,427 |
| agreement vs transfer       |   105 |     38 |    67 |     33 |    14 |       69 |        55 |
| agreement vs count          |     7 |      2 |     5 |      2 |     2 |        6 |         0 |
| agreement vs whole12        | 4,475 |    818 | 3,657 |    735 |   279 |    3,223 |     3,486 |
| agreement vs greedy12       | 4,694 |    698 | 3,996 |    747 |   237 |    3,393 |     3,775 |
| whole12 vs whole3           |   966 |    184 |   782 |    247 |    89 |      592 |       647 |
| greedy12 vs greedy3         | 1,222 |    146 | 1,076 |    266 |    51 |      767 |       941 |
| whole12 vs greedy12         |   401 |     62 |   339 |    122 |    25 |      170 |       184 |
| origin_two vs reuse         |    57 |      4 |    53 |     12 |     3 |       53 |        44 |
| frequent vs agreement       |    75 |    390 |  -315 |     16 |    93 |     -260 |      -325 |
| majority vs agreement       |    75 |    173 |   -98 |     16 |    60 |      -87 |      -108 |
| mutual vs agreement         |    44 |      4 |    40 |     11 |     3 |       40 |        34 |
| two vs agreement            |    41 |      4 |    37 |     10 |     3 |       37 |        31 |
| sole vs agreement           |    16 |      2 |    14 |      4 |     1 |       14 |         8 |
| attested vs agreement       |    65 |     41 |    24 |     35 |    16 |       21 |        18 |
| once vs agreement           |    84 |     77 |     7 |     42 |    27 |        7 |         1 |
| length vs agreement         |   558 |    662 |  -104 |    212 |   236 |     -132 |      -165 |
| confirmed vs agreement      |   418 |    161 |   257 |    168 |    79 |      170 |       191 |
| together vs agreement       |   451 |    165 |   286 |    175 |    81 |      199 |       220 |
| together vs confirmed       |    33 |      4 |    29 |      8 |     3 |       29 |        23 |
| together vs whole12         | 4,343 |    400 | 3,943 |    726 |   145 |    3,422 |     3,772 |
| origin_moved vs origin_copy | 1,449 |    333 | 1,116 |    224 |    54 |      897 |       988 |
| best_moved vs best_copy     | 1,361 |    228 | 1,133 |    223 |    50 |      919 |     1,010 |
| vote_moved vs best_moved    |   194 |    137 |    57 |     49 |    26 |       62 |        43 |
| vote_both vs vote_copy      | 1,359 |    185 | 1,174 |    222 |    43 |      955 |     1,044 |
| vote_both vs best_moved     |   219 |    144 |    75 |     54 |    28 |       79 |        61 |
| vote_both vs vote_moved     |    25 |      7 |    18 |     10 |     6 |       17 |        11 |

### Additional checks

[Availability of each word](../EXPOSURE.md) and
[the complete set of newly issued suggestions](../ISSUED.md) distinguish two
directions of the novelty calculation. The [direct study](../literal/README.md)
traces what changes on realigning after one token. The
[independent forward search](../recheck/README.md) rechecks the literal support
for switching away from earlier paragraphs.
[Re-reading the evidence](../reciprocal/README.md) checks replacements around a
new origin independently of the variable-interval search.

When interpreting the counts, distinguish the main case-folded scoring from the
[case-sensitive earlier paragraph study](../history/README.md). Its screened
agreement total is 5,567. Here, accepting changes of case adds 24.

Before checking the test outcomes, the local neighbor calculation asked 992,791
distinct placement questions, separately checking 2,602 sampled witnesses in the
original training text. The second substitution used 69,089 distinct directed
questions. For each one, a short fixed sequence narrows the search for the
allowed placements. If any training shard had over 5,000 candidate positions for
that sequence the program skipped the question, even if most of the positions
would have failed the remaining checks. It skipped 19,364 questions this way.
This limit especially affects common words. A skipped question never counts as
absence. The [variable-interval reader](../placements.py) checked 9,349 of
6,553,635 individual training records directly against their paragraphs.

The [literal support check](../admit.py) for switching sources involved another
98,273 distinct questions. The additional short-paragraph overlap test asked
16,692. These counts describe work done, including questions shared between
cuts. They are unrelated to the number of independent articles underlying a
conclusion.

The examples use the linked November 2023 English Wikipedia sources, shortened
and tokenized, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
