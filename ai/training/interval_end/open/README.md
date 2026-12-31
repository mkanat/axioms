# Complete a paragraph from whichever origins are visible

> Then it occurred to Wentworth that it

The next words in pg51792, paragraph 441 were `would be a good speculation to`.
The [writer](write.py) gave **would be a good thing for**. Using the final words
alone gave `was a very good thing for`.

In the [observation books](../README.md), `was` followed `that it` 10,113 times
in 33,642. The earlier Collection `it occurred` often closed with `that`. The
interior in our prompt begins with `to`. After aligning on
`it occurred to … that it` we saw 37 examples and 17 of them continued with
`would`. This higher fraction won. On the next step, 16 of the 17 gave `be`. The
actual name in the prompt varied freely. The complete span through
`Wentworth that it` had no witness.

Take just the last `it` away and the writer gives **he might have been expected
.** It chose `he` 40 times out of 306 observations at that position and went on
from its own mistake. This distinction matters in an open completion. We can use
an earlier Collection even after supplying the closing word, but we must still
decide every intervening Mass.

[Following the writer further](cycles/README.md) shows why an apparently
harmless four-word continuation often leads to endless repetition.

## A single writer

The [paper](../../../symbols.md) asks how to use positions relative to several
origins when constructing a sentence. We used the 2,336 pairs of openings U and
closings z learned by the [first experiment](../README.md), with one to eight
intervening tokens G. Keep marks and ignore case. Let T be everything supplied
or generated since z. Recompute the following choices at every step using at
most 15 visible tokens.

- **Local** uses the most frequent successor of the longest supported suffix of
  one to three tokens. If the last spelling is unknown, try the +2 column from
  the penultimate Mass or abstain.
- **Pending** considers writing z now. Use the signed positions of z relative to
  U, the independently inferred final role of the last word of G and the
  first-arrival rule from the first experiment. Keep Local if the exact U G
  occurred but U G z never did.
- **Now** uses the [second experiment's](../after/README.md) Start rule
  immediately after a visible z. **Older** looks one to four tokens past a
  closing. Both use the +1 column of `U G z T` with the **same T** but different
  G allowed. Prefer the same first Mass of G with enough evidence.
- **Joint** lets all three compete. Every proposal has to beat Local by observed
  fraction. The [plan](plan.md) fixes support and tie rules. Also test
  **Combined**, replacing the inferred final role with a split at 10,000
  observations of the word in B. This control did better on development.

The [frozen procedure](frozen.sha256) preceded inspection of two further panels
in the original digest order. Keep B unchanged at 100,039,482 tokens in 1,218
PG-19 books. No counts come from the prompts. Of 256 books in each panel, the
[overlap screen](scan.py) kept 223 and 210 books with 18,031,778 and 14,659,750
tokens. These books may have appeared as witnesses in other studies. Issue every
paragraph prefix of at least four tokens without indicating where the paragraph
ends.

## Which origins contributed?

The main comparison uses every prompt ending in a known alphabetic word x. The
first two rows give counts. The others give extra exact next tokens over Local.
Each rule can change a different set of decisions.

| First decision                                                           | Fifth panel | Sixth panel |
| ------------------------------------------------------------------------ | ----------: | ----------: |
| Requests                                                                 |  14,066,811 |  11,229,914 |
| Local correct                                                            |   3,050,762 |   2,424,861 |
| Original Firm before the objection to U G z                              |      +4,703 |      +3,264 |
| Pending                                                                  |      +5,099 |      +3,573 |
| Now                                                                      |      +1,364 |      +1,048 |
| Older                                                                    |        +257 |        +199 |
| Now and Older                                                            |      +1,622 |      +1,241 |
| Pending and Now                                                          |      +6,447 |      +4,617 |
| **Joint**                                                                |  **+6,703** |  **+4,810** |
| Joint, also object after z if exact context always continued differently |      +6,692 |      +4,782 |
| **Combined**                                                             |  **+7,533** |  **+5,501** |

Joint improved next-token accuracy from 21.688% to 21.735% and from 21.593% to
21.636%. It beat Local in 213 and 195 books, losing in four and five. Excluding
the three most helpful closing words `to`, `and`, `of` left gains of 2,325 and
1,702. The exposure control again did better. A shared final position can help
choose a word. These results do not identify a shared Meaning or a uniquely
useful positional role.

Including marks and unknown spellings gave **17,166,008 and 13,904,752**
prompts. Local got 3,752,364 and 3,040,787 right. Joint gained 6,725 and 4,842.
Of these gains, 22 and 32 came after a mark. With an unknown last spelling every
rule used the same fallback.

### When should we use a longer exact Collection?

For every changed decision, offer a direct comparison with up to 15 visible
tokens. Use the longest exact suffix with eight witnesses and the winner in two
books, otherwise Local. The results below are **conditional** on Joint changing
Local's spelling after a known word. Rows overlap.

| Selected requests                      | Fifth N | Local | Longer |  Joint | Sixth N | Local | Longer | Joint |
| -------------------------------------- | ------: | ----: | -----: | -----: | ------: | ----: | -----: | ----: |
| All changes                            |  45,389 | 4,171 |  4,572 | 10,874 |  33,473 | 3,213 |  3,565 | 8,023 |
| Exact suffix of four or more available |   7,220 |   677 |  1,078 |    942 |   5,286 |   501 |    853 |   789 |
| Entire chosen origin absent            |  31,368 | 2,661 |  2,691 |  7,041 |  23,001 | 2,042 |  2,063 | 5,191 |
| New word pair starting with x          |   1,660 |   170 |    173 |    418 |   1,259 |   126 |    126 |   349 |
| Older closing won                      |   6,200 |   478 |    557 |    738 |   4,690 |   383 |    472 |   581 |
| One past z, no longer exact suffix     |   3,817 |   212 |    212 |    396 |   2,863 |   172 |    172 |   317 |
| Two past z, no longer exact suffix     |     270 |    32 |     32 |     33 |     250 |    30 |     30 |    26 |

A longer exact suffix won when available. Looking one position past z supplied
evidence when such a suffix was absent. Two positions past z gave little
additional benefit on those terms. At three and four past z every change also
had a longer exact witness. For new pairs, removing the three most helpful
closings `nor`, `to`, `and` left net gains of 28 and seven. Only 24 and 11
prompts had Pending and a closed interval both disagreeing with Local and with
each other. They offer little evidence about resolving a direct conflict.

## Continuing on the writer's own choices

We [sealed](scan.py) the first output at every position before
[scoring](score.py). For exact agreement through k positions, each match
advances the writer to the next tested prefix. A matched End completes the
answer and a single miss precludes every longer exact match. This
[identity](chain.py) gives every exact count below. We also wrote all twelve
continuations explicitly on each 32nd prompt per book and every change by Joint
or the three combined variants. Every explicit path agreed with the identity at
every measured length.

Here are exact counts on **all prompts ending in known words**, including early
End. The horizons run from each original opening.

| Panel | Rule            |       One |     Two |   Three |    Six |
| ----- | --------------- | --------: | ------: | ------: | -----: |
| Fifth | Local           | 3,050,762 | 594,935 | 126,079 | 36,223 |
|       | Pending         | 3,055,861 | 596,082 | 126,203 | 36,135 |
|       | Pending and Now | 3,057,209 | 596,824 | 126,432 | 36,219 |
|       | Joint           | 3,057,465 | 597,111 | 126,676 | 36,385 |
|       | Combined        | 3,058,295 | 597,336 | 126,767 | 36,451 |
| Sixth | Local           | 2,424,861 | 478,249 | 107,078 | 33,820 |
|       | Pending         | 2,428,434 | 479,004 | 107,169 | 33,779 |
|       | Pending and Now | 2,429,478 | 479,642 | 107,419 | 33,869 |
|       | Joint           | 2,429,671 | 479,845 | 107,608 | 34,003 |
|       | Combined        | 2,430,362 | 479,984 | 107,650 | 34,045 |

Requiring **six real tokens** available reduced Joint's exact sixes to 2,578 and
2,219. The same production credit starting
`the online distributed proofreading team at` accounted for ten and eight gains.
Restricting further to the middle 80% of each book by paragraph index gave the
following counts.

| Panel |    Prompts | Rule            |     Two |  Three | Six |
| ----- | ---------: | --------------- | ------: | -----: | --: |
| Fifth | 10,887,747 | Local           | 446,382 | 72,236 | 408 |
|       |            | Pending and Now | 447,889 | 72,549 | 419 |
|       |            | Joint           | 448,014 | 72,629 | 424 |
|       |            | Combined        | 448,151 | 72,645 | 422 |
| Sixth |  8,585,802 | Local           | 354,053 | 58,679 | 298 |
|       |            | Pending and Now | 355,088 | 58,930 | 322 |
|       |            | Joint           | 355,187 | 59,002 | 333 |
|       |            | Combined        | 355,250 | 59,003 | 333 |

The [independent comparison](long.py) recovered every gain and loss on
full-length references from the changed decisions. In the middle of the books,
Joint added 826 and 648 exact triples, losing 433 and 325. Only two and one of
the added triples had never appeared in B. Including the last supplied word x in
the novelty test raised these counts to 52 and 43.

Among exact sixes, Joint gained 26 and 47 and lost ten and twelve. **Only one of
all 73 gains changed the very first decision.** For example, after
`sinking into a chair he covered` in pg5165, paragraph 2,185, both writers gave
`his face with his hands`. At the sixth position Local wrote `in`. Counting from
`covered … with his hands` gave a period 12 times in 35. This matched the
author. The longer exact control agreed.

Only two gained sixes in these middle portions were new to B. Both came from the
same passage in pg25068, paragraph 203.

> the distance increased from one hundred

Joint wrote **and fifty to two hundred and fifty** correctly, then `thousand`
where the author wrote `yards`. At the third position `increased from` had
closed with `to` eight of 30 times in the applicable column. Local favored
`thousand` at 124 of 1,361 and the longer exact control gave `miles`. Starting
one word later produced the second overlapping six. These examples show how
known continuations can combine across a newly selected Mass. Exact recovery of
long unfamiliar sequences remained extremely rare.

The short outputs also hid a problem. On 536,541 and 434,626 systematically
sampled prompts the counts of an immediate triple or immediately repeated pair
were identical for Joint and Local at 2,496 and 3,339. Yet in pg10139, paragraph
389, `the more we study geology the more we` led Joint to
`admire the more we admire the`. A four-token repetition escapes both checks.

## Try the writer

Prepare the [parent observations](../README.md) first. The single prompt command
shows which column won at each step. The [comparison command](compare.py)
accepts one raw prompt per line and shares the same B tables.

```bash
python3 -m ai.training.interval_end.open.write "Then it occurred to Wentworth that it" --trace
python3 -m ai.training.interval_end.open.compare <<'PROMPTS'
Then it occurred to Wentworth that
Then it occurred to Wentworth that it
the distance increased from one hundred
PROMPTS
```

## Reproduce

```bash
sha256sum --check ai/training/interval_end/open/frozen.sha256
python3 -m unittest ai.training.interval_end.open.test_open
python3 -m ai.training.interval_end.open.scan screen
for panel in dev fifth sixth; do
    python3 -m ai.training.interval_end.open.scan "$panel"
    python3 -m ai.training.interval_end.open.score "$panel"
    python3 -m ai.training.interval_end.open.long "$panel"
    python3 -m ai.training.interval_end.open.audit "$panel"
done
sha256sum --check ai/training/interval_end/open/results.sha256
```

The [audit](audit.py) checks book totals, contributions by opening and closing,
availability of longer suffixes and where each gained path first changed. The
generated ledgers stay under `tmp/symbols/interval_end/open`.
