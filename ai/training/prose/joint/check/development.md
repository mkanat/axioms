# What did the second vote contribute?

On the [development sample](README.md#which-second-vote), requiring cells to
agree with the primary choice led the alternatives. We then applied this
requirement to **every** primary change. The difference between cells and
nearest nearly vanished. They both kept 42,938 of 126,065 primary changes and
both declined another 42,695. The combined evidence from those first 42,938
cases explains nearly all the net gain over One.

The [full comparison](confirm.md) starts with the same primary proposal from the
[earlier-origin study](../plan.md). Call its next Mass Y. Cells chooses using
the largest set of visible distances supported for a single Y across the aligned
training rows. Nearest chooses from the rows with the longest uninterrupted
match immediately before Y. Each **separately** retains the primary reply if it
chooses that same next Mass, keeping One otherwise. The
[three examples](examples.md) show actual disagreements. Every count below
measures exact next Masses including End. A plausible alternative to the
author's choice still counts as a miss.

## Every opening

[All ten confirmations](results/dev_confirm.txt) used the same 34,488,176
development positions. They differ from One at most on the 126,065 original
primary changes. The gains and losses below compare each choice to One.

| Decision                     | Changed |    Correct |  Gains | Losses | Pages up | Pages down |
| ---------------------------- | ------: | ---------: | -----: | -----: | -------: | ---------: |
| One                          |       0 | 10,950,083 |      0 |      0 |        0 |          0 |
| Primary                      | 126,065 | 10,957,314 | 23,325 | 16,094 |    9,074 |      7,336 |
| Require the last Mass with X |  52,115 | 10,960,833 | 16,747 |  5,997 |    8,486 |      3,156 |
| Require cells                |  62,185 | 10,961,831 | 18,810 |  7,062 |    8,557 |      3,680 |
| Require nearest              |  64,123 | 10,961,847 | 19,220 |  7,456 |    8,856 |      3,689 |

The two latter changes amount to about **0.034 percentage points** over One on
all openings. Their matching totals differ by 16, with 5,394 paired wins and
5,410 losses for cells against nearest. Agreement on the same total could mask
many different decisions.

On the 126,065 changes, directly using the raw cells vote yielded 24,218
matches. Directly using nearest gave 25,477. Requiring agreement with the
primary proposal and falling back to One gave 27,842 and 27,858 respectively.
The direct counts are conditional on the primary rule having changed One.
Outside these openings either raw vote might have preferred a different word.
The all-opening counts above use **only** the stated confirmations on top of the
primary decision and the same literal fallback everywhere else.

## Which changes survive?

The [decision overlaps](results/dev_distinct.txt) show what generated those
totals. Every opening here has a different primary and literal word. A correct
primary reply is necessarily a gain over One. A correct One reply is necessarily
a loss from changing it. The author may choose neither.

| Checks accepting the primary change |   Cuts | Primary correct | One correct | Net from keeping these changes |
| ----------------------------------- | -----: | --------------: | ----------: | -----------------------------: |
| Both                                | 42,938 |          16,305 |       4,567 |                        +11,738 |
| Cells only                          | 19,247 |           2,505 |       2,495 |                            +10 |
| Nearest only                        | 21,185 |           2,915 |       2,889 |                            +26 |
| Neither                             | 42,695 |           1,600 |       6,143 |                         −4,543 |

In 12,532 disagreements between cells and the primary choice, the cells winner
was One's word. In 51,348 it offered a **third** word. In this last group One
got 6,103 right, primary 3,666 and cells itself only 2,479. Thus cells could
indicate that the change was risky even when its own proposal seldom matched the
author.

Among the 62,185 agreements with cells, 42,932 used the same earliest site and
19,253 used different sites. On 27,681 the cells vote drew on more observations
for that Mass. On 9,141 it covered at least one additional distance. The two
ballots can share all their underlying evidence.

Requiring cells recovered 9,032 exact words missed by the primary rule, losing
4,515 for a net gain of **4,517**. Withholding the same number of changes within
[groups of comparable ballots](stability.md#same-ordinary-evidence) would yield
an expected 1,201.033 net. Adding One's first-column tie and single-vote status
to the grouping gave 1,404.493. This comparison measures selection beyond these
particular groupings. It does not control every difference between openings.

## Excluding the sample

Cells led nearest by 24 in the original 4,096-change sample. Nearest led by 40
on the other changes. The stronger check excludes every article with a sampled
change, since adjacent cuts can be dependent. Firsts always use the first
eligible **primary change** in that group per article.

| Scope                         |    Cuts |    One | Primary | Require cells | Require nearest |
| ----------------------------- | ------: | -----: | ------: | ------------: | --------------: |
| Sample                        |   4,096 |    544 |     738 |           892 |             868 |
| Remaining changes             | 121,969 | 15,550 |  22,587 |        26,950 |          26,990 |
| Articles outside the sample   |  87,538 | 11,451 |  16,292 |        19,592 |          19,704 |
| First on each outside article |  28,641 |  3,849 |   5,724 |         6,651 |           6,709 |
| First on each article         |  32,521 |  4,354 |   6,576 |         7,593 |           7,657 |

Development articles outside the exploratory sample had helped inform earlier
aggregate observations. All these results were available before test evaluation.

## When a literal ending gives no witness

Use the width W of the last continuous ending seen anywhere in training. For
81,448 changes, X had never appeared at −d in a row containing that entire W
ending at positions −W through −1. For 54,509 changes, a proposed non-End Y had
never followed that ending. There were 53,816 cases with both absences. X and Y
had still occurred together at the specified displacement, with at least the
last visible Mass in place.

Separately the records [establish](confirm.md#which-alignments-are-unsupported)
a complete X, W and Y placement at 42,501 primary changes, exclude one at 83,041
and leave 523 unresolved. Absence in a finite corpus does not say that the
combination is forbidden. Also, whenever W is less than five, every proposed
next real Mass after the final five creates a previously unseen six by
construction. The two stronger absence checks avoid relying on that automatic
novelty.

| Both X and Y lack the specified witness                                        |   Cuts |   One | Primary | Require cells | Require nearest |
| ------------------------------------------------------------------------------ | -----: | ----: | ------: | ------------: | --------------: |
| All such changes                                                               | 53,816 | 7,137 |   7,180 |        10,114 |          10,037 |
| Clear paragraphs                                                               | 51,722 | 6,923 |   6,269 |         9,180 |           9,194 |
| First on each clear article                                                    | 21,642 | 3,001 |   2,870 |         4,060 |           4,122 |
| Clear and outside the sample articles                                          | 35,699 | 4,895 |   4,299 |         6,372 |           6,457 |
| First on each outside article in that group                                    | 18,413 | 2,592 |   2,405 |         3,428 |           3,505 |
| Eight visible words and all three choices alphabetic on those outside articles |  2,855 |   425 |     363 |           564 |             557 |

The [clear screen](distinct.md) removes complete training-paragraph matches and
paragraphs sharing any run of 32 real tokens with training. It can still leave
shorter repeated phrases. On the 51,722 clear openings above, the primary change
lost a net 654 against One. Requiring cells gained 2,257 and requiring nearest
gained 2,271. At the 13,490 openings where both confirmed, keeping the primary
word yielded 4,197 gains and 1,611 losses. Where cells alone accepted the
change, losses exceeded gains by 329. Where nearest alone accepted they exceeded
gains by 315. This breakdown was motivated by the earlier development results.
The screen and both absence checks were applied only **after** writing.
