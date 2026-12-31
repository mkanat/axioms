# A larger check inside the training split

We set aside one fifth of the shared training pages by a
[separate page hash](plan.md). This is an extra comparison for this study. Other
experiments could have used these pages. Our own writer learned nothing from
other pages in the reserve. The same rules and cutoffs apply here and on the
shared test for the main comparisons. We kept the results separate. The
4,916,786 remaining shared training introductions supplied the unrelated-page
comparison.

## Where the gains came from

Of [1,229,118 shared pages](results/reserve.blind/totals.tsv), 96,004 had at
least one later occurrence of a changed interval. The old texts supplied
31,305,172 later rows. The new versions had only 7,237,789 later paragraphs.
Copying recovered 4,190,332. Signed improved the total by **570**, about 18 more
matching rows per million old rows. We can see what limited that gain by
relaxing the requirements one at a time.

| [Intervention](results/reserve.blind/rows.tsv)            | Paragraphs changed |  Gains |  Losses |      Net |
| --------------------------------------------------------- | -----------------: | -----: | ------: | -------: |
| Change every occurrence                                   |            482,016 | 10,298 | 138,459 | −128,161 |
| Require X gone and Y new in the introduction              |            171,813 |  8,343 |  44,659 |  −36,316 |
| Also require character agreement                          |             53,634 |  5,470 |  11,338 |   −5,868 |
| Require disappearance, arrival and four positions         |             10,233 |  1,811 |   1,839 |      −28 |
| Signed, all four requirements                             |              5,479 |  1,361 |     791 |     +570 |
| Exact alphanumeric equality in place of partial agreement |              4,909 |  1,296 |     722 |     +574 |
| Signed or two unopposed observations                      |             10,657 |  2,239 |   1,574 |     +665 |

The exact comparison allowed any nonempty alphanumeric string. The comparison
with Signed thus changes the length requirement too. It was difficult to improve
by permitting a difference in letters.

The [individual row changes](results/reserve.blind/parts.tsv) make the source of
the gain clearer. Spacing alone gave 613 wins and 377 losses. Case after joining
the tokens gave 566 and 263. Changes between different alphabetic strings gave
73 and 102. Where all the changes within a row were absent from the other
training introductions we got 196 and 185. Changing the number of tokens was
useful in many cases, with 715 wins and 418 losses.

Signed improved 1,247 pages and hurt 726. Even
[removing the ten most favorable pages](results/reserve.blind/influence.blind.tsv)
left +535 exact matches. But the only distinct change in **330** of the 1,361
wins was `Draft` to `draft`. That same change had 21 losses. For `Entry Draft`
to `entry draft` the counts were 79 and 5. The combined margin of +383 is two
thirds of the total. One form can recur across many distinct page IDs.

Keep just the first changed paragraph per page, giving 1,208 wins and 702
losses. The [recurrence screen](templates.md) removes every page whose
introductory exchange or surrounding four positions occurred again in this
comparison. On the [2,153 remaining pages](results/reserve.blind/templates.tsv),
there were **470 wins and 435 losses**. Much of the advantage in writing
depended on repeated changes.

We also split by the date of the 2026 source revision. Of the 91,130 pages dated
before October 2023, 35 received a Signed proposal. They gave 15 gains and three
losses. Pages dated January 2024 or later gave 1,341 gains and 785 losses. Even
a recent page may differ through extraction or formatting.

## Local retention and replacement

In [1,114,090 proposed positions](results/reserve.blind/local.tsv), requiring
two matching positions on each side resolved 34,068 changes and 705,773
retentions. The other 374,249 were unresolved. Signed changed 5,755 positions,
of which 2,910 agreed with a local change. The later version kept the original
in 1,324 and left 1,521 unresolved. The later paragraph can differ elsewhere
even when these local choices succeed.

The [other introductions](background.py) supplied a conflicting answer at
[771,467 positions](results/reserve.blind/competition.tsv). We counted only the
first such conflict per page in the following comparison. It gives the original
X, the replacement Y seen on this page, and another replacement Z most often
observed on other pages, all at the same site with the same flanks.

| First conflict per page | Kept X | Used Y | Used Z | Unresolved |
| ----------------------: | -----: | -----: | -----: | ---------: |
|                  47,255 | 27,832 |  1,646 |    194 |     17,583 |

In these conflicts the same page gave better evidence about **which
replacement** than another page. The more frequent decision was still to retain
the original.

## Which of two uses?

On 4,082 pages one later use changed while another kept the original. With the
same X and Y in each comparison, count how many given positions support Y in the
new introduction, then subtract the corresponding count for X. Pick the site
with the greater difference. The evidence in this comparison can come from any
occurrence of each form in the new introduction.

| [Positional comparison](results/reserve.blind/choices.tsv) | Right |  Tied | Wrong | Half credit to ties |
| ---------------------------------------------------------- | ----: | ----: | ----: | ------------------: |
| Earlier row                                                | 1,662 |   976 | 1,444 |              52.67% |
| Earlier position in its own row                            | 2,454 |    79 | 1,549 |              61.09% |
| Any of twelve positions                                    | 2,224 |   748 | 1,110 |              63.65% |
| Unsigned distance                                          | 2,265 | 1,022 |   795 |              68.01% |
| Reverse the signs                                          |   666 | 2,675 |   741 |              49.08% |
| Rotate one place on each side                              |   823 | 2,412 |   847 |              49.71% |
| Six on either side                                         | 2,234 | 1,143 |   705 |              68.73% |
| Two on either side                                         | 2,112 | 1,472 |   498 |              69.77% |
| Immediate neighbors                                        | 1,859 | 1,864 |   359 |              68.37% |

Two on either side also defined the scoring flanks. A result on this selected
question cannot tell us how often to attempt a rewrite. The six-column rule
scored 68.08% when the outcome was defined with one position on each side and
68.84% with three. Where the two-column rule tied, including farther columns
gave 251 correct, 990 still tied and 231 wrong. On the 799 pages whose exchange
was absent from the comparison introductions the six-column score was 65.58%.

Here the [recurrence screen](results/reserve.blind/templates.tsv) left 1,845
pages with a unique introductory exchange and unique surrounding positions. The
six-column comparison gave **1,028 wins, 504 ties and 313 losses** (69.38%). The
ability to distinguish two uses survived more clearly than the net gain in
paragraph writing.

## What additional evidence buys

Reveal exactly the first six rows of each version where available. Keep the
remaining 16,874,650 old rows on all 456,444 such pages, even where no later
paragraph remains. Among the 3,854,354 new references, 2,141,947 were
recoverable by copying. Compare **identical suffixes**, varying only which
earlier pairs contribute evidence. Extend allows either four columns with the
other Signed requirements or at least two unopposed exchanges.

| [Earlier observations](results/reserve.blind/depth.tsv) | Rule     | Changed rows | Gains | Losses |    Net |
| ------------------------------------------------------- | -------- | -----------: | ----: | -----: | -----: |
| First row alone                                         | Extend   |        6,161 |   797 |    791 |     +6 |
| Rows one to six by number                               | Extend   |        5,726 | 1,043 |    685 |   +358 |
| Aligned within the six                                  | Signed   |        5,350 |   968 |    584 |   +384 |
| Aligned within the six                                  | Repeated |        8,866 | 1,611 |    760 |   +851 |
| Aligned within the six                                  | Extend   |       13,681 | 2,471 |  1,312 | +1,159 |

Aligning within the visible rows supplied 1,766,789 pairs. Under Extend the best
page supplied 249 additional exact matches. After
[deleting the ten most favorable pages](results/reserve.blind/influence.depth.tsv)
the net was +794. Keeping the first changed paragraph per article gave +350.
Comparing the two ways of using all six directly gave 660 pages better after
alignment and 353 worse. Removing the ten best pages for that comparison left
+456.

This evidence came from **more observed paragraphs**. Using a generated row as
evidence for itself gave much less. The `union` variant in the
single-introduction study counted all positions occupied around Y in the new
introduction. On the second pass we used the newly written words to look for
support at additional sites. Of nine further replacements, six agreed locally
with the later text, one was retained in the later text and two were unresolved.
Only one more paragraph matched exactly.

## Two changes at the same distance

A [development error](joint.md) raised a question about simultaneous changes. If
two different earlier changes recur nearby, does their relative position tell us
to write both? We selected the first qualifying pair independently under each
condition. We measure displacement from the last position of the first interval
to the first position of the second. One page may qualify for several
comparisons.

| [Earlier and current distance](results/reserve.blind/joint.tsv) | Pages | Neither changed | Left only | Right only | Both | Unresolved |
| --------------------------------------------------------------- | ----: | --------------: | --------: | ---------: | ---: | ---------: |
| Same signed displacement                                        |   721 |             337 |        11 |         18 |   83 |        272 |
| Same displacement and intervening words                         |   367 |             144 |         7 |         12 |   65 |        139 |
| Different displacement or order                                 | 4,852 |           2,748 |       157 |        159 |  170 |      1,618 |

Among resolved examples with at least one change, **83 of 112** at the same
displacement took both. For other nearby proposals that figure was **170 of
486**. These are different groups of words and pages. We do not know in advance
that either occurrence will change.

To [test the intervention](results/reserve.blind/joint_rows.tsv), take the 56
pages where Signed would change just one of the two at matching distances. It
recovered seven local passages. Retaining both old forms recovered twelve.
Extending both recovered thirteen and gained two and lost five complete
paragraphs. With different distances or order, Signed recovered 57 local
passages on 131 pages, keeping both recovered 30 and extending both recovered
nine. These results give little reason to extend every nearby change together.
