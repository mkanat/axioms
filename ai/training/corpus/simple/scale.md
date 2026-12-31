# How much of an opening occurs later in the other account?

An ordinary English opening can mention a fact that a Simple English article
leaves until later. Does having the whole article help identify the _next six
positions_ as well? These are two different questions.

Under the [original plan](scale-plan.md) we start with the corresponding Simple
opening. For **Full**, supply its later rows. For **Swap**, supply another
article's later rows. The same openings and the same total amount of additional
text occur in both comparisons. We exchange later material between pages of
similar length. Each of these exchanges keeps two pages together, or three for a
final odd group.

## What the development pages revealed

The 1,795 development pairs with matching titles supply 116,821 ordinary opening
tokens. For each target occurrence, find an equal Mass in a distinct source
position. Count the most positions that can be matched in any order, then
require matching positions to increase on both sides. Both calculations inspect
the entire target.

| Simple source                    | Any order | Keep order | Keep order, whole openings |
| -------------------------------- | --------: | ---------: | -------------------------: |
| Opening                          |    52,302 |     45,323 |                         69 |
| Opening and unrelated later rows |    61,581 |     50,366 |                         69 |
| Whole article                    |    69,098 |     55,321 |                         73 |

The share matched in order rises from 38.80% to 47.36%. Swapping in unrelated
material already takes it to 43.11%. Only four additional openings could be
recovered in full by omission alone from the actual account. The order
calculation can skip an arbitrary number of positions and cross row boundaries.

Now give the program **only the previous two ordinary Masses** and the Simple
source. Align on every occurrence of the pair. To give an answer they must all
agree about the following six positions, without crossing the end of any source
row. All answers are copied. Punctuation counts.

| Simple source                    | Six occur together | Follow the given two | Answer issued | Correct |
| -------------------------------- | -----------------: | -------------------: | ------------: | ------: |
| Opening                          |             14,168 |               11,521 |        28,697 |  10,748 |
| Opening and unrelated later rows |             14,168 |               11,521 |        28,645 |  10,633 |
| Whole article                    |             16,350 |               13,196 |        28,947 |  11,108 |

Each column uses 104,281 eligible starts. The first two columns use the withheld
words to check opportunities. The third counts all decisions made before seeing
them. The whole source gave 1,388 new correct answers and lost 1,028 previously
correct answers. A later row can supply evidence **against** the only answer the
opening had offered.

The 475 extra correct continuations for Full over Swap are unevenly distributed.
Full wins in 100 groups of exchanged pages and loses in 272. We added
[checks of overlapping positions and direction](scale-positions.md) after these
observations. At disjoint starts, Full gets 2,066 correct and Swap 2,005 out of
18,122. Full succeeds on at least one start on 994 pages and Swap on 989. The
union of correct overlapping intervals gives 1,664 connected passages. Full
succeeds on 1,611, Swap on 1,480 and both on 1,427.

Under the new rule each row still needs agreement within it. We ask the matching
row nearest Start or nearest End. On the same pages, both supplied different
answers 2,601 times. Start was correct 687 times and End 64 times. Both missed
1,850 times. An additional origin can help choose among continuations and can
still leave the intended claim unresolved.

See the [first pilot](scale-development.json) and
[follow-up pilot](positions-development.json) for both development partitions,
both cohorts and the secondary screen for disambiguations and copying.

## Reproduce

Start with the [corpus preparation](README.md#reproduce-the-pairing). The
[order bounds and continuation check](scale.py) and the
[directional comparison](positions.py) use only the standard library. Use the
same Python version as preparation. Replace `development` with `evaluation` for
the two held-out partitions after those data are prepared.

```bash
simple_python -m unittest ai.training.corpus.simple.test_scale
simple_python -m ai.training.corpus.simple.scale development
simple_python -m ai.training.corpus.simple.positions development
```

The tests compare the order calculation with explicit enumeration for every pair
of binary rows up to five positions long and check repeated origins, short rows,
cycles and vetoes. Each comparison holds the supplied source fixed before
inspecting the target words. It does not require a trained writer. Its coverage
is conditional on being given an article about the correct subject.
